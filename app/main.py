"""Ceiling: one FastAPI app. Run with:  .venv/bin/uvicorn app.main:app --port 8000"""
import threading
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from . import agent, engine, evidence, store, watcher
from .demo_data import MONTH_LABEL, MONTHS, TERMS, money

app = FastAPI(title="Ceiling")
STATIC = Path(__file__).parent / "static"


@app.on_event("startup")
def startup():
    store.ensure_indexes()
    if not store.get_state().get("program_id"):
        engine.new_program()
    store.set_state(busy=False, stage="Ready")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


def _clean(doc: dict) -> dict:
    doc = dict(doc)
    if "_id" in doc:
        doc["id"] = str(doc.pop("_id"))
    return doc


@app.get("/api/state")
def state():
    st = store.get_state()
    pid = st["program_id"]
    m = watcher.metrics(pid)
    idx = st.get("month_index", 0)
    provider, model = agent.available_model()
    return {
        "program_id": pid,
        "month_index": idx,
        "months": [{"key": k, "label": MONTH_LABEL[k]} for k, *_ in MONTHS],
        "next_month": MONTH_LABEL[MONTHS[idx][0]] if idx < len(MONTHS) else None,
        "busy": bool(st.get("busy")),
        "stage": st.get("stage", "Ready"),
        "kill": bool(st.get("kill")),
        "model": st.get("model") or (f"{provider}:{model}" if model else "model offline (saved proposals)"),
        "archil": evidence.ARCHIL_OK,
        "terms": TERMS,
        "headline": {"at_risk_cents": m["gap_cents"], "at_risk": money(m["gap_cents"]),
                     "oldest_days": watcher.oldest_item_days(pid),
                     "owed": money(m["owed_cents"]), "trust": money(m["trust_cents"])},
        "series": m["series"],
        "proposals": [_clean(p) for p in store.ro.proposals.find({"program_id": pid}).sort("created_at", -1)],
        "alerts": [_clean(a) for a in store.ro.alerts.find({"program_id": pid}).sort("created_at", -1)],
        "log": [_clean(e) for e in store.ro.audit_events.find({"program_id": pid}).sort("seq", -1).limit(80)],
        "evidence": [_clean(f) for f in store.ro.evidence_files.find({"program_id": pid}).sort("key", 1)],
    }


@app.post("/api/run")
def run():
    threading.Thread(target=engine.run_next_month, daemon=True).start()
    return {"ok": True}


@app.post("/api/proposals/{proposal_id}/{verdict}")
def decide(proposal_id: str, verdict: str):
    engine.approve(proposal_id, verdict == "approve")
    return {"ok": True}


@app.post("/api/kill/{on}")
def kill(on: str):
    engine.set_kill(on == "on")
    return {"ok": True}


@app.post("/api/verify-chain")
def verify_chain():
    pid = store.get_state()["program_id"]
    result = store.verify_chain(pid)
    store.append_event(pid, "log.verify", "watcher", result)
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
