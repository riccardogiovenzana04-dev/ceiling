"""Security layer (docs/BACKEND_SPEC.md §9). Offline: no database, no network."""
import base64

import pytest
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

from app import security
from app.security import Lockout, build_posture, origin_allowed


# ---------- cross-site check ----------

@pytest.mark.parametrize("method,origin,referer,ok", [
    ("GET", "https://evil.example", "", True),          # reads are never blocked
    ("POST", "", "", True),                              # curl, scripts, tests
    ("POST", "https://ceiling.test", "", True),          # same site
    ("POST", "https://evil.example", "", False),         # another site
    ("POST", "", "https://evil.example/x", False),       # no Origin, Referer from another site
    ("POST", "", "https://ceiling.test/security", True),
    ("PUT", "null", "", False),                          # sandboxed frame or file:// page
    ("DELETE", "https://ceiling.test.evil.example", "", False),
])
def test_origin_allowed(method, origin, referer, ok):
    assert origin_allowed(method, "ceiling.test", origin, referer) is ok


# ---------- login lockout ----------

def test_lockout_after_limit_and_expiry():
    now = [0.0]
    lk = Lockout(limit=3, window=60, lock_for=120, clock=lambda: now[0])
    assert not lk.fail("1.2.3.4") and not lk.fail("1.2.3.4")
    assert lk.fail("1.2.3.4") is True            # third failure locks
    assert lk.locked("1.2.3.4") and not lk.locked("5.6.7.8")
    now[0] = 121
    assert not lk.locked("1.2.3.4")              # lock expires


def test_lockout_window_and_success_reset():
    now = [0.0]
    lk = Lockout(limit=3, window=60, lock_for=120, clock=lambda: now[0])
    lk.fail("a"); lk.fail("a")
    now[0] = 61                                   # earlier failures fall out of the window
    assert lk.fail("a") is False
    lk.success("a")
    lk.fail("a"); lk.fail("a")
    assert not lk.locked("a")


# ---------- posture ----------

def _status(p, cid):
    return next(c["status"] for c in p["controls"] if c["id"] == cid)


def test_posture_never_raises_on_empty_facts():
    p = build_posture({})
    assert set(p["summary"]) == {"ok", "warn", "fail"}
    assert sum(p["summary"].values()) == len(p["controls"])
    for c in p["controls"]:
        assert c["status"] in ("ok", "warn", "fail") and c["law"] and c["control"]


def test_posture_flags_real_problems():
    p = build_posture({"bank_files": 3, "bank_sig_ok": 2, "log_role": "can_modify",
                       "chain": {"ok": False, "checked": 9, "broken_seq": 7, "type": "gateway.decision"},
                       "master_key": "invalid", "password_set": False, "is_local": False, "https": False,
                       "agent_has_no_creds": False})
    for cid in ("bank_signature", "log_role", "chain", "key_vault", "login", "https", "agent_isolation"):
        assert _status(p, cid) == "fail", cid
    assert "event 7" in next(c["detail"] for c in p["controls"] if c["id"] == "chain")


def test_posture_production_shape():
    p = build_posture({"bank_files": 3, "bank_sig_ok": 3, "bank_key_default": False, "evidence_files": 13,
                       "inspector": "archil-sandbox", "agent_has_no_creds": True, "chain": {"ok": True, "checked": 58},
                       "log_role": "insert_only", "password_set": True, "https": True, "master_key": "ok",
                       "env_perms": "private"})
    assert p["summary"]["fail"] == 0
    # Known gaps stay visible until they are built
    assert _status(p, "mfa") == "warn" and _status(p, "anchor") == "warn"
    for cid in ("bank_signature", "sandbox", "log_role", "chain", "login", "https", "key_vault", "secrets"):
        assert _status(p, cid) == "ok", cid


def test_demo_bank_key_is_not_ok():
    p = build_posture({"bank_files": 3, "bank_sig_ok": 3, "bank_key_default": True})
    assert _status(p, "bank_signature") == "warn"


# ---------- middleware ----------

@pytest.fixture
def client(monkeypatch):
    events = []
    monkeypatch.setattr(security, "_log", lambda t, payload: events.append(t))
    monkeypatch.setattr(security, "LOCKOUT", Lockout(limit=3, window=60, lock_for=60))

    app = FastAPI()

    @app.middleware("http")
    async def fake_basic_auth(request: Request, call_next):  # stands in for main.py's login check
        if request.headers.get("authorization") != "Basic " + base64.b64encode(b"maya:right").decode():
            return JSONResponse({"detail": "login required"}, status_code=401)
        return await call_next(request)

    @app.post("/api/kill/on")
    def kill():
        return {"ok": True}

    security.install(app)
    c = TestClient(app)
    c.events = events
    return c


GOOD = {"Authorization": "Basic " + base64.b64encode(b"maya:right").decode()}
BAD = {"Authorization": "Basic " + base64.b64encode(b"maya:wrong").decode()}


def test_headers_on_every_response(client):
    r = client.post("/api/kill/on", headers=GOOD)
    assert r.status_code == 200
    for h in ("content-security-policy", "x-frame-options", "x-content-type-options", "referrer-policy"):
        assert h in r.headers
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]
    assert r.headers["cache-control"] == "no-store"
    assert "strict-transport-security" not in r.headers           # plain HTTP: no HSTS
    r = client.post("/api/kill/on", headers={**GOOD, "X-Forwarded-Proto": "https"})
    assert "strict-transport-security" in r.headers


def test_cross_site_post_refused_and_logged(client):
    r = client.post("/api/kill/on", headers={**GOOD, "Origin": "https://evil.example"})
    assert r.status_code == 403
    assert "x-frame-options" in r.headers
    assert client.events == ["security.cross_site_blocked"]


def test_lockout_through_middleware(client):
    for _ in range(3):
        assert client.post("/api/kill/on", headers=BAD).status_code == 401
    assert "security.login_locked" in client.events
    # Locked: even the right password is refused until the lock expires
    assert client.post("/api/kill/on", headers=GOOD).status_code == 429
