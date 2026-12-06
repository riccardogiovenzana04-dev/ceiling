# bounded-agency

**Safety that lives outside the model.** Your AI agent proposes actions. Plain code scores each one and decides: the agent acts alone, a person approves, or it's blocked. Every step goes into a hash-chained log, and a kill switch stops everything. The model never sees or sets a score, so it can't be talked out of the rules.

Standard library only (Python 3.9+), about 300 lines. It's the safety layer of [Ceiling](https://github.com/riccardogiovenzana04-dev/ceiling), where it decides what an AI agent may do with an insurer's premium money.

## Why

From the paper *[When the Guardrails Come Off](https://github.com/riccardogiovenzana04-dev/ceiling/blob/main/docs/paper/When-the-Guardrails-Come-Off.pdf)* (Riccardo Aleinikov Giovenzana): the rules inside a model protect only the copies its maker controls. A prompt injection, a fine-tune or an open-weight copy can remove them. So the rules that matter have to be ordinary code the model can't reach.

## The rule

Every action gets three scores from you, in code, each 1 to 3:

| | 1 | 2 | 3 |
|---|---|---|---|
| **Sensitivity**: how much is at stake | trivial | personal or business data | money, identity, legal |
| **Reach**: who it touches | only you | one outside party | many people, or money moves |
| **Irreversibility**: how hard to undo | trivial | takes effort | can't be undone |

**Agent Exposure Limit = Sensitivity × Reach × Irreversibility**, from 1 to 27:

| Exposure | What happens |
|---|---|
| **1–4** | The agent acts alone. Logged. |
| **5–11** | A person must approve. The gateway decides again at the moment they click, in case anything changed. |
| **12–27** | Blocked. |

**Hard rules block whatever the score:** the kill switch, any action you didn't list, and any rule you add (a spending limit, "bank details never change by email", "only during business hours").

## Install

    pip install "git+https://github.com/riccardogiovenzana04-dev/ceiling.git"

Or copy the `bounded_agency/` folder into your project: it has no dependencies.

## Use it

```python
from bounded_agency import Action, Gateway, Guard, JsonlLog

ACTIONS = {
    "tag_expense": Action(1, 1, 1, "Tag an expense"),           # 1  -> runs alone
    "reimburse":   Action(2, 2, 2, "Reimburse an employee"),    # 8  -> a person approves
    "change_bank": Action(3, 3, 3, "Change bank details"),      # 27 -> blocked
}

def limit(proposal, ctx):  # a hard rule: return a reason to block, or None
    if proposal.get("amount_cents", 0) > ctx["max_cents"]:
        return "OVER_LIMIT: over the per-payment limit"

guard = Guard(Gateway(ACTIONS, rules=[limit], approver="a manager"),
              JsonlLog("audit.jsonl"),
              context=lambda: {"max_cents": 50_000})  # facts from YOUR systems, never from the model

# Whatever your model returned:
r = guard.propose({"action": "reimburse", "amount_cents": 12_000}, execute=pay)
r["status"]                 # "done", "waiting" or "blocked"
r["decision"]["reason"]     # "Exposure 8 is in the 5-11 band: a manager must click Approve."

guard.approve(r["id"], by="maya", execute=pay)   # re-checked first; refused if anything changed
guard.set_kill(True, by="security")              # everything stops: proposals blocked, approvals refused
guard.log.verify()                               # {"ok": True, "checked": 9}, or where it was edited
```

A complete runnable example, with no AI or keys needed: [examples/guarded_agent.py](../examples/guarded_agent.py) (`python3 examples/guarded_agent.py`). It shows an agent fooled by an email, every outcome, the kill switch refusing an approval, and an edited log being caught.

## The pieces

| | What it does |
|---|---|
| `Action(s, r, i, describe)` | One allowed action with its fixed scores |
| `Gateway(actions, rules, auto_max=4, approval_max=11)` | `decide(proposal, context)` → `{outcome, score, hard_rules, reason, what}`. Never raises; a rule that crashes blocks (fails closed). |
| `Guard(gateway, log, kill, context)` | The whole loop: propose → decide → log → run, wait or block; `approve`, `reject`, `pending`, `set_kill` |
| `KillSwitch(path=None)` | On = the agent stops. With a path, it survives restarts. |
| `MemoryLog()`, `JsonlLog(path)` | Hash-chained logs. `verify()` recomputes every hash. |
| `new_event`, `verify`, `canonical` | The chain itself, to put it in any database (Ceiling writes it to MongoDB Atlas) |
| `untrusted(*texts)` | Wraps outside text (emails, web pages) for a prompt as data, not instructions |

## Honest limits

- **The scores are only as good as your judgement.** The gateway enforces them; it doesn't choose them.
- **The log is tamper-evident, not immutable.** Anyone who can write its storage can change it; `verify()` shows where. Make it strong by giving your app a login that can only *add* entries, and by keeping a copy of the latest hash somewhere else. Ceiling's MongoDB role script is in [deploy/atlas_roles.sh](../deploy/atlas_roles.sh).
- **`untrusted()` lowers the odds of a prompt injection; it doesn't stop one.** That's the point of the gateway: when the model is fooled, its proposal still meets the rules.
- **The agent must not have another way to act.** If it holds the bank's API key itself, no gateway helps. Only the code behind `execute` should hold credentials.
