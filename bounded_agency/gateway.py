"""The gateway: plain code that decides what an AI agent may do. The model proposes; this decides.

Agent Exposure Limit = Sensitivity × Reach × Irreversibility, each 1 to 3, so 1 to 27.
  1-4   auto      the agent may act alone; logged
  5-11  approval  a person must approve; re-checked at the moment of approval
  12-27 blocked
Hard rules block whatever the score: the kill switch, an unknown action, and any rule you add.
Scores are set by you, per action, in code. The model never sees or sets them.

From Bounded Agency, in "When the Guardrails Come Off" (Riccardo Aleinikov Giovenzana).
"""
from dataclasses import dataclass, field
from typing import Callable, Optional

AUTO, APPROVAL, BLOCKED = "auto", "approval", "blocked"


@dataclass(frozen=True)
class Action:
    """One thing the agent may propose, with fixed scores (each 1-3).

    sensitivity:     how much is at stake (1 = trivial, 3 = money, identity, legal)
    reach:           who it touches (1 = internal, 2 = one outside party, 3 = many, or money movement)
    irreversibility: how hard it is to undo (1 = trivial, 3 = can't be undone)
    describe:        plain-English text for people; may use {placeholders} filled from Gateway(names=...)
    """
    sensitivity: int
    reach: int
    irreversibility: int
    describe: str = ""

    def __post_init__(self):
        for k in ("sensitivity", "reach", "irreversibility"):
            v = getattr(self, k)
            if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 3:
                raise ValueError(f"{k} must be 1, 2 or 3, got {v!r}")

    @property
    def exposure(self) -> int:
        return self.sensitivity * self.reach * self.irreversibility


# A hard rule looks at a proposal (and the context you pass) and returns a reason to block it, or None.
# The reason should start with a short CODE and a colon, e.g. "PAYEE_LOCK: bank details never change by email".
Rule = Callable[[dict, dict], Optional[str]]


@dataclass
class Gateway:
    actions: dict                            # name -> Action
    rules: list = field(default_factory=list)  # extra hard rules (see Rule)
    auto_max: int = 4                        # exposure up to this runs alone
    approval_max: int = 11                   # up to this needs a person; above is blocked
    names: dict = field(default_factory=dict)  # fills {placeholders} in describe and messages
    approver: str = "a person"               # who approves, for the reason text

    def __post_init__(self):
        if not 1 <= self.auto_max < self.approval_max <= 27:
            raise ValueError("need 1 <= auto_max < approval_max <= 27")
        for name, a in self.actions.items():
            if not isinstance(a, Action):
                raise TypeError(f"actions[{name!r}] must be an Action")

    def decide(self, proposal: dict, context: Optional[dict] = None) -> dict:
        """Decide one proposal. `proposal` needs "action"; anything else is for your rules.
        `context` is facts you trust (not from the model), e.g. {"kill": True, "open_cases": {...}}.
        Returns {"outcome", "score", "hard_rules", "reason", "what"}. Never raises on bad input."""
        ctx = context or {}
        name = proposal.get("action") if isinstance(proposal, dict) else None
        hard = []
        if ctx.get("kill"):
            hard.append("KILL_SWITCH: the kill switch is on; the agent may not act")
        act = self.actions.get(name) if isinstance(name, str) else None
        if act is None:
            hard.append(f"UNKNOWN_ACTION: '{name}' is not an allowed action")
            s = r = i = 3
        else:
            s, r, i = act.sensitivity, act.reach, act.irreversibility
        for rule in self.rules:
            try:
                why = rule(proposal if isinstance(proposal, dict) else {}, ctx)
            except Exception as e:  # a broken rule must fail closed
                why = f"RULE_ERROR: {getattr(rule, '__name__', 'rule')} failed ({type(e).__name__})"
            if why:
                hard.append(why)
        exposure = s * r * i
        if hard:
            outcome, reason = BLOCKED, "Blocked by a hard rule, whatever the score."
        elif exposure <= self.auto_max:
            outcome = AUTO
            reason = f"Exposure {exposure} is in the 1-{self.auto_max} band: the agent may act alone. Logged."
        elif exposure <= self.approval_max:
            outcome = APPROVAL
            reason = (f"Exposure {exposure} is in the {self.auto_max + 1}-{self.approval_max} band: "
                      f"{self.approver} must click Approve.")
        else:
            outcome = BLOCKED
            reason = f"Exposure {exposure} is in the {self.approval_max + 1}-27 band: too risky for an agent."
        what = act.describe.format_map(_Keep(self.names)) if act and act.describe else str(name)
        return {"outcome": outcome,
                "score": {"sensitivity": s, "reach": r, "irreversibility": i, "exposure": exposure},
                "hard_rules": hard, "reason": reason, "what": what}


class _Keep(dict):
    """For describe text: a {placeholder} with no name given stays as written instead of raising."""

    def __missing__(self, key):
        return "{" + key + "}"


def recheck(gateway: Gateway, proposal: dict, context: Optional[dict] = None) -> dict:
    """Call when a person clicks Approve. The world may have changed since the proposal (kill switch on,
    case closed), so decide again. Only an outcome of "approval" may go ahead."""
    d = gateway.decide(proposal, context)
    d["may_proceed"] = d["outcome"] == APPROVAL
    return d
