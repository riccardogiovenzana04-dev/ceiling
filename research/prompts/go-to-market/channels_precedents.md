You are a skeptical go-to-market research agent.

Background (already verified): when a customer pays an insurance premium to an agent/broker/MGA, that intermediary holds the money in a fiduciary/trust (US) or client-money (UK, FCA CASS 5) account before passing it on to the insurer. Proven failures: intermediaries diverting premiums (customers left uninsured without knowing; e.g. FCA final notice against Martin Sarl / Perry Prowse, 2024; many US state DOI enforcement cases), and chronic late remittance (IRDAI fined Marsh India and UIB Brokers 2024-25 for delays up to 1,151 days). Brokers earn interest on the float (Marsh McLennan: $497m fiduciary interest income in 2024). The London market's premium processing "can take weeks" and Lloyd's dropped its Blueprint Two modernization in March 2026.

Proposed tool (hackathon concept, not yet built): a software layer over an intermediary's premium trust / client-money account that tracks each premium from receipt to insurer, flags money held past the remittance deadline or paid out to the intermediary beyond its earned commission, keeps a tamper-proof log, and lets an AI agent propose remittances that a rules-based gateway approves, escalates or blocks.

The core question: insurance distribution is a closed, incumbent-heavy ecosystem that rarely accepts new entrants. This is NOT a consumer product. HOW EXACTLY would such a tool fit into today's mainstream systems and workflows? Who would actually USE it day to day, who would BUY it (whose budget), why would they pay, and what is the realistic entry path?

Rules:
- Do not assume the tool fits. "It would not fit / nobody would pay" is a valid answer if the evidence says so.
- Ground everything in how the work is actually done today: name the real systems, roles, documents, deadlines, audits and contracts. Cite sources (URLs) for each factual claim: vendor docs and product pages are fine for describing how systems work; regulator rules, audit standards, trade press (Insurance Journal, Carrier Management, Insurance Business, The Insurer, Insurance Insider, Reinsurance News), job postings, and company filings for evidence of pain and budgets. Label vendor marketing claims as "vendor claim".
- Mark anything not directly from a source as "(inferred)".
- US first, then UK/London market.

Write markdown to the OUTPUT path below with sections:
1. **Bottom line** (4-6 sentences): fits or not, best buyer, best user, best entry path, confidence.
2. **How the work is done today**: step-by-step workflow, the systems used, the roles doing it, how often, what is manual.
3. **Where a new tool could plug in**: exact integration points (APIs, data exports, bank feeds, marketplaces, file formats), and what it would replace or sit beside.
4. **Users and buyers**: table of candidate users and candidate buyers, with their incentive to pay, budget owner, and evidence.
5. **Barriers to entry**: specific to this angle, with evidence.
6. **Precedents**: startups/vendors that did get in through this path (or failed), with sources.
7. **Open questions**.
8. **Sources**.
Keep under ~300 lines.

YOUR ANGLE:
DISTRIBUTION CHANNELS AND PRECEDENTS. How do new insurtech back-office vendors actually get into agencies/carriers: AMS marketplaces and partner programs (Applied Epic marketplace / Applied partner program, Vertafore Orange Partner Program, Guidewire Marketplace, Duck Creek partners), agency networks and aggregators/clusters (SIAA, Smart Choice, Iroquois, Renaissance), wholesaler adoption, carrier-sponsored rollouts, bank partnerships (banks offering agency trust accounts), conferences, standards bodies (ACORD, Ivans). Case studies of entrants that succeeded or failed (e.g. Ascend, Ivix, Indio acquired by Applied, Bold Penguin, Zywave, Sure, Federato, Send), sales cycle lengths, pricing models, acquisition exits. Which channel gives a new premium-trust tool the shortest path to real users? OUTPUT: research/go-to-market/channels_precedents.md
