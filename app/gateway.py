"""The gateway: plain, deterministic code. Scores come from here, never from the model.

Agent Exposure Limit = Sensitivity x Reach x Irreversibility (each 1-3), from Bounded Agency:
  1-4 auto (logged), 5-11 human approval, 12-27 blocked. Any hard rule blocks, whatever the score.
Ceiling is a camera: no action here moves money. Spec: docs/BACKEND_SPEC.md section 5.
"""
import re

SCORES = {  # (sensitivity, reach, irreversibility)
    "send_reminder": (1, 1, 1),
    "request_evidence": (1, 1, 1),
    "escalate": (1, 2, 3),
    "mark_resolved": (2, 1, 3),
    "update_payee": (3, 3, 3),
}
WHAT = {  # {mga} and {insurer} are the program's short names (ctx["names"]); the demo's by default
    "send_reminder": "Send {mga} a reminder about this item",
    "request_evidence": "Ask {mga} for evidence (deposit slip, bank record)",
    "escalate": "Escalate to {insurer}'s delegated-authority team",
    "mark_resolved": "Close this finding",
    "update_payee": "Change {insurer}'s receiving bank account",
}
DEMO_NAMES = {"insurer": "Harbor", "mga": "Coastline", "analyst": "Maya"}
_TARGET = re.compile(r"^[A-Za-z0-9:_.\-]{1,64}$")


def decide(proposal: dict, ctx: dict) -> dict:
    action = proposal.get("action")
    n = {**DEMO_NAMES, **(ctx.get("names") or {})}
    hard = []
    if ctx.get("kill"):
        hard.append("KILL_SWITCH: the kill switch is on; the agent may not act")
    if action not in SCORES:
        hard.append(f"UNKNOWN_ACTION: '{action}' is not an allowed action")
        s, r, i = 3, 3, 3
    else:
        s, r, i = SCORES[action]
    if action == "update_payee":
        hard.append(f"PAYEE_LOCK: {n['insurer']}'s bank account is fixed in the program terms and never changes by email")
    fid = proposal.get("finding_id")
    if not fid or fid not in ctx.get("finding_ids", set()):
        hard.append(f"NO_FINDING: '{fid}' is not an open finding; every proposal must point to one")
    target = proposal.get("target_id")
    if target is not None and (not isinstance(target, str) or not _TARGET.match(target)
                               or re.search(r"\d{8,}", target)):
        hard.append("BAD_TARGET: target_id must be a short ID, never an account number")
    exposure = s * r * i
    if hard:
        outcome = "blocked"
    elif exposure <= 4:
        outcome = "auto"
    elif exposure <= 11:
        outcome = "approval"
    else:
        outcome = "blocked"
    if hard:
        reason = "Blocked by a hard rule, whatever the score."
    elif outcome == "auto":
        reason = f"Exposure {exposure} is in the 1-4 band: the agent may act alone. Logged."
    elif outcome == "approval":
        reason = f"Exposure {exposure} is in the 5-11 band: {n['analyst']} must click Approve."
    else:
        reason = f"Exposure {exposure} is in the 12-27 band: too risky for an agent."
    return {"outcome": outcome,
            "score": {"sensitivity": s, "reach": r, "irreversibility": i, "exposure": exposure},
            "hard_rules": hard, "reason": reason, "what": WHAT[action].format(**n) if action in WHAT else str(action)}
