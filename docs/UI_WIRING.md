# Wiring the dashboard prototype to the backend

> **Update 5 Dec (evening):** the demo dashboard at `/` is now `app/static/demo.html` + `demo.js`: three screens (Premium review, Follow-ups, Verification) that show only live API values. It replaced the prototype after the purple-team review found invented content in it (see `research/redteam/PURPLE_TEAM_2026-12-05.md` and `docs/DEMO_SCRIPT.md`). The prototype with `live.js` is still served at `/prototype`. The route table below applies to both.

`prototype/index.html` runs on scripted data. The backend (`app/`, contract in [BACKEND_SPEC.md](BACKEND_SPEC.md)) now produces the same story from real files, with a real Archil sandbox, MongoDB log and gateway. To go live, swap the prototype's constants for `GET /api/state` (poll every 2 seconds) and point its buttons at the routes below. **The layout and copy can stay.**

## Buttons → routes

| Prototype | Route | Notes |
|---|---|---|
| Next month | `POST /api/run`, then poll until `busy` is false | `stage` gives the live step text, as `STAGES` did |
| Approve / Reject | `POST /api/proposals/{id}/approve` or `/reject` | Refused if the kill switch is on. The gateway re-checks before approving |
| Kill switch | `POST /api/kill/on` or `/off` | |
| Verify chain | `POST /api/verify-chain` → `{ok, checked, broken_seq?}` | Real SHA-256 chain in Atlas, not computed in the page |
| Tamper (edit January bordereau) | `POST /api/tamper`, then `POST /api/verify-evidence` | Adds an `EVIDENCE_TAMPERED:reported/2026-01/bordereau.csv` finding |
| Chat | `POST /api/chat {message}` → `{message, proposals, decisions}` | The chat can never approve anything |
| Reset | `POST /api/reset` | |
| Connections → model key | `PUT /api/settings/llm-key {api_key}`, `GET /api/settings/llm-key` | Returns `{set, last4, fingerprint}` only |
| Policies search | `GET /api/policies?q=P-001` | |
| Security (sidebar item after Connections) | Opens `/security`, which renders `GET /api/security` | Each control: `status` (`ok`/`warn`/`fail`), `control`, `detail`, `proves`, `law`. See BACKEND_SPEC §9 |

## Prototype constants → `/api/state` fields

| Prototype | API |
|---|---|
| `S.step` | `month_index` (0–3). `next_month` (`2026-01`) and `next_month_label` (`January`) |
| `F` (findings) | `findings[]`: `finding_id`, `code`, `severity` (`red`/`amber`), `title`, `detail` (rule text, canonical), `ai_summary` (Gemini; show as "AI summary (unverified)", may be null), `amount_cents`, `days_open`, `evidence[] {path, row, source}`, `status` |
| `P_DEF` and `S.proposals` | `proposals[]`: `id`, `action`, `finding_id`, `target_id`, `amount_cents`, `reason`, `model`, `source` (`monthly run` or `chat`), `status` (`done`/`pending`/`approved`/`rejected`/`blocked`), `decision {outcome: auto/approval/blocked, score {sensitivity, reach, irreversibility, exposure}, hard_rules[], reason, what}` |
| `series` (chart) | `series[]` per day: `trust_cents`, `required_cents` (net owed + commission not yet taken), `shortfall_cents`. Plot `trust` vs `required` |
| KPIs | `headline`: `gone_cents` (total missing from trust), `late_but_present_cents`, `late_and_gone_cents`, `overdue_cents`, `trust_cents`, `held_cents`, each with a formatted string |
| Coverage | `coverage {account_last4, first_day, last_day, missing_days[], unverified_files[]}`, plus `inspector` (`archil-sandbox`, `archil-disk` or `local`): show where it really ran |
| `MFLOW` (premium flow) | `flow[]`: `month`, `policies`, `gross_cents`, `commission_cents`, `net_cents`, `due_date`, `deposited_count`, `deposited_cents`, `paid_cents`, `outstanding_cents`, `traced_gone_cents` |
| `S.log` | `log[]` (newest first, 120 events): `seq`, `type`, `actor`, `payload`, `prev_hash`, `hash`, `at` |
| Evidence list | `evidence[]`: `path`, `source`, `sha256`, `bank_signature_ok`, `archil`, `month` |
| Model chip | `model` (such as `gemini:gemini-3.5-flash-lite`, or `model offline (...)`), `agent_message` |
| `OTHERS` (Bayline, Ridgeway) | Not in the backend. Keep them as static rows labelled "illustrative" |

## Where the prototype and the backend differ (backend wins unless the team decides otherwise)

| Thing | Prototype | Backend | Why |
|---|---|---|---|
| P-001 collected | Jan 12 | Jan 5 | Generator rule (day 5 + j % 20). Cosmetic |
| As-of date | The next day at 06:00 (Apr 1) | Month end (Mar 31), so January is 29 days late and February 1 day late (prototype: 30 and 2) | One run per month end |
| Finding IDs | `F-101`… | `REPORTED_NOT_DEPOSITED:P-001`… | Deterministic, so a re-run updates findings instead of duplicating them |
| `outcome` | `needs_approval` | `approval` | |
| `mark_resolved` score | (2,1,2) = 4, auto | (2,1,3) = 6, **needs approval** | An agent must not close a red finding on its own |
| Skim memo and account | "adj", …3310 | "Transfer to operating", …3300 | Cosmetic |
| Bank feed files | One file per day | One signed file per month, with a closing balance for every day | Fewer Archil uploads. Coverage still checks every day |
| Month root anchoring | Shown | Not built yet: the log has the chain, but no `month.sealed` event or Archil anchor | Next on the list if time allows |
| Totals | $2,100 at risk, $1,020 late and gone, $68,340 late but present | **Same** | Story reconciled on 5 Dec |
