# Research: insurance premium flows

Research done on 2026-12-05 during the hackathon. **Start here.** This page is the summary. The folders below hold the full reports.

## How this was done

- AI research agents (Codex, GPT-6-Luna) each investigated one question in parallel. They were told not to assume a problem exists and to cite a source for every claim. The exact prompts are in [`prompts/`](prompts/).
- Afterwards, the claims that matter most were checked against the original sources. Each fact below is marked **[verified]**, **[agent report, not re-checked]** or **[unverified]**.
- The agent reports are drafts. They can be wrong. Before you put a number on a slide, look for it in the "Verified facts" section below.

| Folder | What's in it |
|---|---|
| [`insurance/`](insurance/) | Six reports on whether there is a real, evidenced problem in how premiums move. The angles are security/fraud, time, cost, data/reconciliation, structure/regulation, and existing solutions. |
| [`go-to-market/`](go-to-market/) | Six reports on how a tool would fit today's insurance workflows: who uses it, who buys it, how it gets in, and a skeptic's case against it. |
| [`sponsors/`](sponsors/) | Use cases for sponsor platforms: MongoDB, Coder, Archil. |
| [`implementation/`](implementation/) | **How to build it.** Start with [BUILD_PLAN.md](implementation/BUILD_PLAN.md). |
| [`prompts/`](prompts/) | The exact prompt each agent received, so the research can be repeated. |

---

## 1. Is there a real problem? Yes, and it sits with the middleman who holds the premium

**How the money moves:** a customer pays the premium to an agent, broker or MGA (managing general agent). That intermediary holds the money in a trust account (US) or client-money account (UK) before passing it on to the insurer. The law treats this money as held in trust. But the customer cannot see past their own payment. They find out the money never reached the insurer only when they get a cancellation notice or a claim is rejected.

### Verified facts

1. **Theft leaves customers uninsured without knowing. [verified]** The FCA (UK regulator) banned Martin Sarl, sole director of Perry Prowse (Insurance Consultants) Ltd, on 14 Aug 2024. Between Nov 2017 and Oct 2019 he used client-account money to pay his own and the firm's debts. The FCA said there was "not enough money to transfer the premiums" to insurers. "Some customers were left uninsured without their knowledge," and at least one claim was rejected. The final notice estimates he took "over £100,000 in excess of what was due to the firm by way of commission," including 132 transfers. [Press release](https://www.fca.org.uk/news/press-releases/fca-fines-bans-martin-sarl-dishonest-reckless-conduct) · [Final notice](https://www.fca.org.uk/publication/final-notices/martin-christopher-sarl-2024.pdf)
2. **Large brokers pay insurers late. [verified via reproduced orders]** India's insurance regulator, IRDAI, fined two brokers:
   - **Marsh India**, ₹1 crore (14 Oct 2024): 826 late payments to insurers from FY2018-21, 49 of them 180 or more days late.
   - **UIB Insurance Brokers**, ₹1 crore (19 Feb 2025): "in 53 cases ... the delay is ranging from 36 days to 1151 days." ₹1,62,70,784 was held past the due date.

   The rule is 15 days, unless the broker's contract with the insurer sets another deadline. [UIB order](https://taxguru.in/corporate-law/irdai-fines-uib-insurance-brokers-rs-1-crore-premium-remittance-delay.html) · [Marsh India order](https://taxguru.in/corporate-law/irdai-imposes-rs-1-crore-penalty-marsh-india-delayed-premium-remittance.html)
3. **Brokers earn real money holding premiums. [verified, Marsh McLennan 2024 10-K]** In 2024 Marsh McLennan earned "interest on fiduciary assets of $497 million," up from $120M in 2022. "Net uncollected premiums and claims and the related payables were $15.1 billion" at year-end 2024. It also held $11.3B of cash "in a fiduciary capacity." In other words, brokers have no financial reason to pass money on faster. [10-K](https://www.sec.gov/Archives/edgar/data/62709/000006270925000015/mmc-20241231.htm)
4. **The London market is slow, and its fix was dropped. [verified]**
   - The central processing operator's own guide says: "The processing of a premium can take weeks, even in the absence of a query being raised." [Velonetic Blueprint Two guide](https://www.velonetic.co.uk/sites/default/files/2024-04/Blueprint%20Two%20Interactive%20Guide%20second%20edition_PPS.pdf)
   - Lloyd's says its market systems produce "gross cash settlements of nearly a quarter of a trillion pounds annually." [Lloyd's H1 2025 report](https://www.lloyds.com/2025-Lloyds-Half-Year-Report)
   - In March 2026 Lloyd's "decided to transition away from Blueprint Two," its digital modernization program. [Lloyd's](https://www.lloyds.com/about-lloyds/blueprint-two)
5. **US agents stealing premiums and faking cover. [agent report, not re-checked; all from official sources]** California DOI cases of $450,000 and $195,000+. Texas DOI 2024 order over fictitious certificates. Florida DFS 2025 cases. An FBI case of $1.7M+ involving premium finance. See [`insurance/security.md`](insurance/security.md).
6. **NYDFS exam with $57M of unapplied cash. [unverified]** The source link returns a 404. Do not use this number.

### Where the evidence is weak

- **Cost:** no numbers specific to insurance.
- **Time in the US:** no published average for days from payer to insurer.
- **Overall size:** no regulator publishes total losses from premium theft or late payment. We know the problem exists and is serious when it happens, but not how big it is overall.

---

## 2. Where a tool would fit (go-to-market)

**The concept:** software over an intermediary's premium trust account. It tracks each premium from receipt to insurer and flags money held past the deadline, or paid out to the intermediary beyond the commission it earned. It keeps a tamper-proof log. An AI agent proposes payments, and a fixed-rule gateway approves, escalates or blocks each one.

### Where it does **not** fit

1. **As a standalone tool for retail agencies.** The agency management systems already do the basic job. Vertafore AMS360's "Statement of Premium Trust" calculates "the balance amount to be held in trust for the invoice" and how much to move between trust and operating accounts. [verified]
2. **On features alone.** Incumbents are adding AI. Vertafore ships a "Velocity AI Reconciliation Agent" that matches carrier commission statements to policies and flags differences. [verified] Applied is reported to sell "Applied Recon" inside Applied Epic. [unverified: site would not load]
3. **Sold to whoever holds the money.** Nobody buys a tool to watch themselves. The intermediary earns interest on the money and controls the bank data.
4. **Moving money on its own on day one.** The regulated firm stays liable for any shortfall. A wrongly blocked payment can mean a late remittance or a cancelled policy. Every report recommended starting read-only.

### Where it fits best: insurers watching their MGAs

| | |
|---|---|
| **Buyer** | An insurer that lets MGAs write policies for it (a "program" or "fronting" carrier). Budget: CFO or head of delegated authority. In London: Lloyd's managing agents watching their coverholders. |
| **Daily user** | The insurer's program accountant or delegated-authority analyst. |
| **Other side** | The MGA's controller, who supplies the data. |
| **Why they'd pay** | The insurer carries the loss and the regulator's scrutiny. It already has audit rights, monthly cash reports and bank-reconciliation requirements in its contracts with MGAs. |
| **How it gets in** | A clause in the contract between insurer and MGA: the MGA grants read-only access to its trust-account bank feed and premium reports. |
| **What it replaces** | Periodic audits by outside firms that sample transactions, replaced by continuous alerts for money held past the deadline, shortfalls and over-taken commission. |
| **First step** | A paid pilot on one program with one insurer. |

Context: the Vesttoo fraud (2023) made fronting carriers tighten counterparty checks. That case involved fake collateral, not stolen premiums. It is supporting context, not proof of demand.

### The other options

- **UK client-money rules (CASS 5).** This is a real compliance budget. A firm holding more than £30,000 of client money in a statutory trust must appoint an external auditor to report on how it handles client assets. [verified, FCA] But the space is crowded: Howden picked AutoRek for its insurance broker accounting reconciliation, and Aviva picked it as its "reconciliation and CASS tool." [verified]
- **Through other providers.** Outsourced agency accounting firms, Vertafore Orange Partner Program, Applied's partner ecosystem. Useful for distribution later, not as a starting point.
- **The skeptic's best surviving case:** the controller at a high-volume MGA or wholesale broker that bills agencies directly, using a read-only exception tool, sold through a carrier audit or accounting-services partner. See [`go-to-market/skeptic.md`](go-to-market/skeptic.md).

### Biggest open question

None of the reports found a budget set aside for this kind of monitoring. Every agent rated willingness to pay **low to medium**. The only real test is talking to buyers. If anyone at the hackathon works at an insurer, fronting carrier or MGA, ask them:

> "How do you find out today that an MGA is sitting on your premium?"

---

## 3. How this maps onto Ceiling

| Ceiling part (see main README) | Insurance version |
|---|---|
| Agent only proposes | The agent drafts payments to the insurer and chases late premiums. It never releases money itself. |
| Gateway, Agent Exposure Limit | Rules: remittance deadline (for example, 15 days or the contract term), commission cap, payee must be the insurer on the policy, trust balance must never go below what is owed. |
| Uneditable MongoDB log | The evidence trail an insurer or auditor reads instead of sampling transactions. |
| Outside watcher (Gemini) | Exception alerts: aging money, shortfalls, payments to the broker beyond its commission. |
| Demo attacks | A diverted premium, a fake request to change the insurer's bank details, a small amount skimmed from trust each month. |

Possible pitch line: **"Continuous oversight of the premium money insurers delegate to MGAs."**
