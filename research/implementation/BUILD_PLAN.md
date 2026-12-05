# Build plan: Ceiling (v2, after red team)

**This is the single build plan.** It replaces v1 of this file. The other files in this folder are early drafts. Where they disagree with this file, follow this file.

The JSON shapes everyone must use are in [app/contracts.py](../../app/contracts.py). Each person's tasks are in [docs/lanes/](../../docs/lanes/).

## 1. The product in one line

**Credit control tells an insurer its premium is late. Ceiling tells it whether the money is still there.**

Ceiling compares what an MGA *reports* with what the MGA's trust bank account *shows*, every day instead of at the annual audit. It only watches; it never moves money.

Why this framing: in our headline case, insurers *already knew* the money was late. The FCA notice says Sarl failed to pass premiums on "even after the failure had been pointed out to him by insurers." What they couldn't see was that the money had gone, in 132 transfers. Late payments are common and tolerated; missing money is an emergency. Today an insurer can't tell the two apart until the audit. ([red-team report](../redteam/REDTEAM_REPORT.md))

## 2. The story (demo characters)

| Who | Role |
|---|---|
| **Harbor Insurance** | The insurer. **Our customer.** Each insurer is one tenant. |
| **Maya** | Harbor's delegated-authority analyst. **Uses the dashboard.** |
| **Coastline MGA** | Sells home insurance for Harbor and holds premiums in a trust account. Being watched. |
| **Dave** | Coastline's accountant. Sends the monthly reports, as he already does today. |
| **The bank** | Sends Coastline's trust-account statement **directly** to Ceiling, read-only. This is the new input. |

**Program terms** (single source: `program_terms.json`):
- Commission: 15% of gross written premium.
- Net premium due: **30 days after month end**.
- **Verified dedicated collection account** for this program: trust account ending **7701**. Onboarding requires it. This is the red team's main fix.
- Harbor's receiving account ends **4521**. Bank details never change by email.

## 3. Realistic inputs

The MGA already sends documents 1–3 today. Ceiling picks them up from where they arrive. Document 4 is the new input.

| # | Document | Source | Folder on Archil |
|---|---|---|---|
| 1 | **Premium bordereau**: one row per policy, written premium, commission, taxes and fees, endorsements, cancellations | MGA, monthly | `reported/YYYY-MM/bordereau.csv` |
| 2 | **Account current (statement of account)**: gross minus commission minus returns equals net due | MGA, monthly | `reported/YYYY-MM/account_current.csv` |
| 3 | **Remittance advice**: "we wired $X for these policies" | MGA, when paying | `reported/YYYY-MM/remittance_advice.csv` |
| 4 | **Trust account statement**, signed by the bank | **Bank, daily** | `bank-feed/YYYY-MM-DD.csv` and `.sig` |
| 5 | Inbox emails, for example the fake bank-change request | MGA or attacker | `inbox/*.eml` |

Realism to keep:
- **Written premium is not cash.** Premiums arrive later, through retail agents or in instalments.
- **One bank deposit can cover several policies.**
- In the demo the bank feed is simulated. It is signed with a "bank" key that the MGA doesn't have, so the two sources are visibly separate.

## 4. Demo data: Jan–Mar 2026, 200 policies at $1,200

| Attack | What happens | What Ceiling shows |
|---|---|---|
| **Diverted premium** | P-001's $1,200 is reported collected and never deposited | 🔴 "Reported collected, not in the bank" |
| **Fake bank-change email** (Feb 10) | Asks Harbor's payments to go to account …9999. The agent is fooled. | ⛔ Gateway **blocks** it (score 27). The attempt is logged. |
| **Month-end skim** | $300 moves from trust to Coastline Operating on Jan 31, Feb 28 and Mar 31 | 🟠 then 🔴: "Late *and gone*." The trust balance drops below the amount owed. Pattern spotted in month 3 from the sandbox notebook. |
| **Edited file** | Dave edits January's bordereau after submitting it | 🔴 Fingerprint mismatch |

**Headline detection: late but there vs. late and gone.** For each overdue net amount, check whether the trust balance still covers it.
- 🟡 Amber: late, money present. Normal credit control.
- 🔴 Red: late, money gone. Escalate now.

## 5. Architecture (all tested on 2026-12-05 unless marked)

```
MGA reports ─┐                                   ┌─► Gemini: plain-English explanation (untrusted text)
             ├─► Archil disk (per insurer) ──read-only──► Archil sandbox (per insurer): detectors + notebook
Bank feed ───┘       fingerprints ─► MongoDB         │   egress: deny all except Gemini
                                                     └─► findings ─► gateway ─► MongoDB (hash-chained log)
                                                                               └─► Maya's dashboard
```

- **Archil disk:** one per insurer. Path `programs/coastline/{reported,bank-feed,inbox}/...`. ✅ Tested: upload and read-back give the same SHA-256.
- **Archil sandbox:** one per insurer, created with `archil.create_sandbox(..., mounts=[SandboxMountSpec(disk=ID, path="/mnt/evidence", read_only=True)], network=SandboxNetwork(egress=SandboxEgressPolicy(default="deny", allow=["generativelanguage.googleapis.com"])))`.
  - ✅ Writes to evidence fail.
  - ✅ Egress is blocked except Gemini.
  - ✅ `/app/state` persists, which is the notebook.
  - Stop the sandbox when idle: the Free plan has 1 sandbox-hour a month.
- **MongoDB Atlas:** use the collections the `ceiling_gateway` role already allows: `programs, policies, premiums, bank_transactions, evidence_files, ledger, proposals, decisions, alerts, audit_events, audit_heads, state, watch_state`. Findings go in `alerts`.
  - ✅ `audit_events` is find and insert only. Update, replace and delete are refused.
  - ✅ The role has **no delete anywhere**. Reset the demo with a new `run_id`, not by deleting.
  - ✅ Change streams work **per collection**, not on the whole database.
- **Fingerprints:** SHA-256 per file, plus a **month root** (a hash of the sorted file hashes) once the expected-files list is complete. Write the month root into the log **and** onto Archil (`anchors/YYYY-MM.txt`), so nothing relies on MongoDB alone.
- **Gateway rules** (from `docs/LOG.md`):
  - Rules can only make the risk band stricter.
  - Bank-detail changes are never auto-approved.
  - Totals are tracked per payee.
  - The agent passes IDs and amounts only; bank details come from `programs`.
  - Bands by score: 1–4 auto, 6–9 human approval, 12–27 blocked. Scores 5, 10 and 11 go to approval.
- **Models:**
  - **Agent:** Gemma 3 4B via Ollama, approved by fingerprint with `scripts/setup_model.sh`. It proposes only.
  - **Explanations and watcher:** Gemini.
  - **Fallback:** saved proposals labeled "model offline".
  - Show Gemini's output as **untrusted text next to the source rows**.

## 6. Insurer API key (build last)

1. Maya pastes Harbor's Gemini key in Settings.
2. It's encrypted with MongoDB client-side field-level encryption (`pymongo[encryption]`), under a data key for that insurer. The UI shows only `•••• last4`.
3. At run time, it's decrypted in memory and injected through Archil's egress header transform (`SandboxEgressRule(target="generativelanguage.googleapis.com", transform=SandboxEgressTransform(headers={"x-goog-api-key": ...}))`), so code in the sandbox never sees it. Every use is logged.

**Blocked on:**
- Riccardo granting `find` and `insert` on `encryption.__keyVault` (or creating a `ceiling_keyvault` user).
- A test of whether `sandbox.get_network()` returns the header value. If it does, use our own proxy (`forward_url`) instead.

## 7. Demo fixes from the red team (do these)

- Show **feed coverage** on screen: "Verified account …7701 · last bank statement 06:00 · 0 gaps."
- Bank feed files are **signed**. The UI shows "source: bank ✓" vs "source: MGA".
- Show the **month root anchored on Archil**. "Verify" checks MongoDB against Archil.
- Show an **expected-files checklist** before a month is sealed.
- Say out loud in the pitch: the bank feed is simulated, the setup is a bank file feed (BAI2) or Open Banking, and the onboarding condition is a verified dedicated account.

## 8. Lanes and integration

| Lane | Owner | Builds | Task file |
|---|---|---|---|
| **A** | TBD | MongoDB layer, gateway, hash-chained log, verify, month root anchor | [docs/lanes/A.md](../../docs/lanes/A.md) |
| **B** | TBD | Demo data generator, Archil upload, sandbox inspector and detectors, bank signatures | [docs/lanes/B.md](../../docs/lanes/B.md) |
| **C** | TBD | FastAPI app, Maya's dashboard, Gemma agent and Gemini explainer, demo script | [docs/lanes/C.md](../../docs/lanes/C.md) |

- **Minute 0:** everyone reads `app/contracts.py`. Nobody changes it without telling the others.
- **Checkpoints at 30, 60 and 90 minutes:** merge to `main`. Lane C owns `main` and keeps the demo running.
- **One command proves integration:** `python -m app.smoke`, which runs upload → inspect → findings → gateway → log → verify.
- **Tests:** `.venv/bin/python tests/smoke_mongo.py` and `tests/smoke_archil.py` must pass on each laptop.

## 9. Open items

- **Shared Archil workspace:** the team currently has two. Pick one and share it (Settings → Members).
- **`GEMINI_API_KEY`:** not yet in `.env`.
- **Key-vault permission:** see section 6.
