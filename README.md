# Ceiling

**Continuous oversight of the premium money insurers delegate to MGAs. The AI agent is bold enough to act, and safe enough to trust.**

Built at the Agentic Finance Hack (tokens&, Monk, NYC), December 5, 2026. Track: Agentic Payments, plus Compliance & Financial Crime.

> **Direction changed on 2026-12-05.** Ceiling is no longer an accounts-payable agent. It now monitors premium money held by MGAs on behalf of insurers. Older ideas have been removed. If you are an AI agent, read [CLAUDE.md](CLAUDE.md) first.

## The problem

An MGA (managing general agent) sells insurance and collects premiums for an insurer. It holds that money in a premium trust account before passing it on. **The insurer usually finds out the money is late, missing or stolen at the next audit, or when a customer's claim is denied.** Losses build up between checks:

- **UK (FCA, 2024):** a broker's director misused client money for **about 23 months**. Customers were left uninsured without knowing, and at least one claim was rejected.
- **India (IRDAI, 2025):** broker UIB paid insurers up to **1,151 days late**. It was found only during a regulator inspection.

Evidence and sources: [research/README.md](research/README.md).

## What Ceiling does

**Pitch line:** *"You'll find this at next year's audit. We show it to you on day 3."*

- **The MGA's evidence lives on Archil.** Premium reports (bordereaux), trust-account bank statements and remittance advices go on a shared disk. The insurer's agent has read-only access. Each file's hash is recorded, so a file changed later is detected.
- **The agent only proposes.** It reconciles the files inside Archil's isolated sandbox. It proposes actions such as chasing a late payment, escalating, or releasing commission. It never moves money.
- **A gateway decides.** The gateway is plain code with fixed rules, so it can't be talked out of them. It scores every action with the **Agent Exposure Limit**: Sensitivity × Reach × Irreversibility, each from 1 to 3.
  - **1–4:** the agent acts alone, and the action is logged.
  - **6–9:** a human must click Approve.
  - **12–27:** blocked.

  Some rules block regardless of score: any change to the insurer's bank details, commission above what was earned, or the trust balance falling below what is owed.
- **A hash-chained log in MongoDB Atlas.** Only the gateway can add entries, and its database user can insert but not edit. A "Verify chain" button re-checks every hash.
- **A watcher.** Fixed rules detect problems, and Gemini explains them in plain English.
- **A kill switch** stops the agent instantly.

**Demo attacks:**
- A diverted $1,200 premium.
- A fake "insurer changed bank details" email. The agent is fooled, but the gateway scores it 27 and blocks it.
- A $300 monthly skim from the trust account.

The model gets fooled. The money doesn't move.

## Start here

| If you want to... | Read |
|---|---|
| Build it | [research/implementation/BUILD_PLAN.md](research/implementation/BUILD_PLAN.md) |
| Pitch it | [docs/PITCH.md](docs/PITCH.md) |
| Check the evidence | [research/README.md](research/README.md) |

## Credit

Based on **Bounded Agency**, from Riccardo Aleinikov Giovenzana's cybersecurity risk management paper *"When the Guardrails Come Off"*: *the rules inside a model protect only the copies its maker controls.*

Read the paper: [docs/paper/When-the-Guardrails-Come-Off.pdf](docs/paper/When-the-Guardrails-Come-Off.pdf)

## Status

🚧 Being built today.
