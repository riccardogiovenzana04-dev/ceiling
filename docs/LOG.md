# Ceiling: project log

A running record of how the idea and design changed. Newest entries at the top. For the current direction, [CLAUDE.md](../CLAUDE.md) is the final word. This log is history, not instructions.

---

## 6 Dec 2026: The safety layer as a package

- **`bounded_agency/`:** the gateway (S×R×I scores, bands, hard rules that fail closed), the hash-chained log (memory, JSONL, or any database via `new_event`/`verify`), a kill switch, and a `Guard` that runs propose → decide → log → run, wait or block, with re-checks on approval. Standard library only. Installable from git (`pyproject.toml` packages only this folder).
- **Ceiling runs on it.** `app/gateway.py` is now Ceiling's configuration of the package; checked identical to the old gateway on 1,008 combinations of action, finding, target, kill switch and names. `app/store.py` uses the package's chain; all 34 existing runs in Atlas still verify.
- **Example:** `examples/guarded_agent.py`, an expense agent fooled by an email, on plain Python.
- **Open:** the repository has no license yet, so others can read but not legally reuse the code.
- Tests: 25 new. 157 pass.

## 6 Dec 2026: Your own data

- **Import folders (`CEILING_DATA_DIR`):** Ceiling can now inspect an MGA's real reports and trust-account statements as CSV files, in the same format as the demo. Spec: BACKEND_SPEC §2b. Guide: [IMPORT.md](IMPORT.md).
- **Bank signatures on imports are self-signed**. With no bank connection, the user signs their own statements, and every page says "self-signed for testing, not from the bank". The alternative, accepting unsigned statements, was rejected because it weakens the product's main claim.
- **Names come from the program terms.** The demo's text is unchanged word for word. On an import, the inspector, gateway, agent prompt and dashboard use the program's own names.
- **Each program keeps its own run state**, so the demo and an import don't overwrite each other.
- Tests: 20 new (offline). 132 pass.

## 5 Dec 2026: Demo video

- **Added (PR #20):** the 2:53 narrated demo video ([video/ceiling-demo.mp4](../video/ceiling-demo.mp4)), its script as PDF, and the recording and voice-over tooling in [video/](../video/). The script and narration text are in [DEMO_SCRIPT.md](DEMO_SCRIPT.md) and [VIDEO_NARRATION.md](VIDEO_NARRATION.md).
- **Also:** a three-screen live dashboard for the demo and a purple-team review ([research/redteam/PURPLE_TEAM_2026-12-05.md](../research/redteam/PURPLE_TEAM_2026-12-05.md)).

## 5 Dec 2026: Pitch deck

- **Added [pitch/](../pitch/):** the 10-slide deck as PowerPoint (with speaker notes and timings) and PDF, plus its HTML source.
- **Story, about 4:45:** problem (premium sits in the MGA's bank account; the insurer sees a monthly report and a visit twice a year) → real cases (Martin Sarl, UIB, Marsh) → late vs gone ($134,580 in trust, $2,100 missing) → how Ceiling compares the MGA's reports with the signed bank feed → live demo → the gateway (bank-detail change scores 27, blocked) → tamper-evident log and law map → buyer and what's hard → close.
- **Look:** follows the dashboard redesign (Inter, navy, one lime accent) with consulting-style exhibits and drawn finance and insurance backgrounds.

## 5 Dec 2026: Security layer and hardened deployment

- **In the app ([app/security.py](../app/security.py), two lines in `main.py`):**
  - browser protections on every response: CSP, no framing, nosniff, HSTS behind HTTPS
  - cross-site POSTs refused, so another site can't use Maya's login to approve or flip the kill switch
  - login lockout: 10 failures in 5 minutes
  - security events written into the hash-chained log
- **Live control check:** `GET /api/security` and a **Security page** at `/security`. It shows 16 controls, each with live status, what it proves and the law behind it, plus the path one premium takes through the controls.
- **Honest by design:**
  - the database-role control actually tries an edit on the log and expects the database to refuse it
  - known gaps (MFA, the external hash anchor, the demo signing key) show as *To do*, never *Working*
- **[deploy/](../deploy/):**
  - Caddy (HTTPS, HSTS)
  - a sandboxed systemd unit
  - ufw plus SSH keys only, automatic patches and fail2ban
  - Atlas CLI roles (insert-only log)
  - a step-by-step README mapping each piece to Part 500
- **Spec:** BACKEND_SPEC §9. **Tests:** 17 new, offline. All 112 pass.

## 5 Dec 2026: Security law map

- **Added [SECURITY_LAW_MAP.md](SECURITY_LAW_MAP.md):** each piece of Ceiling's security layer, the law or standard it answers to, what that rule asks for, who it binds, and whether we've checked it (✓) or not yet (⚠). It matches backend v2.
- **Strongest legal hooks (verified):**
  - **Reg 29 (11 NYCRR 20.3):** no withdrawal may leave the trust balance below net premiums not yet remitted. That's exactly our shortfall check.
  - **NY's MGA rule, 11 NYCRR Part 33:** accounts at least monthly, an on-site review at least twice a year. The NAIC model adds that the MGA's acts are the insurer's acts.
  - **Part 500:** 500.6 audit trail, 500.7 access, 500.11 vendors (Ceiling is Harbor's vendor), 500.12 MFA, 500.15 encryption, 500.17 72-hour notice.
  - **Reg 152:** keep records 6 years, which is longer than Part 500's 5.
  - **Vendor rules:** Part 500.11 lists four contract terms (MFA, encryption, incident notice, security warranties). An incident at a vendor starts the insurer's 72-hour clock, so Ceiling commits to 24 hours. Complying with Part 500 also counts as complying with NY's SHIELD Act. The NAIC AI bulletin has 30 adopters, and its audit-rights clause is why insurers ask vendors for SOC 2.
- **Gaps we own:**
  - the bank feed is simulated
  - an Atlas admin can rewrite the log until month roots are anchored
  - the model is a third-party service
  - the demo login has no MFA yet
- **Notes:** [research/safety/notes/law_map/](../research/safety/notes/law_map/).

## 5 Dec 2026: Backend v2 merged (#10)

- **Camera version.** No action moves money. The signed bank feed is compared with Coastline's reports. The inspector runs in an Archil sandbox (read-only, no network, only this program's folder; tested live).
- **Story reconciled with the dashboard prototype (#9).** January is paid Mar 12, 10 days late and short by P-001. At Mar 31: $1,020 late and gone, $68,340 late but present, $2,100 missing from trust.
- **Model:** hosted Gemini Flash-Lite instead of local Gemma, to avoid a large VPS. The insurer's key is stored encrypted (AES-256-GCM, write-only).
- **Tests:** written by a separate model from `docs/BACKEND_SPEC.md` only. 95 unit + 9 Atlas integration tests pass. The first run caught 2 real bugs.
- **Next:** wire `prototype/index.html` to `/api/state` (see `docs/UI_WIRING.md`), anchor month roots on Archil, deploy to a VPS.

## 5 Dec 2026: Insurer dashboard prototype

- **Built [prototype/index.html](../prototype/index.html):** what Harbor's analyst Maya sees. It's a single self-contained file with no server, keys or network, so it works for the demo video even if the backend or wifi fails.
- **Contents:**
  - KPIs: premium at risk, late but present, late and gone
  - bank-feed coverage
  - trust vs required chart, plus a shortfall chart
  - finding cards with a drawer showing proof rows, fingerprints and "AI summary (unverified)"
  - approvals queue with S×R×I scores
  - chat with the assistant (which proposes only)
  - hash-chained audit log with Verify and a simulated admin edit
  - kill switch
  - connections page
- **The story:** a Next-month stepper walks through Plan v2's Jan–Mar attacks: P-001 caught on day 3, the …9999 email blocked at 27, the $300 skims becoming a $900 pattern, the edited bordereau, and $2,100 at risk.
- **Simulated:** all the data, the assistant's replies and the Gemini text. The ledger math, gateway bands (lane A's scores) and SHA-256 chain are computed in the page.
- **Insurer coverage pass:** added the views a delegated-authority team works in:
  - the premium flow waterfall per month (written → commission → net due → in trust → paid → outstanding)
  - aged premium owed, split into in trust vs gone
  - reporting compliance
  - policy lookup
  - binding authority terms and premium capacity used
  - a finding workflow (acknowledge, resolve with a required note)
  - a Rules & thresholds page for auditors
  - an audit pack export

## 5 Dec 2026: Agent spec, chat panel, VPS

- **Team discussion:** the agent needs a defined job and context, not a general-purpose chatbot. The product is a small insurer-side dashboard that Maya (Harbor) logs into. The agent lives in a chat on that dashboard and works through one case. It runs on a VPS.
- **Spec:** [AGENT_SPEC.md](AGENT_SPEC.md), aligned with Plan v2 (PR #7). It contains:
  - the agent's identity and scope (Harbor's assistant for Coastline MGA's trust account …7701)
  - the Q1 2026 case walkthrough
  - the system prompt
  - context instead of a tool loop, with output as v2 `Proposal` JSON
  - a `POST /api/chat` endpoint
  - the VPS setup (8 GB RAM for Gemma; systemd + Caddy + ufw; Ollama on 127.0.0.1 only)
  - a build brief for lane C's coding agent
- **Rule:** Approve is a button, never a chat message.
- **Open:**
  - ~~claim or premium?~~ **Decided: premium review.** Claims are out of scope.
  - the chat panel and the VPS aren't in lane C yet

## 5 Dec 2026: Plain-English 8-step story checked

- **The team's 8-step story:** shared box (Archil) → fingerprints in MongoDB → locked glass room (Archil sandbox) → detective with a notebook (fixed rules plus memory) → helper (Gemini) → rule-checker (gateway) → diary (hash-chained log) → dashboard.
- **New facts from the team's tests:**
  - in the Archil sandbox, writes to the evidence disk failed
  - outbound traffic to other sites was blocked, except to Gemini
- **Check:** see [STORY_CHECK.md](STORY_CHECK.md). The top three fixes:
  - name the AI that suggests actions and gets fooled
  - "day 3" needs a daily feed, not monthly papers
  - "nobody can secretly edit" → tamper-evident, and keep the latest fingerprint outside MongoDB

## 5 Dec 2026: Safety research added to the repo

- Added [research/safety/](../research/safety/): the agent-safety evidence report, the insured-side premium report (background only), and the raw notes behind both.
- What carries over to MGA premium oversight is listed in [research/safety/README.md](../research/safety/README.md). In short:
  - the bank-change hard block
  - fixed rules outside the model
  - the tamper-evident (not immutable) log
  - a watcher that can only raise an alarm
  - running totals per window to catch the skims
  - trust-account law (NY Ins. Law §2120, Reg 29)

## 5 Dec 2026: Direction settled, MGA premium oversight

Decided by the team. Details are in [CLAUDE.md](../CLAUDE.md) and [BUILD_PLAN.md](../research/implementation/BUILD_PLAN.md).

- **What it is:** an insurer-side view of the premium money its MGAs hold in trust. The aim is to see a late, missing or skimmed premium within days, not at next year's audit.
- **Why MGAs:** the insurer lends its balance sheet to smaller companies under delegated authority. Its checks today (monthly bordereaux, occasional audits) are slow. Speed is the problem.
- **How Ceiling fits:**
  - The MGA's evidence files go on Archil, and each file's hash is logged.
  - The agent proposes actions: chase a payment, escalate, or release commission.
  - The gateway scores each action with Sensitivity × Reach × Irreversibility and decides.
  - Every step goes into a hash-chained log in MongoDB Atlas.
  - Fixed rules detect problems, and Gemini explains them.
  - A kill switch stops the agent.
- **Demo attacks:**
  - the diverted P-001 premium
  - the fake bank-change email (27 → BLOCKED)
  - three $300 skims, each under the $500 alert
- **Pitch line:** "You'll find this at next year's audit. We show it to you on day 3."
- **Superseded:**
  - the accounts-payable agent
  - the insured-owner premium tool
  - the UK client-money (CASS 5) tool
  - the retail-agency trust-account tool

## 5 Dec 2026: Explored, the insured owner's side of premiums (superseded)

- **Idea:** large commercial property owners ($100M–$3B of property, $300K–$5M a year in premiums) paying premiums through broker → wholesaler/MGA → carrier.
- **Key finding:** under NY Ins. Law §2121, a premium the broker receives counts as paid to the insurer. The owner's exposure is the step *before* the broker: a fake invoice or changed bank details.
- **Why it was dropped:** the team chose the insurer's view of MGA trust money instead. The report is kept as background in [research/safety/insured_premium_security.md](../research/safety/insured_premium_security.md).

## 5 Dec 2026: Gateway design fixes from research (carry over)

1. Fixed rules run first and can only make the band stricter: `final_band = max(score_band, rule_band)`.
2. Hard overrides:
   - changed payee bank details are never auto-approved
   - maximum sensitivity + irreversible + new payee is always blocked
3. Running totals per payee and per window stop split payments. Precedent: SEC Rule 15c3-5.
4. The agent passes only IDs and amounts. The gateway reads bank details from its own records.
5. The watcher sees structured, redacted fields only. It can pause but never approve.
6. MongoDB:
   - the audit log has its own collection
   - the gateway user has only INSERT and FIND
   - the agent user has no access to the log
   - entries are hash-chained, with the head hash anchored outside Atlas
   - call the log "tamper-evident"
7. Irreversibility by payment method: wire / RTP / FedNow = 3, ACH = 2, card = 1. A bank-detail change = 3.
8. Ollama listens only on 127.0.0.1. Approvals are tied to the exact proposal.

## 5 Dec 2026: Original idea (superseded)

- **What it was:** an accounts-payable agent on local Gemma 3 4B.
- **Safety design:** all of it lives outside the model.
  - The agent proposes, and a fixed-rule gateway decides.
  - Agent Exposure Limit = Sensitivity × Reach × Irreversibility: 1–4 auto, 6–9 human, 12–27 blocked.
  - External log, Gemini watcher, kill switch.
- **Source:** Bounded Agency, from Riccardo Aleinikov Giovenzana's paper ["When the Guardrails Come Off"](paper/When-the-Guardrails-Come-Off.pdf).
