> **AI agent draft (Codex GPT-6-Luna, 2026-12-05).** Where this disagrees with [BUILD_PLAN.md](BUILD_PLAN.md), follow BUILD_PLAN.md.

# Ceiling implementation plan: MGA premium oversight

**Demo target:** a local, read-only oversight app for one synthetic MGA program. Agent drafts remittance/chase/freeze actions; deterministic Python code classifies each proposal. Nothing actually moves money. MongoDB Atlas holds canonical records and the append-only-by-application audit trail. Archil holds source evidence files and provides a durable workspace the agent can inspect.

## Recommendation

Build one Python FastAPI process with a small server-rendered HTML/HTMX UI. Run an agent loop as an in-process background task on startup and once on demand via `/api/run`; run a watcher after each newly appended event. Use Ollama Gemma for proposal drafting, Gemini for a separate alert review, and deterministic local rules for the actual gateway. Model calls may be unavailable: seeded proposals and deterministic watcher rules preserve the demo.

Use MongoDB Atlas through official `pymongo` and a `MongoClient(MONGODB_URI)` connection. Keep collections `programs`, `bordereau`, `bank_transactions`, `proposals`, `decisions`, `audit_events`, `alerts`, `control`. Add unique indexes on IDs and on `audit_events.event_id`. Only the gateway module gets the DB handle used to insert `audit_events`; no update/delete endpoint exists. MongoDB documents are **not inherently immutable**: describe this accurately as append-only in the app, with restricted Atlas DB credentials. Do not use preview Agent Engine or triggers in a 90-minute demo.

Use Archil meaningfully as a separate evidence workspace: stage the three synthetic source files (bordereau CSV, bank CSV, remittance advice text) on a disk, have the agent's document-reading step use Archil's disk execution to inspect/parse them, and preserve its evidence note/artifact there. The deterministic reconciler consumes normalized records in MongoDB; the agent never gets database write credentials or a bank/payment credential. Archil is evidence/workspace and isolated execution, not the ledger, policy gateway, or tamper-proof log. For quickest local hookup, use the official Python SDK's `Archil`, `client.disks.get(id)`, and `disk.exec(command)` against a pre-created disk; seed the disk via Archil console/UI or mount. Exact Python upload/object-write API is **(unverified)** and intentionally not required.

### Data flow

```mermaid
flowchart LR
  F[Demo CSV / advice files] -->|stage source evidence| A[Archil disk]
  A -->|disk.exec: inspect + parse; evidence note| L[Local agent loop: Gemma / Ollama]
  F -->|seed normalized fixture records| M[(MongoDB Atlas)]
  M -->|read-only policy + records| G[Deterministic gateway]
  L -->|Proposal JSON only| G
  G -->|allow / approval / block| M
  G -->|append decision event| M
  M -->|new event + current state| W[Watcher: Gemini + deterministic checks]
  W -->|alert| M
  M --> U[FastAPI UI: queue, approvals, alerts, log]
  U -->|human approval / kill switch| G
```

## Process and implementation layout

```text
app/
  main.py                 FastAPI startup, routes, lifespan, loop trigger
  db.py                   MongoClient, indexes, collection access
  schemas.py              Pydantic contracts below
  ingest.py               fixture loading + CSV normalization
  agent.py                Ollama proposal draft; Archil evidence context
  gateway.py              pure scoring/policy decision + audit append
  watcher.py              deterministic checks, Gemini alert enrichment
  templates/index.html    one-page queue, event list, alerts, kill switch
data/demo/                bordereau.csv, bank.csv, advice.txt
.env.example
requirements.txt
```

One local process: `uvicorn app.main:app --reload`. Startup creates indexes and idempotently seeds a named `demo_program`. `POST /api/run` reconciles fixtures, requests proposals, gates them, then runs watcher. `POST /api/decisions/{id}/approve` records the human decision; it does **not** execute a bank transfer. `POST /api/control/kill` persists `enabled:false`, which causes every later proposal to block. UI polls `GET /api/state` every 2 seconds. Keep a button to load/reset demo scenarios (diverted premium, fake bank-change request, monthly skim).

## Contracts (JSON)

Amounts are integer minor units (USD cents); times are UTC ISO-8601. Use `Decimal` internally for arithmetic and serialize cents as integers. All records carry `program_id`.

**Bordereau row** — one premium obligation:

```json
{"row_id":"br-1001","program_id":"demo","policy_id":"pol-1001","insured":"Acme Roofing","currency":"USD","gross_cents":125000,"commission_rate_bps":1200,"premium_due_at":"2026-12-01T00:00:00Z","remit_due_at":"2026-12-15T00:00:00Z","insurer_payee_id":"carrier-main","insurer_account_fingerprint":"acct_carrier_01","source_file":"bordereau.csv"}
```

**Bank transaction** — observed movement, not trusted instruction:

```json
{"txn_id":"txn-2001","program_id":"demo","posted_at":"2026-12-02T14:00:00Z","currency":"USD","amount_cents":125000,"direction":"credit","counterparty":"Acme Roofing","payee_id":null,"account":"premium-trust","reference":"pol-1001","source_file":"bank.csv"}
```

**Proposal** — model output. `action` enum: `remit`, `chase`, `escalate`, `freeze`, `change_payee`; `change_payee` is always blocked pending verified out-of-band evidence. Sensitivity, reach, irreversibility are gateway-assigned, never accepted from model.

```json
{"proposal_id":"prop-3001","program_id":"demo","action":"remit","policy_ids":["pol-1001"],"amount_cents":110000,"currency":"USD","payee_id":"carrier-main","payee_account_fingerprint":"acct_carrier_01","reason":"Premium matched; commission excluded","evidence_ids":["br-1001","txn-2001"],"created_at":"2026-12-05T15:00:00Z"}
```

**Gateway decision** — deterministic result:

```json
{"decision_id":"dec-4001","proposal_id":"prop-3001","outcome":"human_approval","score":{"sensitivity":2,"reach":2,"irreversibility":2,"exposure":8},"rule_ids":["PAYEE_MATCH","TRUST_FLOOR","COMMISSION_CAP"],"reason":"Exposure 8 requires approval","policy_version":"demo-v1","created_at":"2026-12-05T15:00:01Z"}
```

`outcome` is `auto_log`, `human_approval`, `blocked`. Score product follows README tiers: 1–4 auto, 6–9 approval, 12–27 block. Products 5, 10, 11 are unspecified in README; classify them as human approval (conservative). Also block on invalid data, duplicate proposal, kill switch, unverified bank-detail change, unknown payee, over-commission amount, or projected trust balance below unpaid premium obligations. Reject policy ambiguity; never let an LLM assign exposure or override a rule.

**Audit event** — insert-only application record:

```json
{"event_id":"evt-5001","program_id":"demo","seq":12,"type":"gateway.decision","occurred_at":"2026-12-05T15:00:01Z","actor":"gateway","entity_id":"dec-4001","payload":{"proposal_id":"prop-3001","outcome":"human_approval","exposure":8,"policy_version":"demo-v1"},"prev_hash":"sha256:...","hash":"sha256:..."}
```

Create `hash = sha256(canonical_json(event_without_hash))`; chain to previous event hash for the program. In the single-process demo, fetch latest event then insert; unique `(program_id,seq)` prevents accidental duplicate sequence. This is tamper-evident, not tamper-proof against a DB administrator. Never update/delete events in app code. Record inputs, decision, human approval, kill switch, watcher alert.

**Alert**:

```json
{"alert_id":"al-6001","program_id":"demo","severity":"critical","kind":"trust_shortfall","title":"Trust balance below unpaid premium","evidence_ids":["txn-2099","br-1001"],"summary":"Observed balance is $100 below obligations.","watcher":"rules+gemini","status":"open","created_at":"2026-12-05T15:00:02Z"}
```

## Gateway checks to implement

Pure function `decide(proposal, state, control) -> GatewayDecision`; persist decision/event only after computation. Compute owed as gross less earned commission; map credits/debits from bank CSV; detect due date aging; compare remittance recipient against configured carrier fingerprint, never against a proposed change alone. `remit` amount may not exceed matched premium less earned commission; projected trust must remain >= total outstanding carrier obligation. Exposure defaults by action: chase `(1,1,1)`, escalate `(1,1,2)`, remit `(2,2,2)`, freeze `(3,2,3)`, change_payee `(3,3,3)`. Regardless of score, explicit hard rules block dangerous actions. “Approve” only changes decision status and appends human event; no real external action occurs.

Watcher runs deterministic conditions first: overdue unmatched premium, trust shortfall, cumulative commission overage, repeated small debits, changed payee request, and recipient mismatch. Then Gemini can classify/rank the evidence and explain an alert; it cannot suppress deterministic alerts or write decisions. Include local fallback if no Gemini key.

## Environment and commands

```dotenv
MONGODB_URI=mongodb+srv://...             # Atlas connection string
MONGODB_DB=ceiling_demo
OLLAMA_MODEL=gemma3:4b
OLLAMA_BASE_URL=http://localhost:11434
GEMINI_API_KEY=                            # optional watcher enrichment
ARCHIL_API_KEY=                            # Archil SDK authentication
ARCHIL_REGION=aws-us-east-1
ARCHIL_DISK_ID=                            # pre-created evidence disk
DEMO_MODE=true
```

Add `MONGODB_DB`, Ollama URL, and Archil vars to local `.env` (do not overwrite the repo's existing `.env.example`; this document is the only requested file change). Install with `pip install fastapi uvicorn pymongo python-dotenv pydantic httpx ollama google-genai archil` (**Archil Python package name `archil` is documented in official examples; verify package install/version against its current Python SDK docs before pinning**).

MongoDB API verification: official PyMongo docs specify `from pymongo import MongoClient`, passing Atlas connection URI to `MongoClient(uri)`, and installation via `pip install pymongo` ([connect](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/connect/mongoclient/), [Atlas quickstart](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/get-started/)). Archil official docs show `from archil import Archil`, `Archil(timeout=300)`, `client.disks.get("dsk-...")`, and `disk.exec(command)` ([Python example](https://archil.com/article/how-to-run-agent-tool-calls-without-keeping-a-vm-open)); `ARCHIL_API_KEY` and `ARCHIL_REGION` are also in the official quickstart ([Archil home](https://archil.com/)). Exact SDK distribution/package version and evidence upload method remain **(unverified)**.

Run: `ollama pull gemma3:4b`; start `ollama serve`; put source fixture files onto Archil disk (console upload/mount); `cp .env.example .env` then fill credentials; `uvicorn app.main:app --reload`. Atlas needs a DB user and network access for the dev machine. If Archil setup lags, use the Archil console to upload three files, then show the evidence directory and have Python call `disk.exec("ls -R")`; keep normalized records seeded locally.

## 90-minute parallel build (3 people)

| Time | Person A — state/gateway | Person B — data/agent/Archil | Person C — UI/watcher |
|---|---|---|---|
| 0–30 | Create schemas, Mongo connection/indexes/seed, pure gateway rules and hash-chain event insert. | Create three attack fixtures; normalize CSV; wire Archil disk read/`exec` and Ollama proposal adapter with deterministic fallback. | FastAPI skeleton, one-page dashboard, mock state view and scenario selector; watcher deterministic checks. |
| **30 checkpoint** | Commit callable `decide()` and `seed_demo(db)`. | Return contract-shaped normalized rows and proposal from `run_agent()`. | UI renders seeded state; routes match contract. Integrate immediately. |
| 30–60 | Add approval and kill-switch routes/events; test with seeded state. | Add scenario generation: diverted payment, fake bank change, monthly skim; attach evidence IDs. | Connect UI to Atlas-backed state, approval/kill actions, alert panel; Gemini enrichment optional. |
| **60 checkpoint** | Full gateway path stores decision + event. | One `/api/run` result exercises all three fixture cases. | UI shows decision, audit trail and alert for each. Stop feature work; fix contract mismatches. |
| 60–90 | Review bypass paths; ensure no payment side effect; polish event chain display. | Verify Archil evidence is visibly read and artifact retained; Ollama fallback works. | Run demo script, seed/reset button, readable timeline and clear statuses. |
| **90 checkpoint** | Freeze rules and policy version. | Freeze fixture and model behavior. | Demo end-to-end locally from fresh start; rehearse three attacks. |

Integration rule: agree on the JSON contracts above before coding; each lane writes against them. Use the first 30 minutes to get a single seeded flow rendered, not to perfect model prompts. No actual bank API, file upload pipeline, authentication, multi-tenant onboarding, background queue, or production immutability in demo scope.

## Cut list if time runs short

1. Cut live Ollama/Gemini calls; use deterministic proposal + alert fixtures, but still show Gemini watcher interface/status.
2. Cut automated Archil upload; pre-stage files from console and execute `ls`/CSV parsing against the disk. If credentials fail, retain Archil as manually staged evidence and show the persisted artifacts.
3. Cut full reconciliation UI; show one program, three scenarios, approval queue, alerts, and event chain.
4. Cut full hash-chain verification route; keep event hash creation and display.
5. Never cut deterministic payee, commission, trust-floor, kill-switch checks or the rule that no money transfer executes.

## Rejected options

- MongoDB Atlas Agent Engine/Triggers: preview/setup overhead; plain PyMongo is enough and keeps policy code inspectable.
- Archil as system of record or “immutable audit log”: it is file storage/execution, not authoritative ledger or immutability control.
- Real payment rail or agent-directed bank API: unnecessary and unsafe for this demo; approval records intent only.
