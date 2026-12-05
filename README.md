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

## Run the demo

    uv venv .venv && uv pip install -r requirements.txt     # once
    cp .env.example .env                                     # then fill in your keys
    .venv/bin/uvicorn app.main:app --port 8000

Open http://localhost:8000 and click **Run January**, then February and March.

- **Agent:** Gemma via Ollama if it's downloaded, otherwise Gemini if `GEMINI_API_KEY` is set, otherwise saved proposals labelled "model offline". The gateway and watcher never depend on a model.
- **Verify chain** recomputes every hash in the MongoDB log with the read-only login.
- **Tamper (demo)** plays the MGA quietly editing a statement on Archil; **Verify evidence** catches it.
- **Reset** starts a fresh run. Nothing is deleted: the gateway's database login cannot delete.

Code: `app/gateway.py` (Exposure Limit and hard rules), `app/store.py` (hash-chained log), `app/agent.py`, `app/watcher.py`, `app/evidence.py` (Archil), `app/engine.py`, `app/static/index.html`.

## Get the open-weight model (Gemma) on your laptop

The model is too big for GitHub (about 3.4 GB), so the repo holds a script that downloads it from **Ollama's official library** and then **checks its fingerprint** against our approved list in [models/approved_models.json](models/approved_models.json). If the weights don't match the approved copy, the script refuses it. That's Bounded Agency's "know your models" and "check the fingerprint" in practice.

1. Install Ollama from the official site: Mac `brew install ollama` or [ollama.com/download](https://ollama.com/download) (Mac, Windows, Linux). Open it once so it's running.
2. From the repo folder, run:

       ./scripts/setup_model.sh

3. You should see `✓ gemma3:4b fingerprint matches the approved copy`. Use good wifi: it's about 3.4 GB.

Windows without bash: run `ollama pull gemma3:4b` instead and ask a teammate to check the fingerprint.

## Credit

Based on **Bounded Agency**, from Riccardo Aleinikov Giovenzana's cybersecurity risk management paper *"When the Guardrails Come Off"*: *the rules inside a model protect only the copies its maker controls.*

Read the paper: [docs/paper/When-the-Guardrails-Come-Off.pdf](docs/paper/When-the-Guardrails-Come-Off.pdf)

## Status

🚧 Being built today.
