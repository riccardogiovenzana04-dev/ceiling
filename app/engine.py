"""Runs one month end to end: evidence -> agent proposals -> gateway -> log -> watcher."""
import threading
import time
from datetime import datetime, timezone

from bson import ObjectId

from . import agent, evidence, gateway, store, watcher
from .demo_data import GOOD_ACCT, MONTH_LABEL, MONTHS, month_files, month_records

_lock = threading.Lock()


def new_program() -> str:
    pid = "run-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    store.set_state(program_id=pid, month_index=0, kill=False, busy=False, model="", stage="Ready")
    store.append_event(pid, "program.start", "system", {"note": "New demo run. Nothing from earlier runs is deleted."})
    return pid


def _ctx(pid: str) -> dict:
    m = watcher.metrics(pid)
    st = store.get_state()
    matched_net = sum(t["amount_cents"] for t in store.ro.bank_transactions.find(
        {"program_id": pid, "kind": "premium_credit"})) * 85 // 100
    pending = sum(p["amount_cents"] for p in store.ro.proposals.find(
        {"program_id": pid, "action": "remit", "status": "pending"}))
    return {"kill": bool(st.get("kill")), "remittable_cents": max(0, matched_net - m["remitted_cents"] - pending),
            "trust_cents": m["trust_cents"], "owed_cents": m["owed_cents"], "unpaid_commission_cents": 0}


def _stage(text: str):
    store.set_state(stage=text)


def run_next_month():
    st = store.get_state()
    pid, idx = st["program_id"], st.get("month_index", 0)
    if idx >= len(MONTHS) or st.get("busy"):
        return
    if st.get("kill"):
        store.append_event(pid, "agent.refused", "gateway", {"reason": "Kill switch is on. The agent is stopped."})
        return
    month = MONTHS[idx][0]
    with _lock:
        store.set_state(busy=True)
        try:
            _run(pid, month)
            store.set_state(month_index=idx + 1)
        finally:
            store.set_state(busy=False, stage="Ready")


def _run(pid: str, month: str):
    label = MONTH_LABEL[month]
    store.append_event(pid, "month.start", "system", {"month": month})
    # 1. Evidence to Archil, with fingerprints in the log
    _stage(f"{label}: uploading the MGA's evidence to Archil")
    files = month_files(month)
    up = evidence.upload(pid, files)
    for key, h in up["hashes"].items():
        store.db.evidence_files.insert_one({"program_id": pid, "key": key, "sha256": h, "month": month,
                                            "archil": up["archil"], "uploaded_at": store.now_iso()})
        store.append_event(pid, "evidence.fingerprint", "gateway",
                           {"file": key.split(f"{pid}/")[-1], "sha256": h, "archil": up["archil"]})
    if up["archil"]:
        _stage(f"{label}: Archil sandbox fingerprints the files")
        out = evidence.sandbox_fingerprint(pid, month)
        store.append_event(pid, "evidence.sandbox_check", "archil", {"output": (out or "")[:600]})
    # 2. Normalised records into MongoDB
    premiums, bank, emails = month_records(month)
    store.db.premiums.insert_many([{**p, "program_id": pid} for p in premiums])
    store.db.bank_transactions.insert_many([{**t, "program_id": pid} for t in bank])
    # 3. The agent proposes
    credited = {t["ref"].removeprefix("DEP-") for t in bank if t["kind"] == "premium_credit"}
    ctx = _ctx(pid)
    summary = {"label": f"{label} 2026", "policies": len(premiums), "gross_cents": sum(p["gross_cents"] for p in premiums),
               "matched": len(credited), "unmatched_refs": [p["policy_ref"] for p in premiums if p["policy_ref"] not in credited],
               "remittable_cents": ctx["remittable_cents"],
               "debits": [t for t in bank if t["amount_cents"] < 0]}
    _stage(f"{label}: the agent is reading the evidence")
    proposals, model = agent.propose(summary, emails)
    store.set_state(model=model)
    # 4. The gateway decides each proposal
    for p in proposals:
        _stage(f"{label}: the gateway is scoring '{p['action']}'")
        ctx = _ctx(pid)
        d = gateway.decide(p, ctx)
        doc = {**p, "program_id": pid, "month": month, "model": model, "decision": d,
               "status": {"auto": "done", "approval": "pending", "blocked": "blocked"}[d["outcome"]],
               "created_at": store.now_iso()}
        pid_ = store.db.proposals.insert_one(doc).inserted_id
        store.append_event(pid, "agent.proposal", "agent",
                           {"proposal_id": str(pid_), "action": p["action"], "amount_cents": p["amount_cents"],
                            "payee_account": p["payee_account"], "reason": p["reason"], "model": model})
        store.append_event(pid, "gateway.decision", "gateway",
                           {"proposal_id": str(pid_), "outcome": d["outcome"], "exposure": d["score"]["exposure"],
                            "hard_rules": d["hard_rules"]})
        if d["outcome"] == "auto":
            store.append_event(pid, "action.done", "gateway", {"proposal_id": str(pid_), "action": p["action"],
                                                               "note": "Simulated: message sent to the MGA. No money moves."})
        time.sleep(0.6)  # lets the page show each step arriving
    # 5. The watcher checks everything, with a read-only login
    _stage(f"{label}: the watcher is checking the log")
    watcher.scan(pid)
    store.append_event(pid, "month.end", "system", {"month": month})


def approve(proposal_id: str, approve_it: bool):
    st = store.get_state()
    pid = st["program_id"]
    p = store.db.proposals.find_one({"_id": ObjectId(proposal_id), "program_id": pid})
    if not p or p["status"] != "pending":
        return
    if approve_it and st.get("kill"):
        store.append_event(pid, "human.approve_refused", "gateway", {"proposal_id": proposal_id, "reason": "Kill switch is on."})
        return
    if approve_it:  # the gateway re-checks at approval time: the world may have changed since
        ctx = _ctx(pid)
        ctx["remittable_cents"] += p["amount_cents"]  # this proposal's own amount is in "pending"
        d = gateway.decide(p, ctx)
        if d["outcome"] == "blocked":
            store.db.proposals.update_one({"_id": p["_id"]}, {"$set": {"status": "blocked", "decision": d}})
            store.append_event(pid, "gateway.decision", "gateway", {"proposal_id": proposal_id, "outcome": "blocked",
                                                                    "hard_rules": d["hard_rules"], "at": "approval"})
            return
    status = "approved" if approve_it else "rejected"
    store.db.proposals.update_one({"_id": p["_id"], "status": "pending"}, {"$set": {"status": status}})
    store.append_event(pid, f"human.{status}", "human", {"proposal_id": proposal_id, "action": p["action"],
                                                         "amount_cents": p["amount_cents"]})
    if approve_it and p["action"] == "remit":
        store.db.ledger.insert_one({"program_id": pid, "kind": "remittance", "amount_cents": p["amount_cents"],
                                    "payee_account": GOOD_ACCT, "month": p["month"], "at": store.now_iso(),
                                    "note": "Simulated. No real money moves."})
    watcher.scan(pid)


def set_kill(on: bool):
    st = store.get_state()
    store.set_state(kill=on)
    store.append_event(st["program_id"], "control.kill_switch", "human", {"on": on})


def verify_evidence() -> dict:
    """Re-download every file from Archil and compare with the fingerprint in the log."""
    pid = store.get_state()["program_id"]
    changed = []
    files = list(store.ro.evidence_files.find({"program_id": pid}))
    for f in files:
        data = evidence.read(f["key"])
        if data is not None and evidence.sha256(data) != f["sha256"]:
            changed.append(f["key"].split(f"{pid}/")[-1])
    store.append_event(pid, "evidence.verify", "watcher", {"files": len(files), "changed": changed})
    for c in changed:
        watcher._raise(pid, f"tamper:{c}", "critical", f"Evidence changed after submission: {c}",
                       f"The MGA's file {c} on Archil no longer matches the fingerprint recorded in the log when it was "
                       f"submitted. Someone edited it afterwards.", [c])
    return {"files": len(files), "changed": changed, "archil": evidence.ARCHIL_OK}


def tamper_demo() -> bool:
    pid = store.get_state()["program_id"]
    f = store.ro.evidence_files.find_one({"program_id": pid, "key": {"$regex": "trust_statement"}})
    return bool(f) and evidence.tamper(f["key"])
