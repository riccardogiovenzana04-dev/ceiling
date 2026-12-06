"""Bounded Agency: safety that lives outside the model.

An AI agent proposes actions. Plain code scores each one (Sensitivity × Reach × Irreversibility) and decides:
the agent acts alone, a person approves, or it's blocked. Every step goes into a hash-chained log, and a kill
switch stops the agent. The model never sees or sets a score, so it can't be talked out of the rules.

From the paper "When the Guardrails Come Off" (Riccardo Aleinikov Giovenzana): the rules inside a model protect
only the copies its maker controls, so safety has to live outside the model. Used in production code by
Ceiling (https://github.com/riccardogiovenzana04-dev/ceiling). Guide: bounded_agency/README.md.

    from bounded_agency import Action, Gateway, JsonlLog, KillSwitch
"""
from .gateway import APPROVAL, AUTO, BLOCKED, Action, Gateway, recheck
from .guard import Guard, KillSwitch
from .log import GENESIS, JsonlLog, MemoryLog, canonical, hash_event, new_event, verify
from .prompt import untrusted

__all__ = ["Action", "Gateway", "recheck", "AUTO", "APPROVAL", "BLOCKED", "Guard", "KillSwitch",
           "MemoryLog", "JsonlLog", "new_event", "verify", "hash_event", "canonical", "GENESIS", "untrusted"]
__version__ = "0.1.0"
