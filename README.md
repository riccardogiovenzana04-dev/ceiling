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

**Pitch line:** *"Credit control tells you it's late. Ceiling tells you whether it's still there."*

The insurer already gets the MGA's own monthly reports. The new input is the MGA's trust bank account, **sent straight from the bank and signed**, compared with those reports. Ceiling only watches. It never moves money.

- **Evidence lands on Archil.** Coastline's bordereau, account current and remittance advice, plus the bank's signed daily statement for trust account …7701, go to the Archil disk. Each file's fingerprint goes into the log. A bank statement whose signature fails is ignored and flagged.
- **The inspector runs inside an Archil sandbox.** It mounts only this program's folder, read-only, with no network. Fixed rules raise findings, and the headline is **late but present (amber) vs late and gone (red)**.
- **The agent only proposes.** It uses a hosted model (Gemini Flash-Lite, on the insurer's own key) and proposes `send_reminder`, `request_evidence`, `escalate`, `update_payee` or `mark_resolved`. If no model is reachable, it uses saved proposals.
- **A gateway decides.** It scores every proposal by Sensitivity × Reach × Irreversibility. 1–4 run automatically, 5–11 need Maya's approval, and 12–27 are blocked. A bank-detail change is always blocked.
- **A hash-chained log in MongoDB Atlas.** The app's database login can insert entries but never edit or delete them.
- **Insurer's API key:** encrypted with AES-256-GCM and bound to the insurer. Only the last 4 characters are ever shown.

**Demo (Jan–Mar 2026):**
- P-001's $1,200 is reported collected but never deposited.
- A fake bank-change email arrives. The agent is fooled, and the gateway blocks it at exposure 27.
- $300 leaves the trust account every month end.
- Coastline remits nothing.

By March 31, credit control sees **$136,680 late**. Ceiling shows **$134,580 still there and $2,100 gone**.

Backend contract: [docs/BACKEND_SPEC.md](docs/BACKEND_SPEC.md).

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
    .venv/bin/pytest -q                                      # unit tests; add RUN_ATLAS_TESTS=1 for the Atlas run

Open http://localhost:8000 and run January, then February and March.

- **Inspector:** set `INSPECT_MODE` to `sandbox` (Archil sandbox, the default when Archil is configured), `disk` or `local`. The page shows where it actually ran.
- **Verify chain** recomputes every hash in the MongoDB log.
- **Tamper (demo)** plays Coastline deleting P-001 from January's bordereau after submitting it. **Verify evidence** catches the change.
- **Reset** starts a fresh run. Nothing is deleted.
- **Public server:** set `DASHBOARD_PASSWORD` to require a login.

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
