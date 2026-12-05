# Pitch: why insurers would care

## The one reason: insurers can't tell "late" from "gone"

**Credit control tells an insurer its premium is late. Ceiling tells it whether the money is still there.**

Late payments from MGAs are common and usually tolerated, so they get chased, not escalated. Missing money is an emergency. Today an insurer can't tell which one it's looking at until an auditor compares the MGA's reports with its bank, maybe once a year.

**Proof:**
- **FCA vs Martin Sarl (UK, 2024).** Insurers **had already pointed out** the missing remittances: he failed to pass premiums on "even after the failure had been pointed out to him by insurers" (final notice §2.4, verified). What they couldn't see was that the money was going out of the client account in **132 transfers**. Customers were left uninsured without knowing, and at least one claim was rejected. It ran for about 23 months.
- **IRDAI vs UIB (India, 2025).** Remittances were up to **1,151 days late**, found at a regulator inspection (verified).
- **Marsh McLennan, 2024:** $497M of interest earned on $15.1B of client money held (verified, 10-K). Holding other people's premium is big business.

**Pitch line:** *"Credit control tells you it's late. Ceiling tells you whether it's still there."*

## What's actually new

The insurer already gets the MGA's monthly reports: bordereau, account current, remittance advice. Those are the MGA describing itself. **The new input is the MGA's trust bank account, sent straight from the bank, read-only**, compared with those reports every day.

- **Onboarding condition:** a verified, dedicated collection account for the program. No verified account means no pilot.
- **Without the bank feed** this is just faster bordereau checking, which AutoRek, Brisc, Xceedance and Diesta already sell. **With it**, we do the auditor's comparison daily, from the insurer's side.

## Lead with the insurer's question, not our technology

> "How much of your premium is sitting with your MGAs right now, is all of it actually there, and how long has it been there?"

Open the demo with one number, split in two: **"Late but present: $68,340. Late and gone: $1,020. Missing from trust: $2,100."** Then show where it came from.

| What we built | What the insurer hears |
|---|---|
| Archil evidence folder and month-end checkpoints | "The MGA's files, exactly as they were submitted. They can't be quietly changed afterwards." |
| Hash-chained MongoDB log | "A record your auditor and regulator can rely on." |
| Trust balance vs owed chart | "Money at risk right now, for each MGA." |
| Gateway blocks the bank-detail change | "Even if the AI is fooled, the money doesn't move." |

## Who buys, who uses

- **Buyer:** a fronting or program insurer that lets MGAs write policies for it. The budget belongs to its CFO or Head of Delegated Authority.
- **Daily user:** the insurer's program accountant or delegated-authority analyst.
- **Other side:** the MGA's controller, who supplies the data.
- **How it gets in:** the insurer's contract with the MGA already gives it audit rights and requires monthly cash reports. We add one clause: read-only access to the trust-account bank feed and premium reports. It's easiest at contract renewal or when signing a new MGA.

## Trade-offs (be ready to say these out loud)

1. **The MGA has to agree to share its data, and it won't like it.** It loses privacy and the interest it earns on the money, and it can look like the insurer doesn't trust it. The insurer has to make it a contract condition.
2. **Statements uploaded by the MGA can be forged.** A hash only proves a file wasn't changed after upload. Vesttoo (2023) used forged letters of credit. The production version needs a **read-only feed straight from the MGA's bank to the insurer**, which means a bank partnership and an agreement between the MGA, its bank and the insurer. Say this before a judge asks.
3. **False alarms.** Timing differences, refunds, cancellations and premium-finance payments can look like shortfalls. Too many false alarms and people stop reading them. Each MGA's file formats also need mapping before it can be monitored.
4. **Seeing a problem means having to act on it.** Once the insurer can see a shortfall, it can't claim it didn't know, so it has to respond faster.
5. **It adds to the audit, at least at first.** It saves money only if auditors and regulators accept continuous monitoring and reduce sampling, which takes years.
6. **It's a new target.** Many MGAs' bank and policy data in one place creates a security and privacy risk the insurer didn't have before.
7. **AI in a regulated workflow.** Our answer is the design: the AI only proposes, and fixed rules make every decision.
8. **Incumbents are close.** AutoRek, Brisc, Xceedance and Diesta already do bank-connected insurance reconciliation. The red team found no one documenting the full combination: the insurer receiving the MGA's trust account straight from the bank, verifying coverage, and watching money in and out. That gap is real but narrow. See [the red-team report](../research/redteam/REDTEAM_REPORT.md).
9. **The bank feed is the hard part.** It needs the MGA's authorized signers and the bank to agree. Routes: a bank file feed (BAI2) over SFTP, with weeks of setup and one published US price of $250 setup plus about $125 a month; Plaid or MX in the US, which may not support trust accounts; or UK Open Banking, which needs fresh consent every 90 days.

## Ask anyone from insurance at the event

> "How long would it take you today to notice an MGA was $900 short?"
