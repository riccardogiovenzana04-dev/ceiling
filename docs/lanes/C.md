# Lane C: App, Maya's dashboard, agent, demo

**Give this file to your coding agent.** Read [CLAUDE.md](../../CLAUDE.md), [BUILD_PLAN.md](../../research/implementation/BUILD_PLAN.md) and [app/contracts.py](../../app/contracts.py) first. **You own `main`:** you merge at 30, 60 and 90 minutes and keep the demo running.

## You own
`app/main.py`, `app/agent.py`, `app/smoke.py`, `templates/`, `docs/DEMO_SCRIPT.md`

## Build
1. **FastAPI and one page** (Jinja or plain HTML). The page polls `/api/state` every 2 seconds. Screens:
   - **Overview:** "Premium at risk $X · late but present $Y · late and gone $Z," plus coverage: "Verified account …7701 · last bank statement 06:00 · 0 gaps."
   - **Coastline page:** chart of trust balance vs owed to Harbor, and finding cards (amber or red).
   - **Finding detail:** what happened, money, days open, proof rows with "source: bank ✓ / MGA" and "fingerprint ✓," the Gemini explanation **as plain text** labeled "AI summary (unverified)," and the gateway decision.
   - **Approvals queue:** Approve / Reject buttons.
   - **Audit log:** "Verify" button, which checks the MongoDB chain against the month roots on Archil.
   - **Settings → Connections:** Gemini key shown as `•••• last4` (lane A builds the encryption last; see BUILD_PLAN §6).
   - **Controls:** "Next month" button (runs lane B's upload and inspect), kill switch, reset (new `run_id`).
2. **`agent.py`:** Gemma 3 4B via Ollama (`scripts/setup_model.sh` checks the fingerprint) reads findings and proposes `Proposal`s as JSON, constrained by the schema in `contracts.py`. Gemini writes the explanations. If a model is unavailable, use saved proposals labeled "model offline." The agent outputs IDs and amounts only.
3. **`app/smoke.py`:** `python -m app.smoke` runs upload → inspect → agent → gateway → log → verify for January, and prints PASS or FAIL.
4. **`docs/DEMO_SCRIPT.md`:** 3 minutes, following the story in BUILD_PLAN §2–4. Opening line: *"Credit control tells you it's late. Ceiling tells you whether it's still there."*

## Done when
A fresh laptop runs `python -m app.smoke`, and the dashboard shows all 4 attacks across Jan–Mar.
