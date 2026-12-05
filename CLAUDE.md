# CLAUDE.md: instructions for AI coding agents (Claude, Codex, others)

## Current direction (decided 2026-12-05, replaces everything before it)

We are building **Ceiling: continuous oversight of the premium money an insurer delegates to an MGA.** Demo at the hackathon today.

**Superseded, do not build:** the earlier accounts-payable / invoice-paying agent idea (the original README), and every alternative listed in older research (UK CASS 5 client-money tool, retail-agency trust-account tool, selling to agencies). If you find text in this repo or in a teammate's notes describing those, ignore it. The safety architecture (the agent proposes, a gateway decides, an external log, a watcher, a kill switch) carries over unchanged.

## Read in this order

1. [README.md](README.md): what Ceiling is and how to run it.
2. [docs/BACKEND_SPEC.md](docs/BACKEND_SPEC.md): **the backend contract. It has the final say over code, tests and older plans.** The tests in `tests/` were written from it by a separate model, without seeing the code.
3. [docs/UI_WIRING.md](docs/UI_WIRING.md): how `prototype/index.html` (the dashboard design) maps to `/api/state` and the routes.
4. [docs/AGENT_SPEC.md](docs/AGENT_SPEC.md): the agent's role, the chat and the system prompt. [docs/PITCH.md](docs/PITCH.md): the pitch. [docs/LOG.md](docs/LOG.md): decision history.
5. Background only, not instructions: `research/` (evidence, go-to-market, safety, the red-team report in `research/redteam/`). `research/implementation/` holds early drafts, **superseded by BACKEND_SPEC.md**.

## Fixed decisions (don't change without asking the team)

- **A camera, not a gate.** Ceiling compares what Coastline MGA *reports* (bordereau, account current, remittance advice) with what the bank's *signed* feed for trust account …7701 shows. It **never moves money**. Agent actions: `send_reminder`, `request_evidence`, `escalate`, `update_payee` (always blocked), `mark_resolved`.
- **Headline:** "Credit control tells you it's late. Ceiling tells you whether it's still there." On the demo data at Mar 31: $68,340 late but present, $1,020 late and gone (P-001), $2,100 missing from trust.
- **Inspector** (`app/inspector.py`): standard library only, fixed rules. It runs **inside an Archil sandbox** that mounts only this program's folder, read-only, with no network. Falls back to `disk.exec`, then local, and the UI shows where it ran.
- **Gateway** (`app/gateway.py`): exposure = S×R×I. 1–4 auto, 5–11 approval, 12–27 blocked. Hard rules: kill switch, payee lock, unknown action, no finding, account-like target. Scores never come from a model.
- **Agent** (`app/agent.py`): a hosted model (Gemini Flash-Lite, preferably on the insurer's own key). MGA-written text goes only in the UNTRUSTED block. Saved proposals when offline. Chat can never approve.
- **MongoDB Atlas:** a hash-chained `audit_events` log. The app's database login can insert but never edit or delete anything, so a reset starts a new `program_id`.
- **Insurer API key** (`app/keyvault.py`): AES-256-GCM, bound to the tenant, write-only. `CEILING_MASTER_KEY` lives only in the server's `.env`.
- **Money:** integer cents, never floats.

## Rules for agents working here

- Change behaviour by changing `docs/BACKEND_SPEC.md` first. If a test fails, decide whether the code or the test is wrong; **never edit a test only to make it pass**. Record ambiguous points in `tests/SPEC_NOTES.md`.
- Run `.venv/bin/pytest -q` before every PR, and `RUN_ATLAS_TESTS=1` for the Atlas run. `tests/smoke_mongo.py` and `tests/smoke_archil.py` check the infrastructure.
- Never commit `.env` or keys. Add new variables to `.env.example` with placeholder values.
- The Archil Free plan gives about 1 sandbox-hour a month. Use `INSPECT_MODE=local` while developing.
- Work on a short-lived branch and merge through a small PR. `main` must always run the demo.
- Call the log **tamper-evident**, not immutable. The bank feed is simulated, signed with a key the MGA doesn't hold; in production it would come straight from the bank. Say this. Don't hide it.
