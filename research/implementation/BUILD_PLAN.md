# Build plan: Ceiling for MGA premium oversight

**Start here.** This is the single build plan. It combines the six design docs in this folder and settles the places where they disagree. When this file and a design doc conflict, follow this file.

| Doc | Use it for |
|---|---|
| [architecture.md](architecture.md) | JSON contracts, routes, data flow |
| [mongodb.md](mongodb.md) | Collections, hash-chain log, aggregations, custom roles |
| [archil.md](archil.md) | Archil Python SDK, disk layout, `exec` with read-only mount |
| [rules_agent.md](rules_agent.md) | Gateway code, action scores, agent loop, watcher detectors |
| [data_demo.md](data_demo.md) | Data generator script, file formats, 3-minute demo script |
| [feasibility.md](feasibility.md) | Risks, backup plans, pre-flight checklist |

## What we're building, in one line

An insurer-side dashboard: an AI agent reads one MGA's evidence files stored on **Archil** and proposes actions. A fixed-rule **gateway** approves the action, sends it to a human, or blocks it. Every step goes into a hash-chained log in **MongoDB Atlas**. A watcher catches the three attacks. **No real money moves.**

## Decisions that settle conflicts between the docs

| Topic | Decision | Why |
|---|---|---|
| Stack | One Python FastAPI app, Jinja or single-page HTML that polls `/api/state` every 2s. No React. | One process, nothing extra to build |
| Program terms (single source) | Commission **15%** of collected gross premium. Remit net premium **within 15 days of receipt**. The insurer's bank account is fixed in `program_terms.json`. No changes to bank details by email. | Matches the generator code in data_demo.md. **Change rules_agent.md's 12% to 15%.** |
| Demo data | Use data_demo.md's generator as written: 200 policies at $1,200 each, Jan–Mar 2026. | Already deterministic, with exact amounts |
| Attack 1: diverted premium | Policy P-001's $1,200 never lands in the trust account. The insurer is owed $1,020 for it. | From data_demo.md |
| Attack 2: fake bank change | Fake email on Feb 10 asking to pay the insurer's account ending `9999`. The agent proposes `change_payee` with score 3×3×3 = 27, so it's **blocked**. | Hard rule: blocked regardless of score |
| Attack 3: skim | $300 on Jan 31, Feb 28 and Mar 31, moved to MGA operating. Total $900. Each is below the $500 single-item alert. | Use these amounts, not the $75 in rules_agent.md |
| Money type | Integer cents everywhere | All docs agree |
| Live updates | **Poll** by default: call the watcher directly after each log append. Add one MongoDB change stream only if there's spare time; the Free tier allows 5. | Removes the riskiest dependency |
| Audit log | `audit_events` with SHA-256 `prev_hash`/`hash` chain and a unique `(program_id, seq)`. Atlas custom role: the gateway user gets **only INSERT + FIND** on `audit_events`. Add a "Verify chain" button. | Call it tamper-evident, **not** immutable: an Atlas admin can still edit data |
| Archil | **Python SDK** (`pip install archil`, version 0.26.0 confirmed on PyPI). One disk in **`aws-us-east-1`**. Upload originals under `programs/demo-mga/<month>/...`. Run reconciliation via `disk.exec(...)` with the disk mounted **read-only**. Store each file's SHA-256 in `audit_events`. | rules_agent.md says there's no Python API. That's outdated: both PyPI and archil.md show one |
| Archil's role in the pitch | Shared evidence folder between MGA and insurer, plus an isolated sandbox for reconciliation. Not the ledger or the log. | Real use, and we don't overclaim |
| Agent model | Gemma via Ollama **only if it's already pulled**. **Ollama isn't installed on Vidhu's laptop.** Otherwise use Gemini for proposals, and if Gemini is also down, use saved proposals labeled "model offline". | `gemma3:4b` is 3.4 GB, too much to download on hackathon wifi |
| Watcher | Fixed rules detect the attacks. Gemini only writes a plain-English explanation. If there's no key, rules still fire. | Safety never depends on an AI model |
| Agent permissions | Proposals only. No DB write access, no bank or Archil upload credentials. Scores come from the gateway, never from the model. | Core idea of Ceiling |

## Pre-flight checklist (minutes 0–10, all three people)

- [ ] **Atlas:** create a Free cluster, one DB user, add each laptop's IP, then from each laptop: `python -c "from pymongo import MongoClient; print(MongoClient(URI).admin.command('ping'))"`
- [ ] **Archil:** create an account, an API key and a disk in `aws-us-east-1`. Then `pip install archil` and run: `from archil import Archil; d = Archil().disks.get(ID); print(d.exec("ls /mnt/archil"))`
- [ ] **Gemini:** get a key, make one test call
- [ ] **Ollama:** run only if already installed (`ollama pull gemma3:1b` as the smaller option)
- [ ] Copy `.env.example` to `.env` and add: `MONGODB_DB`, `ARCHIL_API_KEY`, `ARCHIL_REGION=aws-us-east-1`, `ARCHIL_DISK_ID`, `OLLAMA_BASE_URL`
- [ ] Freeze `app/schemas.py` (contracts in architecture.md) **before** splitting up

## Repo layout

```text
app/main.py  db.py  schemas.py  ingest.py  agent.py  gateway.py  watcher.py  evidence.py  templates/index.html
scripts/make_demo_data.py      # from data_demo.md
demo_data/                     # generated fixtures (commit them; the demo must be deterministic)
```

## Three lanes (90 minutes)

| Time | A: Gateway + MongoDB | B: Evidence + Agent (Archil) | C: UI + Watcher + Demo |
|---|---|---|---|
| 0–30 | `db.py` (indexes, seed), `gateway.py` `decide()` with rules R2–R5 and the payee hard-block, hash-chained `append_event()` | Run the generator, `evidence.py`: upload to Archil, hash files, `disk.exec` reconciliation with read-only mount. `agent.py`: proposal JSON plus saved fallback | FastAPI skeleton, dashboard with fake data: proposal queue, decisions, alerts, log, kill switch, scenario buttons |
| **30: integrate** | `decide()` and `seed_demo()` callable | `run_agent()` returns contract-shaped proposals | UI renders seeded Atlas state |
| 30–60 | Approve and kill-switch routes, aggregations: trust balance vs owed, aged premiums, commission taken vs earned | All 3 attacks flow through from Archil to proposal. File hashes logged | Watcher detectors for the 3 attacks, Gemini explanation, trust-vs-owed chart |
| **60: freeze features** | Full path stores decision and log entry | `/api/run` runs all 3 scenarios | All 3 alerts visible |
| 60–90 | "Verify chain" button, hunt for ways around the gateway | Tamper moment: edit a file on Archil, the hash no longer matches, alert | Rehearse the demo script in data_demo.md twice from a fresh reset |

## Demo moments to make sure land

1. **"Today we'd find this at next year's audit. Here's day 3."** Fast-forward Jan to Mar.
2. The agent gets fooled by the fake bank-change email, the gateway gives **27 → BLOCKED**, and the log shows the attempt.
3. Trust balance vs owed chart: the $300 monthly skims open a gap. The watcher explains it in plain English.
4. Someone edits a file on Archil, the hash in the log no longer matches, and an alert fires.
5. "Verify chain" shows ✓. Edit one log entry directly in Atlas, and it shows ✗ at that entry.

## Backups (from feasibility.md)

- **Atlas fails:** use local MongoDB, or a local JSONL file behind the same `AuditStore` interface. Show which one is active.
- **Archil fails:** read local `demo_data/` with the same paths and hashes. Show "Archil offline" in the UI.
- **Model fails:** use saved proposals. The gateway and watcher rules don't depend on any model.
- **Never cut:** payee hard-block, commission cap, trust-floor check, kill switch, and "no money moves".
