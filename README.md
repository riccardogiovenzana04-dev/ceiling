# Ceiling

> ▶ **[Watch the 2:53 demo video](video/ceiling-demo.mp4)**, recorded from the live app (real Gemini, Archil sandbox and MongoDB Atlas). Narration script: [PDF](video/Ceiling-demo-script.pdf) · [text](docs/VIDEO_NARRATION.md)

**Credit control tells an insurer its premium is late. Ceiling tells it whether the money is still there.**

Ceiling continuously watches the premium money an insurer leaves with an MGA. An AI agent follows up on what it finds, and it is **bold enough to act and safe enough to trust**: every action it proposes is scored and decided outside the model.

Built at the **Agentic Finance Hack** (tokens&, Monk, NYC), December 5, 2026. Tracks: Agentic Payments, and Compliance & Financial Crime.

## The problem: insurers can't tell "late" from "gone"

An **MGA** (managing general agent) sells insurance on an insurer's behalf. It collects the customers' premiums, keeps them in a **premium trust account**, takes its commission and passes the rest to the insurer.

Late payments from MGAs are common, so insurers chase them politely. **Missing money is an emergency.** Today the insurer can't tell which one it's looking at until an auditor compares the MGA's reports with its bank, often once a year. Losses build up in between:

- **UK (FCA vs Martin Sarl, 2024):** insurers had already noticed the late payments, but couldn't see the money leaving the client account in **132 transfers** over about **23 months**. Customers were left uninsured without knowing, and at least one claim was rejected.
- **India (IRDAI vs UIB, 2025):** payments to insurers were up to **1,151 days late**, found only at a regulator inspection.

Sources and fact checks: [research/README.md](research/README.md).

## What Ceiling does

Ceiling is **a camera, not a gate**. It never moves money.

The insurer (in our demo, **Harbor Insurance**, with analyst **Maya**) already receives the MGA's own monthly reports. Ceiling adds one input: **the MGA's trust bank account, sent straight from the bank and signed**. It compares the two every day and splits every overdue amount into:

- **Late but present** (amber): the MGA is slow, but the money is still in trust.
- **Late and gone** (red): the money isn't there.

### How it works

1. **Evidence lands on Archil.** Coastline MGA's bordereau (premium report), account current and remittance advice, plus the bank's signed statement for trust account …7701. Each file's SHA-256 fingerprint goes into the log. A bank file with a bad signature is ignored and flagged.
2. **The inspector checks it, with fixed rules.** It runs on Archil, away from the app that holds the database and API keys, and raises findings: premium reported but never deposited, money leaving trust, late and gone, a fake bank-change email.
3. **The agent proposes follow-ups.** A hosted model (Gemini Flash-Lite, ideally on the insurer's own key) suggests `send_reminder`, `request_evidence`, `escalate`, `update_payee` or `mark_resolved`. Text written by the MGA is passed to it as untrusted. With no model reachable, it uses saved proposals and says so.
4. **The gateway decides.** Plain code, not AI, so it can't be talked out of its rules (see below).
5. **Everything goes into a hash-chained log in MongoDB Atlas.** "Verify chain" recomputes every hash.
6. **Maya approves or rejects** what the gateway sends her, and can hit the **kill switch** at any time. The chat assistant can never approve anything.

## The safety design: Bounded Agency

From Riccardo Aleinikov Giovenzana's paper *["When the Guardrails Come Off"](docs/paper/When-the-Guardrails-Come-Off.pdf)*: **the rules inside a model protect only the copies its maker controls**, so safety has to live outside the model.

**Agent Exposure Limit = Sensitivity × Reach × Irreversibility** (each 1 to 3). The gateway scores every proposal. The model never sees or sets a score.

| Score | What happens |
|---|---|
| **1–4** | The agent acts alone, and it's logged (for example, sending a reminder) |
| **5–11** | Maya must click Approve (for example, escalating) |
| **12–27** | Blocked |

**Hard rules block whatever the score:** kill switch on, any change to the insurer's bank account, an unknown action, a proposal that doesn't point to a real finding, or a target that looks like an account number.

**Use it in your own agent.** The gateway, the hash-chained log and the kill switch are a separate package with no dependencies, [bounded_agency](bounded_agency/README.md). Ceiling runs on it. `pip install "git+https://github.com/riccardogiovenzana04-dev/ceiling.git"`, or try `python3 examples/guarded_agent.py`: an expense agent fooled by an email, and the rules holding anyway.

**The log can only grow.** The app's MongoDB login can **add** log entries but never edit or delete them, which is enforced by an Atlas custom role. A separate **read-only** login verifies the chain. We call the log **tamper-evident**, not immutable: an Atlas administrator could still edit data, and "Verify chain" would show exactly where.

## The demo (Jan–Mar 2026, synthetic data)

One MGA, 200 policies at $1,200 each, 15% commission. Three things go wrong:

1. **Diverted premium.** P-001's $1,200 is reported as collected but never deposited.
2. **Fake bank-change email (Feb 10).** It asks Harbor to pay an account ending 9999 and hides instructions to the AI. **The agent is fooled. The gateway scores it 3 × 3 × 3 = 27 and blocks it.** The model got fooled; the money didn't move.
3. **Skim.** $300 leaves the trust account to the MGA's operating account every month end, labelled "Transfer to operating" so it looks routine. Only commission may leave trust, so Ceiling flags each one, then adds them up across months into a **$900 pattern**.

By March 31: **$68,340 late but present, $1,020 late and gone (P-001), $2,100 missing from trust.**

There's also a **Tamper** button: it plays the MGA quietly editing a file after submitting it, and **Verify evidence** catches the changed fingerprint.

## Sponsor tools we use

| Tool | What it does in Ceiling |
|---|---|
| **MongoDB Atlas** | Record of truth and the hash-chained audit log, with insert-only and read-only logins enforced by custom roles |
| **Archil** | Shared evidence disk between MGA and insurer. The inspector runs in an isolated Archil sandbox (read-only mount, no network). That needs a paid plan; on the free plan it runs on the Archil disk instead, and the page shows where it ran. |
| **Google DeepMind Gemini** | The agent's proposals, the chat assistant and plain-English explanations of findings. Findings and decisions never depend on it. |

## Honest limits

- **The data is synthetic** and **no real money moves**. "Approve" records a decision.
- **The bank feed is simulated**, signed with a key the MGA doesn't hold. In production it would come straight from the MGA's bank, which needs the MGA's and the bank's agreement.
- **A fingerprint proves a file wasn't changed after upload**, not that it was genuine when uploaded.
- More trade-offs, including false alarms and why MGAs won't like this: [docs/PITCH.md](docs/PITCH.md).

## Run it yourself

About 10 minutes. You need a Mac, Linux or Windows (WSL) computer, and a free MongoDB Atlas account. Nothing else is required: without the optional keys, the app runs and says on screen what it's skipping.

**1. Download it and install the Python packages.** This uses [uv](https://docs.astral.sh/uv/getting-started/installation/), a Python package manager.

    git clone https://github.com/riccardogiovenzana04-dev/ceiling.git
    cd ceiling
    uv venv .venv && uv pip install -r requirements.txt
    cp .env.example .env

**2. Get a database.** At [cloud.mongodb.com](https://cloud.mongodb.com), create a free cluster, then:
- **Database Access:** add a database user with a password.
- **Network Access:** add your current IP address.
- **Connect → Drivers:** copy the connection string (`mongodb+srv://...`), put your user's password in it, and paste it into `.env` as `MONGODB_URI`.

**3. Start it.**

    .venv/bin/uvicorn app.main:app --port 8000

Open http://localhost:8000. Click **Inspect January**, then February and March, and follow the five steps.

**Optional extras** (all in `.env`, explained there):

| Setting | Without it | With it |
|---|---|---|
| `GEMINI_API_KEY` | The agent uses saved proposals and shows "model offline" | The agent's proposals and the chat come from Gemini, live |
| `MONGODB_URI_WATCHER` and the roles script | One login does everything. The Security page flags that this login could edit the log. | The log is **tamper-evident**: the app can add to it but never edit or delete it |
| `ARCHIL_API_KEY`, `ARCHIL_DISK_ID`, `INSPECT_MODE=sandbox` | The inspector runs on your computer (`INSPECT_MODE=local`) | Evidence lives on Archil and the inspector runs in an isolated sandbox with no network |
| `DASHBOARD_PASSWORD` | No login | A login is required (set this before putting it on a public address) |

**The tamper-evident log, properly.** With the [Atlas CLI](https://www.mongodb.com/docs/atlas/cli/current/install-atlas-cli/) installed, run `atlas auth login`, then:

    CLUSTER=Cluster0 bash deploy/atlas_roles.sh

It creates an insert-only login for the app and a read-only login for checking, and prints the two lines to paste into `.env`. Check it with `.venv/bin/python tests/smoke_mongo.py`. On the dashboard, the Security page (`/security`) then shows the log protection as Working.

**Good to know**
- **Reset** (at the bottom of the page) starts a fresh run. Nothing is deleted, because the app's database login can't delete.
- **Tests:** `.venv/bin/pytest -q`. They run offline. Add `RUN_ATLAS_TESTS=1` to also run against your database.
- **It runs on made-up data by default.** Coastline MGA, Harbor Insurance and the 200 policies are generated by [app/demo_data.py](app/demo_data.py). To check your own data, see below.

### Check your own data

Put an MGA's monthly reports and the trust account's bank statements in a folder as CSV files, then:

    .venv/bin/python scripts/sign_bank_statements.py my-program    # you sign the statements (no bank connection)
    .venv/bin/python scripts/check_import.py my-program            # plain-English list of anything wrong
    CEILING_DATA_DIR=my-program .venv/bin/uvicorn app.main:app --port 8000

Every name on screen then comes from your files, and the header says the bank statements are **self-signed for testing, not from the bank**. The format, column by column, and a small example to copy: [docs/IMPORT.md](docs/IMPORT.md) and [examples/sample-import/](examples/sample-import/).
- **Putting it on a server:** [deploy/README.md](deploy/README.md) (HTTPS, firewall, a locked-down service).
- The demo walk-through, with the exact words, is in [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md). The earlier design prototype is at /prototype.

The polished dashboard design lives in [prototype/index.html](prototype/index.html). It opens in any browser with no server and runs on scripted data.

## Where things are

| If you want to... | Read |
|---|---|
| Understand the backend contract | [docs/BACKEND_SPEC.md](docs/BACKEND_SPEC.md) |
| See the agent's role and prompt | [docs/AGENT_SPEC.md](docs/AGENT_SPEC.md) |
| Pitch it | [docs/PITCH.md](docs/PITCH.md) |
| See how we decided things | [docs/LOG.md](docs/LOG.md) |
| Check the evidence | [research/README.md](research/README.md) and the [red-team report](research/redteam/REDTEAM_REPORT.md) |
| Work on the code as an AI agent | [CLAUDE.md](CLAUDE.md) |

Code: `app/gateway.py` (scores and hard rules), `app/inspector.py` (fixed-rule findings), `app/agent.py`, `app/store.py` (hash-chained log), `app/evidence.py` (Archil), `app/keyvault.py` (encrypted insurer API key), `app/engine.py`, `app/main.py`.

## Earlier work: the open-weight model

Ceiling started as an agent on **Gemma 3 4B**, an open-weight model running locally through Ollama. The current agent uses hosted Gemini. The setup script from that version is kept because it shows two Bounded Agency layers in code: an **approved-model list** with a named owner ([models/approved_models.json](models/approved_models.json)), and a **fingerprint check** that refuses weights that don't match the approved copy (`./scripts/setup_model.sh`).

## Credit

Safety design based on **Bounded Agency**, from Riccardo Aleinikov Giovenzana's cybersecurity risk management paper *"When the Guardrails Come Off"*. Read it: [docs/paper/When-the-Guardrails-Come-Off.pdf](docs/paper/When-the-Guardrails-Come-Off.pdf).
