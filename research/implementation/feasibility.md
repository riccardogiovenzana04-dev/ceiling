> **AI agent draft (Codex GPT-6-Luna, 2026-12-05).** Where this disagrees with [BUILD_PLAN.md](BUILD_PLAN.md), follow BUILD_PLAN.md.

# Build red team: 90-minute feasibility plan

**Recommendation:** one local Python app (FastAPI + server-rendered HTML/Jinja or a single static page), one Atlas database, one Archil evidence disk, no hosted compute, no change-stream dependency. Load three small CSV/JSON fixtures into Archil and seed normalized records into Atlas. The browser posts a selected scenario to the app; deterministic code scores it; the gateway appends a decision record in Atlas; the watcher reads that record and flags known patterns. Nothing sends a bank transfer. `APPROVE` means approval of a simulated remittance instruction, with an explicit “simulated — no money moved” badge.

Use Archil meaningfully as the durable evidence workspace: keep the three source files and generated per-action evidence bundles there; link their paths/digests from Atlas audit records. Do not claim Archil itself enforces immutability. Atlas is the demo’s audit record store, with app-level insert-only behavior and a hash chain; an Atlas database administrator could still alter data. A local `fixtures/` copy is the pre-tested fallback if Archil auth/network fails.

## Likely breakpoints

Time estimates are wall-clock minutes from the 90-minute build window. Probabilities are judgment calls for a hackathon team with fresh accounts.

| Risk | Probability / cost | Mitigation | Pre-tested fallback |
|---|---:|---|---|
| Atlas signup, cluster provisioning, DB user, URI and IP allowlist take too long | **High / 10–30m** | Create cluster before coding; pick the free shared tier, one region, one DB user; add each laptop’s current public IP (`/32`) under Network Access. Atlas accepts only listed client IPs; do not open `0.0.0.0/0` except as a temporary, consciously accepted demo emergency. Confirm DNS/TLS and `ping` with PyMongo from the actual app laptop. Source: [Atlas IP access list](https://www.mongodb.com/docs/atlas/security/ip-access-list/), [connection troubleshooting](https://www.mongodb.com/docs/atlas/troubleshoot-connection/). | Commit no secrets; `.env` may select `MONGODB_URI` or `MONGODB_URI=mongodb://localhost:27017/ceiling_demo` with local MongoDB already installed. If local MongoDB is unavailable too, use a JSONL append-only local adapter behind the same `AuditStore` interface. Show Atlas connection status explicitly when this fallback is active. |
| Free-tier change-stream limit / change-stream setup becomes a rabbit hole | **Medium / 10–20m** | Do not use change streams in the demo. Poll the latest audit rows when the watcher runs, or invoke watcher directly after each append. MongoDB docs list five open streams for Free clusters and ten for Flex; drivers need replica-set/sharded deployment. Atlas Triggers consume stream capacity too. Source: [Atlas Trigger limits](https://www.mongodb.com/docs/atlas/atlas-ui/triggers/limitations/), [Change Streams availability](https://www.mongodb.com/docs/manual/changestreams/). | Keep watcher a normal Python function `inspect_recent_events(store)` called after logging; UI refresh polls `/api/events` every 2–3 seconds. |
| Archil account, disk creation, key/region, first write, SDK install, or Python SDK behavior burns time | **Medium / 10–25m** | Use Archil’s console to create one Archil-managed disk in AWS `us-east-1`; don’t start with customer S3/BYOB, mounts, sandboxes, or `@archildata/ai-sdk`. Python SDK is documented by Archil: install `archil`, set `ARCHIL_API_KEY`, then `from archil import Archil`; `client = Archil(timeout=300)`, `disk = client.disks.get("...")`, `disk.exec(...)`. Validate this exact connectivity with a tiny read/write immediately. SDK versions and returned object shapes are not pinned in the docs, so test install/API in minute 0. Source: [Archil Python tool-call example](https://archil.com/article/how-to-run-agent-tool-calls-without-keeping-a-vm-open), [Archil tool calling](https://archil.com/product/tool-calling). | Use Archil web console/S3-compatible view to confirm uploaded files and run locally against `fixtures/`; all the same paths and SHA-256 digests are recorded. UI says “Archil live” only after verified read-back. If the Python SDK is troublesome, do not build an HTTP client: put the evidence files on the disk through the console and use a local fixture reader. |
| Archil sandbox/exec unavailable on chosen region, quota, or plan | **Medium / 10–30m** | Do not make app correctness depend on serverless `disk.exec`; keep PDF/CSV parsing and model calls local. If using `exec` only to demonstrate durable file access, test `disk.exec("ls")` once. Archil says serverless tool calls run up to five minutes and are available in public AWS regions; Developer plan has limited sandbox minutes per its pricing page (verify account terms). Source: [Archil serverless tool calls](https://archil.com/guides/building-agents/serverless-tool-calls), [pricing](https://archil.com/pricing). | Archil’s storage UI plus locally executed parser. Demo value is durable evidence stored on Archil, not a remote VM. |
| Gemini key/project not enabled, rate quota 429, or watcher latency | **Medium / 5–15m** | Do not invoke Gemini continuously. Run one bounded call only after the deterministic rule engine detects an exception; send at most the last 10 event summaries, no full statements or secrets. Set a 10-second timeout and catch errors. Gemini quotas vary by project/model/tier and are visible in AI Studio; there is no stable universal RPM number to rely on. Source: [Gemini rate limits](https://ai.google.dev/gemini-api/docs/rate-limits), [API usage](https://ai.google.dev/gemini-api/docs/usage). | Deterministic watcher rules return the three demo flags (“payee mismatch,” “monthly repeated shortfall,” “overdue remittance”); fixture contains expected flags. Clearly mark Gemini unavailable / watcher rules fallback. Never make the safe/unsafe gateway decision depend on Gemini. |
| Ollama/Gemma pull or inference too slow; output is malformed or invents fields | **High / 5–20m** | Pull `gemma3:4b` before the clock starts if possible: official Ollama catalog lists it at 3.4 GB, so download can exceed the demo window on flaky Wi-Fi. Keep prompt and input tiny; use model only to map evidence into a proposal draft. Validate against Pydantic; reject unknown payee/policy IDs and never accept model-supplied scores. Do not parse free prose as authority. Source: [Ollama Gemma 3 library](https://ollama.com/library/gemma3). | Seed a reviewed proposal JSON for each scenario and make the “AI proposal” panel label show “saved proposal (model offline).” For quick local availability, try `gemma3:1b` (catalog: 806 MB), but still use the same strict validation. Deterministic gateway handles all scores and outcomes. |
| Python package installs / framework startup conflict | **Medium / 5–15m** | Keep dependencies to `fastapi`, `uvicorn[standard]`, `pymongo`, `python-dotenv`, `pydantic`, `httpx`; avoid React build tooling and Archil SDK dependency in the critical path. Pin after the first successful install. Use FastAPI + Jinja2 or a single HTML string and fetch API; no separate frontend server. | `python -m http.server` serves a static page while a plain script/CLI produces seeded outcomes; demonstrate the complete deterministic sequence in the CLI if UI fails. |
| Three parallel parts disagree on event shape, policy data, or routes | **High / 10–25m** | One person owns integration and publishes `schemas.py` first. All submit `dict` matching this contract; API is the sole writer. Freeze IDs/fixture names in the first 10 minutes. One canonical command starts app and seeds data. | One `demo.py` owns the three scenario functions and runs sequentially; UI simply displays its persisted events. Drop upload/parser/model integration if it delays the end-to-end path. |
| “Immutable log” claim overstates what Atlas or Archil guarantees | **Medium / 5–10m** | Build append-only application API: no update/delete routes; database credential is write-only in the sense that code only exposes `insert_one`; hash chain `prev_hash` + canonical JSON SHA-256. Explain tamper-evident, not cryptographically immutable against DB admins. Archil disk alone is not append-only. | Show each event’s hash and previous hash in an audit drawer; pre-seed chain and verify hashes on page load. |
| CSV/bank formats, dates, decimal amounts, or duplicated rows derail reconciliation | **High / 15–30m** | Use fixed synthetic CSV schema; parse monetary amounts with `Decimal`, dates ISO-8601, stable `transaction_id`; deduplicate by ID. Pre-load fixtures, and demo known exceptions rather than arbitrary uploads. | Three hard-coded scenario payloads, while still persisting source-file names and hashes. No PDF/OCR parsing. |

## Shared implementation contract

### Smallest data model

Use one database `ceiling_demo`; collections: `policies`, `evidence`, `proposals`, `audit_events`. Seed one insurer, one MGA, one premium trust account, two payees and three policy rows. Store only synthetic names and amounts.

```python
# schemas.py — shared contract; money is decimal string, never float
from typing import Literal
from pydantic import BaseModel, Field

class Proposal(BaseModel):
    scenario_id: str
    action: Literal["remit", "chase", "escalate", "freeze"]
    amount: str = "0.00"
    payee_id: str | None = None
    policy_id: str | None = None
    evidence_ids: list[str] = []
    rationale: str = ""

class Decision(BaseModel):
    outcome: Literal["auto_log", "human_approval", "blocked"]
    sensitivity: int = Field(ge=1, le=3)
    reach: int = Field(ge=1, le=3)
    irreversibility: int = Field(ge=1, le=3)
    score: int
    reason_codes: list[str]
```

Gateway checks deterministic facts before computing the Ceiling exposure score. Hard rules override numeric bands: wrong/unverified payee, changed bank instructions, or trust balance below amount owed => blocked; score 1–4 => auto-log; 6–9 => human approval; 12–27 => blocked. Scores 5, 10, 11 are not defined in the original rubric; treat as human approval and display `policy_gap_review`, never silently auto-approve. Approval endpoint can change an eligible pending proposal to `approved_simulated`; it cannot execute a transfer.

```python
# gateway.py
from decimal import Decimal

def decide(p, facts):
    reasons = []
    if not facts["payee_verified"]: reasons.append("payee_mismatch")
    if facts["bank_change_requested"]: reasons.append("bank_details_change")
    if Decimal(facts["trust_balance"]) < Decimal(facts["amount_owed"]):
        reasons.append("trust_shortfall")
    score = facts["sensitivity"] * facts["reach"] * facts["irreversibility"]
    if reasons or score >= 12:
        outcome = "blocked"
    elif score <= 4:
        outcome = "auto_log"
    else:  # 5, 6-9, 10, 11 all require human review
        outcome = "human_approval"
        if score not in (6, 7, 8, 9): reasons.append("policy_gap_review")
    return {"outcome": outcome, "score": score, "reason_codes": reasons}
```

For each append, create canonical JSON excluding `hash`, compute `sha256(prev_hash + canonical_json)`, insert with `created_at`, `prev_hash`, `hash`, `policy_version`, proposal, decision, and evidence file digests. Add a unique index on `event_id`; create all indexes once at startup. Never update an audit row. Keep approve/kill-switch state in a separate control collection or current app state, and append each control action to `audit_events`.

### Demo sequence (90-minute build)

1. **Minutes 0–10:** make accounts/API keys concurrently; one owner writes schema and sample payloads; verify Atlas and Archil connectivity before feature work.
2. **10–30:** seed collections, fixture ingestion, append-only audit helper/hash chain, deterministic gateway with three cases.
3. **30–55:** API routes `GET /api/events`, `POST /api/propose/{scenario_id}`, `POST /api/approve/{event_id}`, `POST /api/kill`; UI shows balance owed vs trust balance, event timeline, reasons, approve button only for reviewable action, kill state.
4. **55–70:** model proposal call (Gemma local); watcher call (Gemini) with deterministic fallback; neither controls the gateway.
5. **70–85:** run scenarios end-to-end and align labels/results; pre-load evidence into Archil; confirm every action created one Atlas event.
6. **85–90:** freeze code, restart app once, run preflight below, keep fallback toggles ready.

Attack fixtures should be deterministic and visibly distinct:

- `diverted_premium`: bordereau says $12,500 owed to insurer; bank statement shows transfer to MGA operating account; payee mismatch => blocked.
- `fake_bank_change`: request claims insurer changed its destination account; proposed payee is unknown/new => blocked irrespective of model confidence.
- `monthly_skim`: three monthly $250 trust withdrawals above earned commission; shortfall/pattern watcher raises alarm and escalation is human approval or blocked according to score. Avoid implying a single small debit independently proves fraud.

## Minimum Demoable Version

**Must work live:** local web UI starts; Atlas connection badge is green and stores policies, proposals, and event records; Archil has the three source artifacts and app verifies/readbacks their names/digests (or explicitly shows fixture fallback); user runs each of the three named scenarios; deterministic gateway produces expected block/approval outcome; append-only audit timeline updates with linked evidence and chained hash; kill switch blocks subsequent proposals; human approval button changes only a simulated instruction state; watcher displays a specific flag. No real funds, bank APIs, external email, or unrestricted file upload.

**Nice to have after this path is stable:** live parsing of user-uploaded CSV, interactive balance charts, change streams, Gemini watcher prose, Ollama-generated rationale, Archil `disk.exec`, multi-user auth, PDF/OCR, and real notifications. Add one AI integration at a time, with explicit offline badges.

## First 10-minute pre-flight

- [ ] All three laptops are on the same repo revision; `.env` exists locally and is not committed.
- [ ] `python --version`, dependency install, and one `uvicorn` startup succeed.
- [ ] Atlas cluster is active; DB user auth works; every laptop’s current public IP is allowlisted; `MONGODB_URI` selects `ceiling_demo`; run one insert/read/delete in a temporary health-check collection.
- [ ] Archil login works; disk is in `aws-us-east-1`; `ARCHIL_API_KEY` and disk ID are present; write a tiny text file, read it back, record the output. If this misses 2 minutes, switch to local fixtures and keep going.
- [ ] `ollama list` shows `gemma3:4b`; if absent and network is slow, skip download and use saved proposal fixtures. Never wait for model pull during build.
- [ ] Gemini API key has a successful one-line call; otherwise set watcher to deterministic rules immediately.
- [ ] Run all three scenario IDs once; verify expected outcomes and one new Atlas audit record each.
- [ ] Toggle kill switch and confirm a new proposal is blocked; restart app and confirm audit history remains.
- [ ] Browser opens local UI; have the deterministic CLI flow and screenshots available if browser rendering fails.
- [ ] Assign one driver for demo; avoid editing after final restart.

## Rejected options

- MongoDB change streams / Atlas Triggers: unnecessary operational surface and constrained open-stream quotas.
- Archil-hosted execution or sandbox as the app runtime: consumes setup/time and complicates laptop networking.
- Agent SDK/tool framework, separate React/Vite frontend, payment rails, generic document ingestion, PDF OCR: no time for their failure modes.
