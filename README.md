# Ceiling

**An AI finance agent that is bold enough to act and safe enough to trust.**

Built at the Agentic Finance Hack (tokens&, Monk, NYC), December 5, 2026.

## The idea, in plain English

Ceiling is an accounts-payable agent: it reads invoices and pays suppliers by itself.
It runs on an **open-weight model (Gemma)** on our own laptop, so invoice and bank data never leave the machine.

Open-weight models can have their safety rules removed in minutes. So Ceiling does not trust the model.
**All the safety lives outside the model:**

- **The agent only proposes.** It has no direct power to move money.
- **A gateway decides.** It is plain code with fixed rules, so it cannot be talked out of them. It scores every action with the
  **Agent Exposure Limit = Sensitivity × Reach × Irreversibility** (each 1 to 3):
  - **1–4:** the agent acts alone, and it is logged
  - **6–9:** a human must click Approve
  - **12–27:** blocked
- **An external log the agent cannot edit,** stored in MongoDB Atlas. Only the gateway can add entries, and nobody can change them.
- **An external watcher** (Gemini, a different model) reads the log constantly and raises alarms on suspicious patterns.
- **A kill switch** stops the agent instantly.

In the demo, a malicious actor attacks the agent with a poisoned invoice, a fake CEO wire request, and a theft split into many small payments.
The model gets fooled. The money doesn't move.

## Credit

Based on **Bounded Agency**, from Riccardo Aleinikov Giovenzana's cybersecurity risk management paper
*"When the Guardrails Come Off"*: *the rules inside a model protect only the copies its maker controls.*

## Status

🚧 Being built today. Setup instructions coming soon.

## Research

Evidence on insurance premium flows, go-to-market fit and sponsor platforms: see [research/README.md](research/README.md).
