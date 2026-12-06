"""The gateway: plain, deterministic code. Scores come from here, never from the model.

Agent Exposure Limit = Sensitivity x Reach x Irreversibility (each 1-3), from Bounded Agency:
  1-4 auto (logged), 5-11 human approval, 12-27 blocked. Any hard rule blocks, whatever the score.
Ceiling is a camera: no action here moves money. Spec: docs/BACKEND_SPEC.md section 5.

The engine is the reusable bounded_agency package; this file is Ceiling's configuration of it: the five
actions, their scores, and three hard rules of its own (on top of the kill switch and unknown actions).
"""
import re

from bounded_agency import Action, Gateway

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
ACTIONS = {a: Action(*SCORES[a], describe=WHAT[a]) for a in SCORES}
_TARGET = re.compile(r"^[A-Za-z0-9:_.\-]{1,64}$")


def _payee_lock(p, ctx):
    if p.get("action") == "update_payee":
        return f"PAYEE_LOCK: {ctx['_names']['insurer']}'s bank account is fixed in the program terms and never changes by email"


def _no_finding(p, ctx):
    fid = p.get("finding_id")
    if not fid or fid not in ctx.get("finding_ids", set()):
        return f"NO_FINDING: '{fid}' is not an open finding; every proposal must point to one"


def _bad_target(p, ctx):
    target = p.get("target_id")
    if target is not None and (not isinstance(target, str) or not _TARGET.match(target)
                               or re.search(r"\d{8,}", target)):
        return "BAD_TARGET: target_id must be a short ID, never an account number"


RULES = [_payee_lock, _no_finding, _bad_target]


def decide(proposal: dict, ctx: dict) -> dict:
    names = {**DEMO_NAMES, **(ctx.get("names") or {})}
    gw = Gateway(ACTIONS, RULES, names=names, approver=names["analyst"])
    return gw.decide(proposal, {**ctx, "_names": names})
