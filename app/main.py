"""Ceiling: one FastAPI app. Run with:  .venv/bin/uvicorn app.main:app --port 8000
API contract: docs/BACKEND_SPEC.md section 8."""
import base64
import os
import secrets
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel

from . import agent, engine, evidence, keyvault, store
from .dataset import MONTH_LABEL, MONTHS, TERMS, data_source
from .demo_data import money

app = FastAPI(title="Ceiling")
STATIC = Path(__file__).parent / "static"


@app.middleware("http")
async def basic_auth(request: Request, call_next):
    """Optional login for a public URL: set DASHBOARD_PASSWORD (and DASHBOARD_USER, default maya)."""
    password = os.environ.get("DASHBOARD_PASSWORD", "")
    if password:
        user = os.environ.get("DASHBOARD_USER", "maya")
        ok = False
        header = request.headers.get("authorization", "")
        if header.lower().startswith("basic "):
            try:
                u, _, p = base64.b64decode(header[6:]).decode().partition(":")
                ok = secrets.compare_digest(u, user) and secrets.compare_digest(p, password)
            except Exception:
                ok = False
        if not ok:
            return JSONResponse({"detail": "login required"}, status_code=401,
                                headers={"WWW-Authenticate": 'Basic realm="Ceiling"'})
    return await call_next(request)


@app.on_event("startup")
def startup():
    store.ensure_indexes()
    if not store.get_state().get("program_id"):
        engine.new_program()
    store.set_state(busy=False, stage="Ready")


DASHBOARD = Path(__file__).resolve().parent.parent / "prototype" / "index.html"


@app.get("/")
def index():
    """The demo dashboard: three screens, every value from the live API (app/static/demo.html + demo.js)."""
    return FileResponse(STATIC / "demo.html", headers={"Cache-Control": "no-store"})


@app.get("/static/demo.js")
def demo_js():
    return FileResponse(STATIC / "demo.js", media_type="application/javascript", headers={"Cache-Control": "no-store"})


@app.get("/static/brand/ceiling-logo.png")
def logo():
    return FileResponse(STATIC / "brand" / "ceiling-logo.png", media_type="image/png")


@app.get("/prototype")
def prototype():
    """The earlier design prototype with live.js added. Kept for the team; not the demo."""
    html = DASHBOARD.read_text()
    html = html.replace("</body>", '<script src="/static/live.js"></script>\n</body>', 1)
    return HTMLResponse(html, headers={"Cache-Control": "no-store"})


@app.get("/classic")
def classic():
    return FileResponse(STATIC / "index.html")


@app.get("/static/live.js")
def live_js():
    return FileResponse(STATIC / "live.js", media_type="application/javascript", headers={"Cache-Control": "no-store"})


def _clean(doc: dict) -> dict:
    doc = dict(doc)
    if "_id" in doc:
        doc["id"] = str(doc.pop("_id"))
    return doc


def _llm_view():
    return keyvault.public_view((store.ro.programs.find_one({"_id": TERMS["tenant_id"]}) or {}).get("llm_key"))


@app.get("/api/state")
def state():
    st = store.get_state()
    pid = st["program_id"]
    ws = store.ro.watch_state.find_one({"_id": pid}) or {}
    pos = ws.get("position") or {}
    idx = st.get("month_index", 0)
    gone = pos.get("gap_cents", 0)
    findings = [_clean(a) for a in store.ro.alerts.find({"program_id": pid}).sort([("severity", -1), ("finding_id", 1)])]
    headline = {
        "gone_cents": gone, "gone": money(gone),
        "late_but_present_cents": pos.get("late_but_present_cents", 0),
        "late_but_present": money(pos.get("late_but_present_cents", 0)),
        "late_and_gone_cents": pos.get("late_and_gone_cents", 0),
        "late_and_gone": money(pos.get("late_and_gone_cents", 0)),
        "overdue_cents": pos.get("overdue_cents", 0), "overdue": money(pos.get("overdue_cents", 0)),
        "trust_cents": pos.get("trust_cents", 0), "trust": money(pos.get("trust_cents", 0)),
        "held_cents": pos.get("held_cents", 0), "held": money(pos.get("held_cents", 0)),
        # PR #6 names, kept so the current page still renders
        "at_risk_cents": gone, "at_risk": money(gone), "owed": money(pos.get("held_cents", 0)),
        "oldest_days": max([f.get("days_open", 0) for f in findings if f.get("code") == "REPORTED_NOT_DEPOSITED"],
                           default=0),
    }
    return {
        "program_id": pid, "tenant_id": TERMS["tenant_id"],
        "month_index": idx,
        "months": [{"key": k, "label": MONTH_LABEL[k]} for k in MONTHS],
        "next_month": MONTHS[idx] if idx < len(MONTHS) else None,
        "next_month_label": MONTH_LABEL[MONTHS[idx]] if idx < len(MONTHS) else None,
        "busy": bool(st.get("busy")), "stage": st.get("stage", "Ready"), "kill": bool(st.get("kill")),
        "model": st.get("model") or ("gemini (insurer key)" if _llm_view()["set"] else "not run yet"),
        "agent_message": st.get("agent_message", ""),
        "archil": evidence.ARCHIL_OK, "inspector": st.get("inspector") or evidence.mode(),
        "inspector_note": st.get("inspector_note", ""),
        "terms": TERMS, "data_source": data_source(), "as_of": ws.get("as_of"), "headline": headline,
        "coverage": ws.get("coverage") or {"account_last4": TERMS["trust_account_last4"]},
        "series": ws.get("series") or [],
        "flow": ws.get("flow") or [],
        "findings": findings, "alerts": findings,
        "proposals": [_clean(p) for p in store.ro.proposals.find({"program_id": pid}).sort("created_at", -1)],
        "log": [_clean(e) for e in store.ro.audit_events.find({"program_id": pid}).sort("seq", -1).limit(120)],
        "evidence": [_clean(f) for f in store.ro.evidence_files.find({"program_id": pid}).sort("key", 1)],
        "llm_key": _llm_view(),
    }


@app.post("/api/run")
def run():
    threading.Thread(target=engine.run_next_month, daemon=True).start()
    return {"ok": True}


@app.post("/api/proposals/{proposal_id}/{verdict}")
def decide(proposal_id: str, verdict: str):
    if verdict not in ("approve", "reject"):
        raise HTTPException(404)
    return engine.approve(proposal_id, verdict == "approve")


class StatusIn(BaseModel):
    status: str
    note: str = ""


@app.post("/api/findings/{finding_id:path}/status")
def finding_status(finding_id: str, body: StatusIn):
    return engine.set_finding_status(finding_id, body.status, body.note)


@app.post("/api/kill/{on}")
def kill(on: str):
    engine.set_kill(on == "on")
    return {"ok": True, "kill": on == "on"}


class ChatIn(BaseModel):
    message: str


@app.post("/api/chat")
def chat(body: ChatIn):
    if not body.message.strip():
        raise HTTPException(400, "empty message")
    return engine.chat(body.message)


@app.post("/api/verify-chain")
def verify_chain():
    pid = store.get_state()["program_id"]
    result = store.verify_chain(pid)
    store.append_event(pid, "log.verify", "inspector", result)
    return result


@app.post("/api/verify-evidence")
def verify_evidence():
    return engine.verify_evidence()


@app.post("/api/tamper")
def tamper():
    return {"ok": engine.tamper_demo()}


@app.post("/api/reset")
def reset():
    if store.get_state().get("busy"):
        return {"ok": False}
    return {"ok": True, "program_id": engine.new_program()}


@app.get("/api/policies")
def policies(q: str = ""):
    pid = store.get_state()["program_id"]
    rows = (store.ro.watch_state.find_one({"_id": pid}, {"policies": 1}) or {}).get("policies") or []
    q = q.strip().lower()
    return [r for r in rows if not q or q in r["policy_ref"].lower() or q in r["insured_name"].lower()][:200]


class KeyIn(BaseModel):
    api_key: str


@app.get("/api/settings/llm-key")
def get_llm_key():
    return _llm_view()


@app.put("/api/settings/llm-key")
def put_llm_key(body: KeyIn):
    key = body.api_key.strip()
    if len(key) < 8:
        raise HTTPException(400, "that doesn't look like an API key")
    try:
        mk = keyvault.master_key_from_env()
    except ValueError as e:
        raise HTTPException(503, str(e))
    if mk is None:
        raise HTTPException(503, "CEILING_MASTER_KEY is not set on this server")
    rec = {**keyvault.encrypt_secret(key, mk, TERMS["tenant_id"]), "set_at": store.now_iso()}
    store.db.programs.update_one({"_id": TERMS["tenant_id"]}, {"$set": {"llm_key": rec}}, upsert=True)
    pid = store.get_state().get("program_id", "")
    store.append_event(pid, "settings.llm_key_set", "maya",
                       {"last4": rec["last4"], "fingerprint": rec["fingerprint"], "alg": rec["alg"]})
    return keyvault.public_view(rec)


# Security layer: headers, cross-site check, login lockout, /api/security and /security.
# Added last so it wraps every route and the login check above. See app/security.py.
from . import security  # noqa: E402
security.install(app)
