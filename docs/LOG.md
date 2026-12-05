# Ceiling: project log

A running record of how the idea and design changed. Newest entries at the top. For the current direction, [CLAUDE.md](../CLAUDE.md) is the final word. This log is history, not instructions.

---

## 5 Dec 2026: Plan v2 after the red team (current)

- **Framing:** "Credit control tells you it's late. Ceiling tells you whether it's still there." It's a camera, not a gate: Ceiling never moves money.
- **Why:** in the FCA Sarl case, insurers had *already* pointed out the missing remittances (final notice §2.4). Detecting lateness wasn't the gap. Telling late-but-present from late-and-gone was.
- **New input:** a signed, read-only bank feed of a verified, dedicated collection account (…7701), compared with the bordereau, account current and remittance advice the MGA already sends.
- **Program terms:** 15% commission, net due 30 days after month end.
- **Tested:**
  - Archil: read-only sandbox mount, deny-by-default egress except Gemini, persistent `/app/state`.
  - MongoDB: `audit_events` is insert-only, there's no delete anywhere, and change streams work per collection.
- **Red team verdict:** marginal as written. Its main fix, now adopted, is to require a bank-verified dedicated account at onboarding. Report: [research/redteam/REDTEAM_REPORT.md](../research/redteam/REDTEAM_REPORT.md).
- **Build:** [BUILD_PLAN.md](../research/implementation/BUILD_PLAN.md) v2, [app/contracts.py](../app/contracts.py), task files in [docs/lanes/](lanes/).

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
