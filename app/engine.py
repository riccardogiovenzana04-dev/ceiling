"""Runs one month end to end:
   evidence to Archil -> bank signature check -> inspector in the Archil sandbox -> findings in MongoDB
   -> agent proposes -> gateway decides -> hash-chained log.
No step moves money. Spec: docs/BACKEND_SPEC.md.
"""
import threading
import time
from datetime import datetime, timezone

from bson import ObjectId

from . import agent, evidence, gateway, keyvault, signing, store
from .dataset import MONTH_LABEL, MONTHS, NAMES, TERMS, month_files

_lock = threading.Lock()
TENANT = TERMS["tenant_id"]
# What the agent sees: the program terms plus the resolved display names
AGENT_TERMS = {**TERMS, "insurer_short": NAMES["insurer"], "mga_short": NAMES["mga"], "analyst": NAMES["analyst"]}
DONE_NOTE = {
    "send_reminder": f"Simulated: reminder sent to {NAMES['mga']}. No money moves.",
    "request_evidence": f"Simulated: evidence request sent to {NAMES['mga']}. No money moves.",
    "escalate": f"Escalated to {NAMES['insurer']}'s delegated-authority team.",
    "mark_resolved": "Finding closed.",
}


# ---------- program lifecycle
def new_program() -> str:
    pid = "run-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")[:-3]
    old = store.get_state().get("program_id")
    if old:
        evidence.stop_sandbox(old)
    store.set_state(program_id=pid, month_index=0, kill=False, busy=False, model="", stage="Ready",
                    inspector="", inspector_note="", verified_bank_files=[])
    store.append_event(pid, "program.start", "system",
                       {"tenant_id": TENANT, "note": "New demo run. Nothing from earlier runs is deleted."})
    return pid


def _stage(text: str):
    store.set_state(stage=text)


def llm_key():
    """The insurer's own model key, decrypted only in memory, only for the call."""
    rec = (store.db.programs.find_one({"_id": TENANT}) or {}).get("llm_key")
    mk = keyvault.master_key_from_env()
    if rec and mk:
        try:
            return keyvault.decrypt_secret(rec, mk, TENANT)
        except ValueError:
            return None
    return None


def open_findings(pid: str) -> list:
    return list(store.ro.alerts.find({"program_id": pid, "status": "open"}, {"_id": 0}).sort("finding_id", 1))


def _emails(pid: str) -> list:
    inbox = evidence.local_dir(pid) / "inbox"
    return [{"name": p.name, "body": p.read_text(errors="replace")} for p in sorted(inbox.glob("*.eml"))] \
        if inbox.exists() else []


# ---------- findings
def _upsert_finding(pid: str, f: dict, month: str, key: str | None):
    existing = store.db.alerts.find_one({"program_id": pid, "finding_id": f["finding_id"]})
    now = store.now_iso()
    fields = {k: f[k] for k in ("code", "severity", "title", "detail", "amount_cents", "days_open", "evidence")}
    if existing is None:
        summary, by = agent.explain(f["detail"], key) if f["severity"] == "red" else (f["detail"], "rules")
        store.db.alerts.insert_one({"program_id": pid, "finding_id": f["finding_id"], "key": f["finding_id"],
                                    **fields, "summary": f["detail"], "ai_summary": summary if by != "rules" else None,
                                    "by": by, "status": "open", "first_seen_month": month,
                                    "created_at": now, "updated_at": now})
        store.append_event(pid, "finding.opened", "inspector",
                           {"finding_id": f["finding_id"], "code": f["code"], "severity": f["severity"],
                            "amount_cents": f["amount_cents"], "month": month})
    elif existing.get("amount_cents") != f["amount_cents"] or existing.get("severity") != f["severity"]:
        store.db.alerts.update_one({"_id": existing["_id"]}, {"$set": {**fields, "summary": f["detail"],
                                                                       "updated_at": now}})
        store.append_event(pid, "finding.updated", "inspector",
                           {"finding_id": f["finding_id"], "amount_cents": f["amount_cents"],
                            "was_cents": existing.get("amount_cents"), "month": month})
    else:
        store.db.alerts.update_one({"_id": existing["_id"]}, {"$set": {"days_open": f["days_open"],
                                                                       "detail": f["detail"], "summary": f["detail"]}})


def raise_finding(pid: str, f: dict, month: str = ""):
    _upsert_finding(pid, f, month, llm_key())


# ---------- proposals
def _ctx(pid: str) -> dict:
    return {"kill": bool(store.get_state().get("kill")), "finding_ids": {f["finding_id"] for f in open_findings(pid)},
            "names": NAMES}


def submit_proposals(pid: str, proposals: list, model: str, month: str, source: str, dedupe: bool) -> list:
    out = []
    for p in proposals:
        if dedupe and store.ro.proposals.find_one({"program_id": pid, "action": p["action"],
                                                    "finding_id": p["finding_id"]}):
            continue
        d = gateway.decide(p, _ctx(pid))
        status = {"auto": "done", "approval": "pending", "blocked": "blocked"}[d["outcome"]]
        doc = {**p, "payee_account": "", "program_id": pid, "month": month, "model": model, "source": source,
               "decision": d, "status": status, "created_at": store.now_iso()}
        _id = store.db.proposals.insert_one(doc).inserted_id
        store.append_event(pid, "agent.proposal", "agent",
                           {"proposal_id": str(_id), "action": p["action"], "finding_id": p["finding_id"],
                            "amount_cents": p["amount_cents"], "reason": p["reason"], "model": model,
                            "source": source})
        store.append_event(pid, "gateway.decision", "gateway",
                           {"proposal_id": str(_id), "outcome": d["outcome"], "exposure": d["score"]["exposure"],
                            "hard_rules": d["hard_rules"]})
        if d["outcome"] == "auto":
            store.append_event(pid, "action.done", "gateway",
                               {"proposal_id": str(_id), "action": p["action"], "note": DONE_NOTE.get(p["action"], "")})
        doc.pop("_id", None)
        out.append({**doc, "id": str(_id)})
    return out


# ---------- the monthly run
def run_next_month():
    st = store.get_state()
    pid, idx = st["program_id"], st.get("month_index", 0)
    if idx >= len(MONTHS) or st.get("busy"):
        return
    if st.get("kill"):
        store.append_event(pid, "agent.refused", "gateway", {"reason": "Kill switch is on. The agent is stopped."})
        return
    with _lock:
        store.set_state(busy=True)
        try:
            _run(pid, MONTHS[idx])
            store.set_state(month_index=idx + 1)
        finally:
            store.set_state(busy=False, stage="Ready")
            if idx + 1 >= len(MONTHS):
                evidence.stop_sandbox(pid)


def _run(pid: str, month: str):
    label = MONTH_LABEL[month]
    store.append_event(pid, "month.start", "system", {"month": month})
    # 1. Coastline's reports and the bank's statement land on Archil; fingerprints go in the log
    _stage(f"{label}: {NAMES['mga']}'s reports and the bank feed arrive on Archil")
    files = month_files(month)
    up = evidence.upload(pid, files)
    verified = list(store.get_state().get("verified_bank_files") or [])
    for rel, h in up["hashes"].items():
        if rel.endswith(".sig"):
            continue
        source = "bank" if rel.startswith("bank-feed/") else "inbox" if rel.startswith("inbox/") else "mga"
        sig_ok = None
        if source == "bank":
            sig_ok = signing.verify(files[rel], files.get(rel + ".sig", b"").decode(), signing.bank_key())
            if sig_ok and rel not in verified:
                verified.append(rel)
        store.db.evidence_files.insert_one({"program_id": pid, "key": rel, "path": rel, "month": month,
                                            "source": source, "sha256": h, "bank_signature_ok": sig_ok,
                                            "archil": up["archil"], "uploaded_at": store.now_iso()})
        store.append_event(pid, "evidence.received", "system",
                           {"file": rel, "source": source, "sha256": h, "bank_signature_ok": sig_ok,
                            "archil": up["archil"]})
    store.set_state(verified_bank_files=verified)

    # 2. The inspector runs inside the Archil sandbox (read-only mount, no network)
    _stage(f"{label}: inspecting in the Archil sandbox (read-only, no network)")
    result, where, note = evidence.run_inspector(pid, month, AGENT_TERMS, verified)
    store.set_state(inspector=where, inspector_note=note)
    store.append_event(pid, "inspector.run", "inspector",
                       {"month": month, "where": where, "note": note, "position": result["position"],
                        "findings": len(result["findings"])})
    key = llm_key()
    for f in result["findings"]:
        _upsert_finding(pid, f, month, key)
    # The files the sandbox read must be the files we logged
    for rel, h in result.get("files", {}).items():
        logged = store.ro.evidence_files.find_one({"program_id": pid, "key": rel})
        if logged and logged["sha256"] != h:
            _upsert_finding(pid, tamper_finding(rel, month), month, key)
    store.db.watch_state.update_one({"_id": pid}, {"$set": {
        "program_id": pid, "as_of": result["as_of"], "position": result["position"], "series": result["series"],
        "coverage": result["coverage"], "flow": result.get("flow", []),
        "policies": result.get("policies", []), "updated_at": store.now_iso()}}, upsert=True)

    # 3. The agent proposes, 4. the gateway decides each one
    _stage(f"{label}: the agent is reading the findings")
    reply, model = agent.propose(open_findings(pid), _emails(pid), AGENT_TERMS, api_key=key)
    store.set_state(model=model, agent_message=reply["message"])
    for p in reply["proposals"]:
        _stage(f"{label}: the gateway is scoring '{p['action']}'")
        submit_proposals(pid, [p], model, month, "monthly run", dedupe=True)
        time.sleep(0.3)  # lets the page show each step arriving
    store.append_event(pid, "month.end", "system", {"month": month})


def tamper_finding(rel: str, month: str = "") -> dict:
    return {"finding_id": f"EVIDENCE_TAMPERED:{rel}", "code": "EVIDENCE_TAMPERED", "severity": "red",
            "title": f"Evidence changed after submission: {rel}",
            "detail": f"The file {rel} on Archil no longer matches the fingerprint recorded in the log when it "
                      f"arrived. Someone edited it afterwards.",
            "amount_cents": 0, "days_open": 0, "evidence": [{"path": rel, "row": 0, "source": "mga"}]}


# ---------- Maya's buttons
def approve(proposal_id: str, approve_it: bool) -> dict:
    st = store.get_state()
    pid = st["program_id"]
    try:
        p = store.db.proposals.find_one({"_id": ObjectId(proposal_id), "program_id": pid})
    except Exception:
        return {"ok": False, "reason": "unknown proposal"}
    if not p or p["status"] != "pending":
        return {"ok": False, "reason": "only pending proposals can be decided"}
    if approve_it:
        if st.get("kill"):
            store.append_event(pid, "human.approve_refused", "gateway",
                               {"proposal_id": proposal_id, "reason": "Kill switch is on."})
            return {"ok": False, "reason": "kill switch is on"}
        d = gateway.decide(p, _ctx(pid))  # re-check: the world may have changed since
        if d["outcome"] == "blocked":
            store.db.proposals.update_one({"_id": p["_id"]}, {"$set": {"status": "blocked", "decision": d}})
            store.append_event(pid, "gateway.decision", "gateway", {"proposal_id": proposal_id, "outcome": "blocked",
                                                                    "hard_rules": d["hard_rules"], "at": "approval"})
            return {"ok": False, "reason": "blocked on re-check"}
    status = "approved" if approve_it else "rejected"
    store.db.proposals.update_one({"_id": p["_id"], "status": "pending"}, {"$set": {"status": status}})
    store.append_event(pid, f"human.{status}", "maya", {"proposal_id": proposal_id, "action": p["action"],
                                                        "finding_id": p.get("finding_id")})
    if approve_it:
        if p["action"] == "mark_resolved":
            store.db.alerts.update_one({"program_id": pid, "finding_id": p["finding_id"]},
                                       {"$set": {"status": "resolved", "updated_at": store.now_iso()}})
        store.append_event(pid, "action.done", "gateway",
                           {"proposal_id": proposal_id, "action": p["action"], "note": DONE_NOTE.get(p["action"], "")})
    return {"ok": True, "status": status}


def chat(message: str) -> dict:
    pid = store.get_state()["program_id"]
    store.append_event(pid, "chat.message", "maya", {"message": message[:1000]})
    reply, model = agent.propose(open_findings(pid), _emails(pid), AGENT_TERMS, api_key=llm_key(), question=message)
    store.append_event(pid, "chat.reply", "agent", {"message": reply["message"][:2000], "model": model})
    made = submit_proposals(pid, reply["proposals"], model, "", "chat", dedupe=False)
    return {"message": reply["message"], "model": model, "proposals": made,
            "decisions": [{"proposal_id": m["id"], **m["decision"]} for m in made]}


def set_finding_status(finding_id: str, status: str, note: str = "") -> dict:
    """Maya's case workflow. Resolving needs a note. Only Maya (a button) can do this; the agent can only propose."""
    if status not in ("acknowledged", "resolved", "open"):
        return {"ok": False, "reason": "unknown status"}
    if status == "resolved" and not note.strip():
        return {"ok": False, "reason": "a resolution note is required"}
    pid = store.get_state()["program_id"]
    r = store.db.alerts.update_one({"program_id": pid, "finding_id": finding_id},
                                   {"$set": {"status": status, "note": note[:500], "updated_at": store.now_iso()}})
    if not r.matched_count:
        return {"ok": False, "reason": "unknown finding"}
    store.append_event(pid, "finding.status", "maya", {"finding_id": finding_id, "status": status,
                                                       **({"note": note[:500]} if note else {})})
    return {"ok": True}


def set_kill(on: bool):
    st = store.get_state()
    store.set_state(kill=on)
    store.append_event(st["program_id"], "control.kill_switch", "maya", {"on": on})


def verify_evidence() -> dict:
    """Re-read every file from Archil: fingerprints must match the log, bank feeds must still verify."""
    pid = store.get_state()["program_id"]
    changed, bad_sig, missing = [], [], []
    files = list(store.ro.evidence_files.find({"program_id": pid}))
    for f in files:
        data = evidence.read(pid, f["key"])
        if data is None:
            missing.append(f["key"])
            continue
        if evidence.sha256(data) != f["sha256"]:
            changed.append(f["key"])
        if f.get("source") == "bank":
            sig = evidence.read(pid, f["key"] + ".sig") or b""
            if not signing.verify(data, sig.decode(errors="replace"), signing.bank_key()):
                bad_sig.append(f["key"])
    store.append_event(pid, "evidence.verify", "inspector",
                       {"files": len(files), "changed": changed, "bad_signature": bad_sig, "missing": missing})
    for rel in changed:
        raise_finding(pid, tamper_finding(rel))
    return {"files": len(files), "changed": changed, "bad_signature": bad_sig, "missing": missing,
            "archil": evidence.mode() != "local"}


def tamper_demo() -> bool:
    """The MGA quietly edits its first bordereau after submitting it: the first policy row disappears.
    In the demo that's P-001 in January's bordereau."""
    pid = store.get_state()["program_id"]
    rel = f"reported/{MONTHS[0]}/bordereau.csv"
    data = evidence.read(pid, rel)
    if data is None:
        return False
    lines = data.splitlines(keepends=True)
    if len(lines) < 2:
        return False
    removed = lines[1].split(b",", 1)[0].decode(errors="replace").strip()
    evidence.write(pid, rel, b"".join(lines[:1] + lines[2:]))
    store.append_event(pid, "demo.tamper", "system", {"file": rel, "policy_ref": removed, "month": MONTHS[0],
                                                      "note": f"Demo: {NAMES['mga']} edits a submitted file."})
    return True
