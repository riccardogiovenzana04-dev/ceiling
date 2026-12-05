You are a hostile red-team reviewer (security + product + insurance-industry skeptic) for a hackathon team's product plan. Be blunt and specific. Do not be polite or encouraging; find what breaks.

Read, in the repo (your working directory):
- research/redteam/PLAN_UNDER_REVIEW.md  <- THE PLAN (authoritative)
- research/README.md, docs/PITCH.md       <- evidence and pitch
- research/go-to-market/*.md              <- prior agent research on buyers/channels/incumbents (drafts; verify anything you rely on)
- tests/smoke_mongo.py, tests/smoke_archil.py <- what has actually been tested

Use web search to verify industry facts. Cite URLs. Mark inference as "(inferred)".

Deliver two parts:

PART A — VULNERABILITIES. Attack the plan from every angle; for each finding give: severity (critical/high/medium/low), the concrete attack or failure scenario, why the current design doesn't stop it, and a specific fix (and whether the fix fits a 2-hour hackathon build or is production-only). Cover at least:
1. Security: multi-tenant isolation, the API-key storage and Archil header-injection design (who can read the key back? Archil as a key holder; our app process memory), hash-chain/audit-log integrity (who can rewrite history, genesis/anchoring, per-tenant chains, the DB admin), Merkle month fingerprint, sandbox escape/egress (exfiltration through the allowed Gemini endpoint, prompt injection via MGA files into Gemini output shown to the analyst), gateway bypass, kill-switch abuse, supply chain.
2. Data/fraud realism: can a fraudulent MGA defeat it? (multiple/undisclosed trust accounts, commingling, timing games around cutoffs, netting, premium finance lump sums, agency-bill lag from retail agents, installments, return premiums, fees/taxes, sweeping to operating then back before statement date, collusion with a bank employee, forged "bank feed" if the MGA controls the aggregator connection). False positives that would bury the analyst.
3. Feasibility of the critical new input: how does a read-only bank feed of an MGA's trust account actually get to an insurer in the US/UK today (BAI2/SFTP, bank portals, open banking / FCA AIS in UK, aggregators like Plaid/MX for business accounts, account control agreements, bank confirmations/audit confirmations e.g. Confirmation.com)? Who must consent, cost, time to set up, and whether MGAs would refuse.
4. Demo/pitch weaknesses a judge would attack.

PART B — IS IT ACTUALLY USEFUL VS STATUS QUO? Compare against what insurers/fronting carriers actually do today for MGA premium oversight (monthly bordereaux + bordereau management platforms, account current reconciliation, credit control, periodic and continuous audits by firms, Lloyd's DA oversight, fronting carrier requirements post-Vesttoo, trust account requirements, collateral/LOCs, premium payment warranties, E&O/crime insurance, MGA bonds, payment of premium to agent = payment to insurer rules). Find any existing products that already offer continuous bank-level monitoring of MGA trust accounts. Then give a verdict: useful / marginal / not useful, for whom, with evidence and a confidence level, and the single change to the plan that would most increase its real-world usefulness.

Write markdown to research/redteam/REDTEAM_REPORT.md (under ~350 lines). Start with a 6-line executive summary: top 3 vulnerabilities, verdict, the one change. Do not modify any other file.
