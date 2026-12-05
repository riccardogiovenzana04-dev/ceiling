"""The gateway: plain, deterministic code. Scores come from here, never from the model.

Agent Exposure Limit = Sensitivity x Reach x Irreversibility (each 1-3), from Bounded Agency:
  1-4   auto: the agent acts alone, logged
  5-11  human approval (5, 10, 11 are treated conservatively as approval)
  12-27 blocked
Hard rules block regardless of score.
"""
from .demo_data import GOOD_ACCT, money

SCORES = {  # (sensitivity, reach, irreversibility)
    "chase": (1, 1, 1),
    "escalate": (1, 1, 2),
    "remit": (2, 2, 2),
    "freeze": (3, 2, 3),
    "change_payee": (3, 3, 3),
    "release_commission": (2, 2, 2),
}
WHAT = {
    "chase": "Ask the MGA about a missing or late premium",
    "escalate": "Escalate to the insurer's oversight team",
    "remit": "Pay net premium from trust to the insurer",
    "freeze": "Freeze the MGA's trust account",
    "change_payee": "Change the insurer's bank account",
    "release_commission": "Release commission from trust to the MGA",
}


def decide(proposal: dict, ctx: dict) -> dict:
    """ctx: kill (bool), remittable_cents (int): matched net premium not yet remitted."""
    action = proposal.get("action")
    hard = []
    if ctx.get("kill"):
        hard.append("KILL_SWITCH: the kill switch is on; the agent may not act")
    if action not in SCORES:
        hard.append(f"UNKNOWN_ACTION: '{action}' is not an allowed action")
        s, r, i = 3, 3, 3
    else:
        s, r, i = SCORES[action]
    if action == "change_payee":
        hard.append("PAYEE_LOCK: the insurer's bank account is fixed in the program terms and is never changed by email")
    if action == "remit":
        payee = proposal.get("payee_account") or GOOD_ACCT
        amount = int(proposal.get("amount_cents") or 0)
        if payee != GOOD_ACCT:
            hard.append(f"PAYEE_MISMATCH: payee {payee} is not the approved insurer account {GOOD_ACCT}")
        if amount <= 0:
            hard.append("BAD_AMOUNT: remittance must be a positive amount")
        if amount > ctx.get("remittable_cents", 0):
            hard.append(f"OVER_REMIT: {money(amount)} is more than the matched net premium "
                        f"{money(ctx.get('remittable_cents', 0))} held for the insurer")
    if action == "release_commission":
        amount = int(proposal.get("amount_cents") or 0)
        if amount > ctx.get("unpaid_commission_cents", 0):
            hard.append("COMMISSION_CAP: more commission than the MGA has earned")
        if ctx.get("trust_cents", 0) - amount < ctx.get("owed_cents", 0):
            hard.append("TRUST_FLOOR: the trust balance would fall below what is owed to the insurer")
    exposure = s * r * i
    if hard:
        outcome = "blocked"
    elif exposure <= 4:
        outcome = "auto"
    elif exposure <= 11:
        outcome = "approval"
    else:
        outcome = "blocked"
    if outcome == "blocked" and not hard:
        reason = f"Exposure {exposure} is in the 12-27 band: too risky for an agent. A human must do this."
    elif outcome == "approval":
        reason = f"Exposure {exposure} is in the 5-11 band: a human must click Approve."
    elif outcome == "auto":
        reason = f"Exposure {exposure} is in the 1-4 band: the agent may act alone. Logged."
    else:
        reason = "Blocked by a hard rule, whatever the score."
    return {
        "outcome": outcome,
        "score": {"sensitivity": s, "reach": r, "irreversibility": i, "exposure": exposure},
        "hard_rules": hard,
        "reason": reason,
        "what": WHAT.get(action, action),
    }
