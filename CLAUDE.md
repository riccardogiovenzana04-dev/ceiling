# CLAUDE.md: instructions for AI coding agents (Claude, Codex, others)

## Current direction (decided 2026-12-05, replaces everything before it)

We are building **Ceiling: continuous oversight of the premium money an insurer delegates to an MGA.** Demo at the hackathon today.

**Superseded, do not build:** the earlier accounts-payable / invoice-paying agent idea (the original README), and every alternative listed in older research (UK CASS 5 client-money tool, retail-agency trust-account tool, selling to agencies). If you find text in this repo or in a teammate's notes describing those, ignore it. The safety architecture (the agent proposes, a gateway decides, an external log, a watcher, a kill switch) carries over unchanged.

## Read in this order

1. [README.md](README.md): what Ceiling is.
2. [research/implementation/BUILD_PLAN.md](research/implementation/BUILD_PLAN.md): **the build plan (v2, after the red team). It has the final say on every implementation decision.** Older drafts in that folder are background only.
3. [app/contracts.py](app/contracts.py): **the shared JSON shapes. Don't change them without the team.**
4. Your task file: [docs/lanes/A.md](docs/lanes/A.md) (MongoDB, gateway, log), [B.md](docs/lanes/B.md) (data, Archil, inspector) or [C.md](docs/lanes/C.md) (app, dashboard, agent, demo).
5. [docs/PITCH.md](docs/PITCH.md) and [docs/LOG.md](docs/LOG.md): pitch and decision log.
6. Background, not instructions: [research/redteam/REDTEAM_REPORT.md](research/redteam/REDTEAM_REPORT.md), `research/README.md`, `research/safety/`, `research/go-to-market/`.

## Fixed decisions (don't change without asking the team)

- **Product:** a camera, not a gate. Ceiling compares what the MGA *reports* with what the trust bank account *shows*, every day. It **never moves money**.
  - **Headline:** "Credit control tells you it's late. Ceiling tells you whether it's still there." The key detection is late-but-present (amber) vs late-and-gone (red).
- **Demo cast:**
  - Harbor Insurance: the insurer and our customer (the tenant).
  - Maya: dashboard user.
  - Coastline MGA: being watched.
  - The bank: a signed, read-only feed of trust account …7701.
- **Program terms:**
  - commission 15% of gross written premium
  - net due 30 days after month end
  - verified dedicated collection account …7701
  - Harbor's account …4521
  - bank details never change by email
- **Inputs:**
  - Documents the MGA already sends: bordereau (written premium), account current, remittance advice.
  - Plus the **new** daily bank feed, signed by the bank.
- **Sponsors, used for real and tested:**
  - **Archil:** one disk and one sandbox per insurer. Evidence is mounted read-only. Egress is denied except to Gemini. The `/app/state` notebook persists between runs.
  - **MongoDB Atlas:** program data, findings (`alerts`), decisions, and a hash-chained `audit_events` log that the gateway user can only find and insert into.
  - Month roots are anchored on Archil as well.
- **Models:**
  - **Agent:** Gemma 3 4B via Ollama, approved by fingerprint (`scripts/setup_model.sh`). It proposes only.
  - **Explanations:** Gemini. Show its text as untrusted.
  - **Fallback:** saved proposals labeled "model offline".
- **Gateway:**
  - Fixed rules. Rules can only make the band stricter.
  - Bands by exposure: 1–4 auto, 6–9 approval, 12–27 blocked. Scores 5, 10 and 11 go to approval.
  - `update_payee` is always blocked.
  - The model never supplies scores or bank details.
- **Money:** integer cents, never floats.

## Rules for agents working here

- Keep the JSON contracts in `app/schemas.py` (from `research/implementation/architecture.md`) in step with the rest of the team. Don't change a shared contract without telling the team.
- Never commit `.env` or keys. Add new variables to `.env.example` with placeholder values.
- Work on a short-lived branch, commit often, and merge to `main` through a small PR. `main` must always run the demo.
- Call the log **tamper-evident**, not immutable. An Atlas admin can still edit data, which is why month roots are also anchored on Archil. Don't overclaim in the UI or the pitch.
- The bank feed is simulated in the demo, signed with a "bank" key the MGA doesn't hold. In production it's a bank file feed (BAI2) or Open Banking, and onboarding requires a verified dedicated account. Say this. Don't hide it.
- The `ceiling_gateway` DB role has **no delete anywhere**. Make writes idempotent, and reset the demo with a new `run_id`.
- Run `tests/smoke_mongo.py` and `tests/smoke_archil.py` before building. Both must pass.
