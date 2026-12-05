"""Ceiling's security layer: HTTP hardening plus a live check of every control.

Installed with two lines in app/main.py:  from . import security;  security.install(app)

- Security headers on every response (CSP, no framing, nosniff, HSTS behind HTTPS, no-store on /api).
- Cross-site request check: a POST/PUT/PATCH/DELETE whose Origin (or Referer) is another site is
  refused, so a malicious page can't use Maya's browser login to approve or switch off the kill switch.
- Login lockout: 10 failed logins from one address within 5 minutes locks it out for 5 minutes.
- GET /api/security: each control, its live status, what it proves, and the law it answers to
  (see docs/SECURITY_LAW_MAP.md). GET /security: the page that shows it.

Pure parts (build_posture, origin_allowed, Lockout) need no database, so the unit tests run offline.
"""
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from fastapi import Request
from fastapi.responses import FileResponse, JSONResponse

STATIC = Path(__file__).parent / "static"
ENV_FILE = Path(__file__).parent.parent / ".env"

CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data:; connect-src 'self'; font-src 'self'; object-src 'none'; "
       "base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
BASE_HEADERS = {
    "Content-Security-Policy": CSP,
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}
UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
TRUSTED_PROXIES = {"127.0.0.1", "::1"}


# ---------- pure helpers (unit-tested) ----------

def origin_allowed(method: str, host: str, origin: str = "", referer: str = "") -> bool:
    """False only for an unsafe method whose Origin, or else Referer, names a different host."""
    if method.upper() not in UNSAFE_METHODS:
        return True
    if origin == "null":  # a sandboxed frame or a file:// page
        return False
    source = origin or referer
    if not source:  # curl, scripts and tests send neither
        return True
    return urlparse(source).netloc.lower() == (host or "").lower()


class Lockout:
    """Counts failed logins per client address; locks it after `limit` failures in `window` seconds."""

    def __init__(self, limit: int = 10, window: float = 300, lock_for: float = 300, clock=time.monotonic):
        self.limit, self.window, self.lock_for, self.clock = limit, window, lock_for, clock
        self._fails: dict[str, list[float]] = {}
        self._locked_until: dict[str, float] = {}
        self._lock = threading.Lock()

    def locked(self, ip: str) -> bool:
        with self._lock:
            until = self._locked_until.get(ip, 0)
            if until and self.clock() < until:
                return True
            self._locked_until.pop(ip, None)
            return False

    def fail(self, ip: str) -> bool:
        """Record a failure. Returns True if this failure just triggered a lock."""
        now = self.clock()
        with self._lock:
            recent = [t for t in self._fails.get(ip, []) if now - t < self.window] + [now]
            self._fails[ip] = recent
            if len(recent) >= self.limit:
                self._locked_until[ip] = now + self.lock_for
                self._fails[ip] = []
                return True
            return False

    def success(self, ip: str):
        with self._lock:
            self._fails.pop(ip, None)


def _c(cid, group, control, status, detail, proves, law):
    return {"id": cid, "group": group, "control": control, "status": status,
            "detail": detail, "proves": proves, "law": law}


def build_posture(f: dict) -> dict:
    """Turn observed facts into the control list. Status is ok, warn or fail. Never raises on missing facts."""
    g = f.get
    c = []

    # Data in
    bank_total, bank_ok = g("bank_files", 0), g("bank_sig_ok", 0)
    bad = bank_total - bank_ok
    c.append(_c("bank_signature", "Data in", "Bank feed signed by the bank",
                "fail" if bad else ("ok" if bank_total and not g("bank_key_default") else "warn"),
                (f"{bank_ok} of {bank_total} bank-feed files have a valid signature" if bank_total
                 else "No bank-feed files yet: run a month")
                + ("; unsigned files are ignored and raise FEED_GAP" if bad else "")
                + (". Signed with the public demo key: set BANK_FEED_KEY on the server" if g("bank_key_default") else ""),
                "The MGA can't hand in its own version of the bank statement",
                "Part 500.15; NIST CSF 2.0 PR.DS"))
    c.append(_c("evidence_hash", "Data in", "Every file fingerprinted on arrival",
                "ok" if g("evidence_files", 0) else "warn",
                f"{g('evidence_files', 0)} files with SHA-256 in the log",
                "A file changed after upload shows up on Verify evidence",
                "Part 500.6 (audit trail, 5 yrs); Reg 152 (6 yrs)"))

    # The locked room
    insp = g("inspector") or "local"
    c.append(_c("sandbox", "Locked room", "Inspector in a sandbox: read-only, no network",
                "ok" if insp == "archil-sandbox" else "warn",
                {"archil-sandbox": "Ran in the Archil sandbox: this program's folder only, read-only, no network",
                 "archil-disk": "Ran on the Archil disk, not in the sandbox",
                 "local": "Ran on this server, not in the sandbox (development mode)"}.get(insp, insp),
                "A booby-trapped file can't change evidence or call out",
                "Part 500.7 (least privilege); NYDFS AI letter, Oct 2024"))
    c.append(_c("agent_isolation", "Locked room", "Agent holds no credentials",
                "ok" if g("agent_has_no_creds") else "fail",
                "The agent module has no database, bank or Archil client" if g("agent_has_no_creds")
                else "The agent module can reach a database or evidence client",
                "A fooled model has nothing to move money or rewrite records with",
                "NAIC AI bulletin; OWASP LLM06 (excessive agency); FSB 2026"))

    # Deciding
    c.append(_c("gateway", "Decide", "Plain-code gateway decides every proposal",
                "ok", f"{g('blocked', 0)} blocked, {g('pending', 0)} waiting for a person",
                "Scores come from code, never from the model. A bank change is always blocked",
                "FSB 2026 (human checkpoints); NYDFS 2024 (verify payment changes)"))
    c.append(_c("kill_switch", "Decide", "Kill switch",
                "warn" if g("kill") else "ok",
                "ON: every new agent proposal is blocked" if g("kill") else "Ready (off)",
                "Agent actions can be stopped at once while monitoring carries on",
                "Part 500.16 (incident response); FSB 2026"))

    # The record
    chain = g("chain") or {}
    c.append(_c("chain", "Record", "Hash-chained audit log verifies",
                "ok" if chain.get("ok") else ("fail" if chain else "warn"),
                (f"{chain.get('checked', 0)} events checked, chain intact" if chain.get("ok")
                 else f"Broken at event {chain.get('broken_seq')} ({chain.get('type')})" if chain
                 else "Not checked"),
                "Any edit to a past event shows up, at the exact event",
                "Part 500.6; EU AI Act Art. 12 (reference)"))
    role = g("log_role")
    c.append(_c("log_role", "Record", "App's database login can't edit or delete the log",
                {"insert_only": "ok", "can_modify": "fail"}.get(role, "warn"),
                {"insert_only": "Update and delete on audit_events were refused by the database",
                 "can_modify": "The database accepted an update on audit_events: apply the insert-only role",
                 }.get(role, "Could not test the database role"),
                "Even the app itself can't quietly rewrite history",
                "Part 500.7 (privileged access)"))
    c.append(_c("anchor", "Record", "Latest log hash kept outside the database",
                "ok" if g("anchor") else "warn",
                f"Last anchored {g('anchor')}" if g("anchor") else "Not built yet: a full Atlas rewrite would still verify",
                "Even a database admin can't rewrite history unnoticed",
                "Good practice; SEC 17a-4 as analogy only"))

    # Access and infrastructure
    c.append(_c("login", "Access", "Login required",
                "ok" if g("password_set") else ("warn" if g("is_local") else "fail"),
                "Password login on every route" if g("password_set") else "No login: set DASHBOARD_PASSWORD",
                "Only Maya can see findings or approve",
                "Part 500.7"))
    c.append(_c("mfa", "Access", "Multi-factor login",
                "warn", "Not built: password only. Required before production",
                "A stolen password alone can't approve anything",
                "Part 500.12 (MFA for all users since 1 Nov 2025); NYDFS 2024 (no SMS/voice)"))
    c.append(_c("lockout", "Access", "Login lockout",
                "ok", f"{g('lockout_limit', 10)} failed logins in 5 minutes locks that address for 5 minutes",
                "Password guessing is slowed to a crawl", "Part 500.7; NIST CSF 2.0 PR.AA"))
    c.append(_c("https", "Access", "Encrypted connection (HTTPS)",
                "ok" if g("https") else ("warn" if g("is_local") else "fail"),
                "HTTPS with HSTS" if g("https") else ("Plain HTTP on this machine (development)" if g("is_local")
                                                       else "Plain HTTP on a public address: put Caddy in front"),
                "Logins and data can't be read in transit",
                "Part 500.15 (encryption in transit)"))
    c.append(_c("headers", "Access", "Browser protections",
                "ok", "Content Security Policy, no framing, nosniff, no referrer, cross-site POSTs refused",
                "Another website can't frame the dashboard or press its buttons",
                "OWASP ASVS; NIST CSF 2.0 PR.PS"))
    mk = g("master_key")
    c.append(_c("key_vault", "Access", "Insurer's model key encrypted",
                {"ok": "ok", "invalid": "fail"}.get(mk, "warn"),
                {"ok": "AES-256-GCM, bound to the tenant, never returned by any endpoint"
                       + (f" (key …{g('llm_key_last4')} stored)" if g("llm_key_last4") else ""),
                 "invalid": "CEILING_MASTER_KEY is set but isn't 32 bytes"}.get(mk, "CEILING_MASTER_KEY not set"),
                "A copied database doesn't give away the insurer's key",
                "Part 500.15 (encryption at rest)"))
    perm = g("env_perms")
    c.append(_c("secrets", "Access", "Secrets file locked down",
                {"private": "ok", "readable": "warn"}.get(perm, "ok"),
                {"private": ".env readable by its owner only",
                 "readable": ".env can be read by other users: chmod 600 .env"}.get(perm, "No .env on this machine"),
                "Other accounts on the server can't read keys",
                "Part 500.7"))

    summary = {s: sum(1 for x in c if x["status"] == s) for s in ("ok", "warn", "fail")}
    return {"checked_at": g("checked_at") or datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "summary": summary, "controls": c,
            "model": g("model"), "law_map": "docs/SECURITY_LAW_MAP.md"}


# ---------- live facts (needs the database) ----------

_role_cache = {"at": 0.0, "value": None}


def _probe_log_role(store) -> str:
    """Try an update and a delete that match nothing. An insert-only role refuses both."""
    if time.monotonic() - _role_cache["at"] < 60 and _role_cache["value"]:
        return _role_cache["value"]
    from pymongo.errors import OperationFailure
    probe = {"_id": "__ceiling_permission_probe__never_matches__"}
    denied = 0
    for attempt in (lambda: store.db.audit_events.update_one(probe, {"$set": {"probe": 1}}),
                    lambda: store.db.audit_events.delete_one(probe)):
        try:
            attempt()
        except OperationFailure:
            denied += 1
        except Exception:
            return "unknown"
    value = "insert_only" if denied == 2 else "can_modify"
    _role_cache.update(at=time.monotonic(), value=value)
    return value


def _env_perms() -> str | None:
    try:
        return "private" if (ENV_FILE.stat().st_mode & 0o077) == 0 else "readable"
    except FileNotFoundError:
        return None


def gather_facts(request) -> dict:
    from . import agent, keyvault, store
    from .demo_data import TERMS
    st = store.get_state()
    pid = st.get("program_id", "")
    files = list(store.ro.evidence_files.find({"program_id": pid}, {"key": 1, "bank_signature_ok": 1}))
    bank = [x for x in files if str(x.get("key", "")).startswith("bank-feed/")]
    try:
        mk = "ok" if keyvault.master_key_from_env() else None
    except ValueError:
        mk = "invalid"
    rec = (store.ro.programs.find_one({"_id": TERMS["tenant_id"]}) or {}).get("llm_key")
    host = (request.headers.get("host") or "").split(":")[0]
    return {
        "bank_files": len(bank), "bank_sig_ok": sum(1 for x in bank if x.get("bank_signature_ok")),
        "bank_key_default": not os.environ.get("BANK_FEED_KEY"),
        "evidence_files": len(files),
        "inspector": st.get("inspector"),
        "agent_has_no_creds": not any(n in vars(agent) for n in ("store", "evidence", "MongoClient", "archil")),
        "blocked": store.ro.proposals.count_documents({"program_id": pid, "status": "blocked"}),
        "pending": store.ro.proposals.count_documents({"program_id": pid, "status": "pending"}),
        "kill": bool(st.get("kill")),
        "chain": store.verify_chain(pid) if pid else None,
        "log_role": _probe_log_role(store),
        "anchor": st.get("last_anchor"),
        "password_set": bool(os.environ.get("DASHBOARD_PASSWORD")),
        "is_local": host in ("localhost", "127.0.0.1", "::1", ""),
        "https": _is_https(request),
        "master_key": mk,
        "llm_key_last4": (rec or {}).get("last4"),
        "env_perms": _env_perms(),
        "model": st.get("model"),
        "lockout_limit": LOCKOUT.limit,
    }


# ---------- wiring ----------

LOCKOUT = Lockout()


def _is_https(request) -> bool:
    return (request.headers.get("x-forwarded-proto") or request.url.scheme) == "https"


def _client_ip(request) -> str:
    ip = request.client.host if request.client else "unknown"
    if ip in TRUSTED_PROXIES:  # behind Caddy on the same machine
        fwd = request.headers.get("x-forwarded-for", "")
        if fwd:
            return fwd.split(",")[0].strip()
    return ip


def _log(type_: str, payload: dict):
    """Best effort: security events go into the same hash-chained log."""
    try:
        from . import store
        pid = store.get_state().get("program_id")
        if pid:
            store.append_event(pid, type_, "security", payload)
    except Exception:
        pass


def install(app):
    @app.middleware("http")
    async def security_layer(request, call_next):
        ip = _client_ip(request)
        if LOCKOUT.locked(ip):
            resp = JSONResponse({"detail": "too many failed logins, try again in a few minutes"}, status_code=429)
        elif not origin_allowed(request.method, request.headers.get("host", ""),
                                request.headers.get("origin", ""), request.headers.get("referer", "")):
            _log("security.cross_site_blocked", {"path": request.url.path, "method": request.method})
            resp = JSONResponse({"detail": "cross-site request refused"}, status_code=403)
        else:
            resp = await call_next(request)
            if resp.status_code == 401 and request.headers.get("authorization"):
                if LOCKOUT.fail(ip):
                    _log("security.login_locked", {"minutes": int(LOCKOUT.lock_for // 60)})
            elif resp.status_code < 400 and request.headers.get("authorization"):
                LOCKOUT.success(ip)
        for k, v in BASE_HEADERS.items():
            resp.headers.setdefault(k, v)
        if _is_https(request):
            resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        if request.url.path.startswith("/api/"):
            resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/api/security")
    def security_posture(request: Request):
        return build_posture(gather_facts(request))

    @app.get("/security")
    def security_page():
        return FileResponse(STATIC / "security.html")
