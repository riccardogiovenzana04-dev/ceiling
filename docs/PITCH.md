# Pitch: why insurers would care

## The one reason: insurers find out too late

**Today an insurer learns that an MGA is sitting on, or taking, its premium money at the next audit, or when a customer's claim is denied. Ceiling tells them within days.**

The current checks work, just late. They are periodic and based on samples: monthly bordereaux and an annual or occasional audit. Losses build up between checks.

| Case | How long it went on | Status |
|---|---|---|
| FCA vs Martin Sarl, Perry Prowse (UK, 2024): client money misused, customers uninsured without knowing, at least one claim rejected | About **23 months** (Nov 2017 to Oct 2019) | verified |
| IRDAI vs UIB Insurance Brokers (India, 2025): payments to insurers late, found at regulator inspection | Up to **1,151 days** | verified |
| IRDAI vs Marsh India (2024): 826 late payments, 49 over 180 days | Over 3 years | verified |
| Lloyd's oversight guidance names late reports and late premium settlement as early warning signs | n/a | agent report, not re-checked |

Ceiling doesn't prevent fraud. **It limits how big a loss can get**, because a problem caught at month 1 is smaller than one caught at month 23.

**Pitch line:** *"You'll find this at next year's audit. We show it to you on day 3."*

## Lead with the insurer's question, not our technology

> "How much of your premium is sitting with your MGAs right now, is all of it actually there, and how long has it been there?"

Open the demo with one number, for example **"Premium at risk: $2,100 across 1 MGA. Oldest unexplained item: 64 days."** Then show where it came from.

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
8. **Incumbents can copy it.** AutoRek and Vertafore already reconcile these files. What we have that they don't is the insurer-side view across many MGAs.

## Ask anyone from insurance at the event

> "How long would it take you today to notice an MGA was $900 short?"
