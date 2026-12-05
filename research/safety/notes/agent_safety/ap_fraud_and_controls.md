# Accounts-payable, BEC and invoice fraud: how big it is, and the finance controls that counter it (evidence for "Ceiling")

Notes current as of 5 Dec 2026. US figures come first and international ones are marked. "Verified" means I read the figure in the primary document. "Secondary" means it comes from a summary or press coverage.

## Q1. FBI IC3: BEC complaint counts, losses and cumulative BEC losses

### Takeaway
BEC is the **second-costliest cybercrime type** the FBI tracks. In 2025 there were **24,768 complaints** and **$3,046,598,558** in reported losses, behind only investment fraud. Losses rose 10% on 2024's $2.77B. The FBI's last cumulative figure (Sept 2024 PSA) is **$55.5B** in global exposed BEC losses over Oct 2013 to Dec 2023.

### Cited Findings
- **2025 IC3 report (published Apr 2026), verified from the PDF.** BEC had 24,768 complaints and $3,046,598,558 in losses. It ranked #2 by loss after Investment ($8,648,617,756) and ahead of Tech/Customer Support ($2,134,675,818). — [FBI IC3 2025 Internet Crime Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **Three-year BEC series from the same report, verified.**
  - Complaints: 24,768 (2025), 21,442 (2024), 21,489 (2023).
  - Losses: $3,046,598,558 (2025), $2,770,151,146 (2024), $2,946,830,270 (2023). — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **2025 totals for context, verified.** IC3 received 1,008,597 complaints with $20.877B in losses, up 26% on 2024. The average loss was $20,699. Cyber-enabled fraud made up 45% of complaints and 85% of losses ($17.697B). — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **AI-enabled BEC (2025), verified.** The report says: "Chat generators can quickly create official-sounding emails mimicking a company's CEO… Voice cloning can also be used to request wire payment." It adds that "businesses reported losses over $30 million to BEC scams involving AI." Across all crime types, more than 22,000 complaints mentioned AI, with adjusted losses above $893M. — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **BEC payment rails, 2025.** The report's "Top Reported Transaction Types" chart shows one rail at **86%** of BEC losses, followed by 7%, 3%, 2% and 2%. The legend lists Cryptocurrency, Wire Transfer/ACH, Debit/Credit Card and others, but the text extraction does not tie each percentage to a label. The 86% is very likely Wire Transfer/ACH. **Flag: check the chart visually before citing.** — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **Recovering funds (2025), verified.** The IC3 Recovery Asset Team ran the Financial Fraud Kill Chain on 3,900 incidents. Attempted theft was $1,163,919,846, and $679,013,183 was frozen, a 58% success rate. Historically most of these incidents were BEC. In 2025, tech support and account takeover cases rose. — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **Named 2025 BEC case, verified.** In April 2025 a city government office in Oregon reported a BEC loss of over $6M. A bank recall recovered the wire because the recipient account had already been flagged. — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **BEC against victims aged 60+, verified.** Complaints rose from 3,080 (2023) to 3,300 (2024) to 4,566 (2025). Losses were $382.4M, $385.0M and $568.0M. — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **Cumulative figure, verified from the PSA.** The FBI PSA I-091124-PSA (11 Sept 2024) reports **$55,499,915,582** in global exposed losses across 305,033 incidents, Oct 2013 to Dec 2023.
  - US victims: 158,436, with $20,089,561,364 exposed.
  - Non-US victims: 6,546, with $1,638,490,375 exposed.
  - US financial recipients (Jun 2016 to Dec 2023): $17,499,104,054.
  - Global exposed losses rose 9% from Dec 2022 to Dec 2023.
  - BEC has been reported in all 50 states and 186 countries. — [IC3 PSA 240911](https://www.ic3.gov/PSA/2024/PSA240911)
- **Earlier cumulative figure.** The June 2023 PSA was titled "Business Email Compromise: The $50 Billion Scam" (covering Oct 2013 to Dec 2022). — [IC3 PSA 230609](https://www.ic3.gov/PSA/2023/PSA230609)
- **Definition (2025 report).** BEC is a scam targeting those "regularly performing wire transfer payments," done by compromising email, phone numbers or "virtual meeting applications" to make unauthorized transfers. — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)

### Inferences
- The $55.5B cumulative figure measures *exposed* loss, which includes attempted losses. The annual $3.0B figure is *reported adjusted* loss. Keep the two labels separate on slides.
- Adding the 2024 and 2025 annual losses (~$5.8B) to the 2013–2023 cumulative suggests more than $60B globally by the end of 2025. **That number is my own extrapolation, not an FBI figure.** Mixing exposed and adjusted loss also makes it imprecise, so do not state it as an FBI number.
- IC3 says its figures undercount, because they cover only complaints filed with IC3.

### Gaps
- I found no FBI PSA after Sept 2024 with an updated cumulative BEC figure.

## Q2. AFP Payments Fraud and Control Survey (latest edition)

### Takeaway
In the **2026 AFP survey** (2025 data, published 14 Apr 2026), **76%** of US organisations had attempted or actual payments fraud and **74% experienced BEC**, up from 63%. Checks are the most-defrauded payment method. Wires and ACH credits are the main targets of BEC. In the 2025 edition, vendor impersonation was cited by **45%** of BEC-hit organisations, up 11 points.

### Cited Findings
- **2026 AFP survey (data year 2025).**
  - 76% of US organisations had attempted or actual payments fraud.
  - 74% experienced BEC.
  - Payment methods hit: checks 58%, ACH debits 30%, wire transfers 25%.
  - Only 17% use AI to fight payments fraud.
  - 48% of organisations under $1B revenue and 66% of those over $1B reported financial losses.
  - Sample: 465 treasury practitioners, surveyed Jan 2026. Published 14 Apr 2026. — [AFP press release, 2026](https://www.financialprofessionals.org/about/learn-more/press-releases/Details/over-75-percent-of-us-firms-experienced-payments-fraud-in-2025-while-ai-adoption-for-fraud-mitigation-lags)
- **Nacha on the 2026 AFP data.** BEC rose to 74% in 2025 from 63% in 2024. Spoofed emails reached 85% of organisations. More than half saw emails from lookalike domains that differed by a letter or two. Check fraud was reported by 58%, while 87% of organisations still use checks. — [Nacha, 13 May 2026](https://www.nacha.org/news/business-email-compromise-attempts-rose-sharply-2025-report-finds)
- **2025 AFP survey (data year 2024, published 15 Apr 2025, n = 521).**
  - 79% had attempted or actual payments fraud.
  - BEC was the #1 avenue at 63%.
  - Among BEC types:
    - Spoof emails: 79%.
    - **Vendor imposter fraud: 45%, up 11 points.**
    - Classic executive (CEO) impersonation: 49%, down from 57%.
    - Third-party impersonation: 63%.
  - Checks: 63% had attempted or actual check fraud.
  - Wire transfers as a BEC target: 63%, up from 39%.
  - ACH credits as a BEC target: 50%, up from 47%.
  - Only 22% recovered 75% or more of lost funds, down from 41%. — [AFP press release, 2025](https://www.financialprofessionals.org/about/learn-more/press-releases/Details/survey-79-percent-of-organizations-were-victims-of-attempted-or-actual-payments-fraud-activity-in-2024)
- **Conflicting secondary figure.** An AFP article elsewhere frames BEC as "70%" of respondents' top avenue. Prefer the 74% press-release figure. — [AFP article via search summary](https://www.financialprofessionals.org/training-resources/resources/articles/Details/fraud-is-moving-fast-treasury-needs-to-move-faster/)

### Inferences
- Three of the four demo attacks map to the top AFP fraud vectors: the poisoned invoice and bank-detail swap (vendor imposter, 45%), the CEO wire request (executive impersonation, 49%) and wire/ACH-credit targeting.

### Gaps
- I could not retrieve the 2026 survey's BEC breakdown by payment method or its vendor-impersonation share. The full report is for members only, and the Truist highlights PDF was too large to fetch. Use the 2025-edition figures for those and label them as 2024 data.

## Q3. Vendor bank-detail changes, invoice fraud and billing-scheme statistics

### Takeaway
Invoice and vendor fraud is the most common attack finance teams report. Trustpair's 2026 report puts invoice fraud at 58%, and 69% of US firms were targeted by vendor fraud in 2024. Most firms still check bank details manually, and only 32% validate vendor bank data continuously. In ACFE's occupational-fraud data, billing schemes are the most frequent scheme at about 21–22% of cases, with a median loss of about $100K (2024 edition).

### Cited Findings
- **Trustpair 2025 report (US, data year 2024, published Feb 2025).** 69% of companies were targeted by vendor fraud, up from 47%. Wire transfer fraud was 63%. Nearly 70% relied on manual callbacks or emails to validate bank accounts. — [Trustpair 2025 press release](https://trustpair.com/blog/fraud-report-2025-press-release/)
- **Trustpair 2026 report (published Jan 2026).**
  - 71% of US companies reported a rise in AI fraud attacks.
  - Invoice fraud was the most common attack, at 58% of organisations.
  - Only 32% validate vendor bank data continuously, and 13% do not validate at all.
  - 77% are confident their vendor bank data is accurate.
  - Use of automated validation rose only from 31% to 34%. — [BusinessWire / Trustpair, Jan 2026](https://www.businesswire.com/news/home/20260126508647/en/AI-Fraud-Outpaces-Human-Defenses-as-71-of-U.S.-Companies-Report-Rise-in-Attacks-Trustpair-Report-Finds)
  - *Caveat: Trustpair sells vendor-validation tools.*
- **ACFE Report to the Nations 2024 (1,921 cases).** Billing schemes were 22% of cases (tied for most common) with a $100,000 median loss. Check and payment tampering had a $155,000 median. *Secondary.* — [Mondaq summary of ACFE 2024](https://www.mondaq.com/canada/white-collar-crime-anticorruption-fraud/1486950/the-cost-of-occupational-fraud-from-the-2024-acfe-report); [Emburse summary](https://emburse.com/blog/finance-fraud-and-frustration-key-findings-from-the-acfe-2024-report)
- **ACFE Occupational Fraud 2026 (published 12 May 2026).**
  - 2,402 cases from 143 countries.
  - Organisations lose an estimated 5% of revenue to fraud each year.
  - Median loss per case $104,000; average $1,457,000.
  - 20% of cases exceeded $1M. — [Accounting Today](https://www.accountingtoday.com/news/organizations-lose-5-to-fraud-each-year); [ACFE RTTN page](https://www.acfe.com/report-to-the-nations)
  - Anti-fraud controls are "associated with LOWER FRAUD LOSSES and QUICKER FRAUD DETECTION." — [ACFE RTTN page](https://www.acfe.com/report-to-the-nations)
- **ACFE 2026 billing figures (unverified).** A search summary of the 2026 key findings gives billing schemes at 21% of cases with a ~$90,000 median, check and payment tampering at $114,000, and 43% of frauds detected by tips. **Flag: the PDF text was garbled and I could not confirm these.** — [ACFE 2026 PDF](https://www.acfe.com/en-us/-/media/files/acfe/pdfs/rttn/2026/2026-report-to-the-nations.pdf)
- **International: Australia.** A$166.8M was lost to payment-redirection (BEC) scams in 2025, up 9.3%. — [Eftsure Payment Fraud Index](https://www.eftsure.com/en-au/statistics/payment-fraud-index/)
- **International: Australia/NZ.** 29% of finance staff were unsure what to do when a vendor asks to change bank details (Eftsure survey; year unclear). — [Eftsure](https://www.eftsure.com/blog/industry-news/3-insights-from-cybercrime-report/)
- **International: UK (UK Finance Annual Fraud Report 2026, data year 2025).**
  - Total UK payment fraud losses were £1.28B, up 4%.
  - Invoice and mandate fraud fell 8% to £18.7M. About £14M of that hit business accounts, and only 38% was recovered.
  - The broader "malicious redirection" category (invoice/mandate plus CEO fraud) was £41.3M.
  - *Secondary, and the sources conflict; check against the [UK Finance PDF](https://www.ukfinance.org.uk/system/files/2026-06/UK%20Finance%20Fraud%20Report%202026.pdf).* — [FinTech Futures](https://www.fintechfutures.com/financial-crime-fraud-prevention/uk-payment-fraud-losses-topped-1-28bn-in-2025-new-uk-finance-report-finds); [Today's Conveyancer](https://todaysconveyancer.co.uk/redirected-invoice-scams-fraud-remains-national-security-threat/)

### Inferences
- ACFE billing schemes are *insider* fraud, such as fake vendors or inflated invoices. BEC and vendor-impersonation fraud is *external*. Ceiling's gateway addresses both, but pitch slides should not merge the two statistics.
- Trustpair's figure of about 70% relying on manual callbacks or email supports an automated, deterministic bank-change check. Note that a callback is only as good as the number it dials (see Q6).

### Gaps
- I did not find Medius-specific statistics.
- I did not find a primary Eftsure US figure for the "% receiving bank-detail change requests."

## Q4. Split or structured payments kept under approval limits

### Takeaway
Auditors treat splitting a purchase or payment into parts below an approval limit as a standard red flag. They detect it by grouping transactions by vendor or requester over a time window and testing the combined total against the limit, which is the same logic as Ceiling's split-payment defence. The Arup deepfake loss itself went out as **15 separate transfers**.

### Cited Findings
- **US Inspector General definition (2025).** A split purchase is "the intentional division of a purchase… each part below competitive bidding or upper management review limits, but combined over them." The red flags it lists include sequential orders or invoices from the same requester just under a limit. It recommends a written policy that prohibits splitting and sets penalties. — [PBGC OIG Tips & Trends 2025-0002, Splitting Purchases](https://pbc.gov/oig/docs/advisories/Tips_and_Trends-2025-0002-Splitting_Purchases.pdf)
- **IACRC procurement-fraud guide.** It calls amounts clustered just under a threshold (e.g. several $49,000 awards against a $50,000 limit) a "strong indicator" of split purchases or corruption. Its detection step is to "list purchases by date, amount and supplier and examine for indications of split purchases." — [IACRC Guide, multiple awards just under thresholds](https://guide.iacrc.org/detection/red-flags-of-corruption-bid-rigging-and-other-schemes/red-flag-multiple-contract-awards-just-under-procurement-thresholds/); [IACRC, split purchases](https://guide.iacrc.org/proof/most-common-schemes/potential-scheme-split-purchases/)
- **DoD IG purchase-card fraud scenarios.** These list split purchases to avoid single-purchase limits as a standard scheme. — [DoD OIG Purchase Cards](https://www.dodig.mil/Portals/48/Documents/Components/PO/APO/Fraud-Resources/GenFraudScenarios/PurchaseCards.pdf)
- **Deloitte SAP GRC "red flag" analytics.** The brochure covers this class of analytics, including split POs or payments. *Not read in full.* — [Deloitte SEA red-flag brochure](https://www2.deloitte.com/content/dam/Deloitte/sg/Documents/risk/sea-risk-sap-governance-risk-compliance-red-flag-brochure.pdf)
- **Arup (Jan 2024).** The employee made 15 transfers totalling HK$200M (~US$25.6M) to five accounts. — [CFO Dive](https://www.cfodive.com/news/scammers-siphon-25m-from-engineering-firm-arup-via-ai-deepfake-cfo/716501/); [SCMP](https://scmp.com/news/hong-kong/law-and-crime/article/3263151/uk-multinational-arup-confirmed-victim-hk200-million-deepfake-scam-used-digital-version-cfo-dupe)
- **Account takeover at scale (IC3 2025).** These incidents "can contain upwards of 50 or more transactions to different recipient accounts at multiple banks happening simultaneously via ACH." — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)

### Inferences
- Ceiling's rule could be: sum payments by payee, payee bank account and initiator over a rolling window (e.g. 24h or 7d), and apply the approval tier to that running total, not to each item. This mirrors the audit tests above, done before payment instead of after.
- The "five accounts" in the Arup case shows splitting can spread across several payees. Grouping by request source (the same instruction thread) as well as by payee is worth considering.

### Gaps
- I found no ACFE primary text naming "split payments" as a red flag. The ACFE fraud-tree materials probably cover it, but I could not confirm this.

## Q5. Deepfake and AI-enabled CEO/CFO fraud cases

### Takeaway
The flagship case is Arup, Hong Kong, early 2024: **US$25.6M** lost through a deepfake video call with a fake CFO. In March 2025 a Singapore finance director wired **US$499K** after a deepfake Zoom call with "executives." The FBI counted more than $30M in AI-involved BEC losses in 2025.

### Cited Findings
- **Arup (Jan 2024).** A Hong Kong finance employee joined a video call with deepfaked "CFO" and colleagues after a message about a "confidential transaction." The employee authorised 15 transfers totalling ~US$25.6M (HK$200M). Arup confirmed fake voices and images were used. — [CFO Dive](https://www.cfodive.com/news/scammers-siphon-25m-from-engineering-firm-arup-via-ai-deepfake-cfo/716501/); [Fortune, 17 May 2024](https://fortune.com/europe/2024/05/17/arup-deepfake-fraud-scam-victim-hong-kong-25-million-cfo/); [WEF interview with Arup CIO](https://www.weforum.org/stories/2025/02/deepfake-ai-cybercrime-arup)
- **Singapore (Mar 2025; police release 7 Apr 2025).**
  - The finance director of a multinational was first contacted on WhatsApp by a fake "CFO."
  - He then joined a Zoom call with deepfaked executives, including the CEO, and transferred US$499,000 (~S$670,000).
  - He realised it was a scam when asked for another US$1.4M.
  - Singapore and Hong Kong police recovered the funds. — [Singapore Police Force](https://www.police.gov.sg/media-hub/news/2025/04/20250407_singapore_and_hong_kong_police_force_recover_over_$670000_in_a_scam); [Mothership](https://mothership.sg/2025/04/finance-director-scammed-deepfake/)
- **Singapore (reported May 2026).** A victim lost S$4.9M in a deepfake Zoom call impersonating Prime Minister Lawrence Wong. This was not a corporate AP case. — [SCMP](https://www.scmp.com/news/asia/southeast-asia/article/3353868/how-victim-lost-us38-million-singapore-deepfake-zoom-scam-impersonating-pm-wong); [Malay Mail, 17 May 2026](https://www.malaymail.com/amp/news/singapore/2026/05/17/singapore-police-detail-how-ai-deepfake-zoom-call-mimicking-pm-lawrence-wong-was-exposed-video/220263)
- **FBI 2025.** More than $30M in BEC losses involved AI. Across all crime types, AI-related complaints had more than $893M in adjusted losses. — [IC3 2025 report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **AFP 2025.** Classic executive-impersonation BEC was 49% of BEC-hit organisations. — [AFP 2025](https://www.financialprofessionals.org/about/learn-more/press-releases/Details/survey-79-percent-of-organizations-were-victims-of-attempted-or-actual-payments-fraud-activity-in-2024)

### Inferences
- In both deepfake cases a human approver was convinced. This supports Ceiling's design: the gateway enforces policy (new payee, urgent, off-cycle, high value → block or escalate) whatever the requester's apparent identity, and the LLM's judgment is not the control.

### Gaps
- I found no verified US corporate deepfake-wire case from 2025–26 with a named victim.

## Q6. Standard AP internal controls (COSO, SOX, AFP/FBI guidance) and how they map to an AI agent

### Takeaway
The controls Ceiling encodes are all established finance practice: **segregation of duties, tiered approvals and delegation of authority, dual authorisation, vendor-master change control, and out-of-band callback verification.** COSO Principle 10 calls for segregating incompatible duties. In Feb 2026 COSO published guidance applying its framework to generative AI. PwC warns that agentic AI can create SoD conflicts "in the orchestration layer," and says that layer belongs in ITGC and SOX scope.

### Cited Findings
- **COSO 2013, Principle 10 (Control Activities).** "Management segregates incompatible duties, and where such segregation is not practical management selects and develops alternative control activities." Control activities include "authorizations and approvals, verifications, reconciliations." — [Univ. of Arizona summary of COSO](https://finance.arizona.edu/internal-control/components/control-activities); [Deloitte, COSO control activities](https://www.deloitte.com/ng/en/services/audit/perspectives/coso-control-activities.html)
- **SoD example.** "One person could be made to input transactions while another person would have the duty of authorizing the transaction." — [Deloitte](https://www.deloitte.com/ng/en/services/audit/perspectives/coso-control-activities.html)
- **COSO, "Achieving Effective Internal Control Over Generative AI" (released 23 Feb 2026).**
  - It maps generative-AI risks and controls to COSO's 17 principles.
  - It sets a six-step roadmap: govern, inventory, assess, design, implement, monitor.
  - It includes audit-ready control mapping and minimum control expectations, and is ICFR-oriented.
  - *Secondary summaries; primary at coso.org/generative-ai.* — [Deloitte DART Heads Up 2026](https://dart.deloitte.com/USDART/home/publications/deloitte/heads-up/2026/coso-internal-controls-generative-ai); [IIA Internal Auditor, Mar 2026](https://internalauditor.theiia.org/en/articles/2026/march/coso-issues-genai-guidance/); [KPMG](https://kpmg.com/kpmg-us/content/dam/kpmg/frv/pdf/2026/coso-releases-gen-ai-roadmap.pdf); [EY](https://www.ey.com/en_us/cro-risk/coso-2026-and-the-shift-in-ai-governance)
- **PwC (agentic AI).** An SoD conflict went unflagged because it "didn't exist within any single system" and instead sat in the orchestration layer between platforms. PwC recommends evaluating SoD across the full transaction chain and bringing orchestration into ITGC and SOX scope. *Secondary: the page returned 403 and the quote comes from a search summary.* — [PwC](https://www.pwc.com/us/en/services/consulting/cybersecurity-data-tech-risk/library/agentic-ai-controls-across-platforms.html)
- **Practitioner and consultancy guidance on agents.**
  - The ability to execute a transaction should not confer authority to approve it.
  - An invoice agent may draft payables but not approve payments or change vendor bank details.
  - Agents that can execute processes are "privileged users" for audit purposes.
  - Uniqus (Sep 2026, not Big Four) recommends clear agent authority limits and a source-to-approval trail for every agent entry.
  - *Lower-authority sources.* — [PYMNTS](https://www.pymnts.com/?p=4281234); [Savant Labs](https://savantlabs.io/?p=18178); [Uniqus PDF](https://uniqus.com/wp-content/uploads/2026/09/Controlling-the-Agentic-Finance-Function.pdf)
- **FBI: out-of-band verification.**
  - 2024 PSA: "Verify… account or payment changes through a secondary channel and/or two-factor authentication." — [IC3 PSA 240911](https://www.ic3.gov/PSA/2024/PSA240911)
  - 2015 PSA: verify vendor payment-location changes with "a secondary sign-off by company personnel," which is dual authorisation. — [IC3 PSA 150827](https://ic3.gov/PSA/2015/PSA150827_1.pdf)
- **NCUA (regulator).** Verify all payment changes in person or via a known telephone number. — [NCUA letter](https://ncua.gov/regulation-supervision/letters-credit-unions-other-guidance/business-email-compromise-through-exploitation-cloud-based-email-services)
- **JPMorgan "When callbacks go wrong."** A finance manager who called the number in the email reached the fraudster. Callbacks must use a number already on record, and should reach the person accountable for the change. — [JPMorgan](https://www.jpmorgan.com/insights/cybersecurity/business-email-compromise/when-callbacks-go-wrong)
- **Bank-detail-change template.** "Never use any contact details supplied with the change." — [Bitdefender template](https://www.bitdefender.com/en-gb/blog/hotforsecurity/vendor-bank-detail-verification-template)
- **Nacha BEC Action Plan.** A payments-industry guide to BEC controls. *Not read in full.* — [Nacha PDF, Jul 2024](https://www.nacha.org/system/files/2024-07/Business%20Email%20Compromise%20Action%20Plan.pdf)

### Inferences (control mapping for Ceiling; my synthesis, not a published mapping)

| Finance control | Recognised source | Ceiling equivalent |
|---|---|---|
| Segregation of duties (prepare ≠ approve ≠ release) | COSO Principle 10 | The LLM agent can only *propose*; the deterministic gateway *decides*; a human *approves* the medium tier. The agent cannot approve its own output. |
| Approval thresholds / delegation-of-authority matrix | COSO control activities ("authorizations and approvals") | Low / medium / high risk tiers become auto-approve / human approval / block. |
| Dual authorisation / secondary sign-off | FBI PSA 2015 | The medium tier needs a human second sign-off. |
| Vendor master change control + out-of-band callback | FBI PSA 2024; NCUA; JPMorgan | Any new or changed bank account from an invoice or email is high risk until verified through a channel already on file, never the contact details in the request. |
| Split-purchase analytics | PBGC OIG 2025; IACRC | Rolling aggregation by payee, account and initiator before tiering. |
| Audit trail / monitoring | COSO GenAI 2026 (monitor step); Uniqus | Every gateway decision is logged with the rule that fired. |

- **SOX 404 relevance (general knowledge, not sourced in this search).** SOX 404 requires management and, for accelerated filers, the auditor to assess internal control over financial reporting (ICFR). Most US public companies use COSO 2013 as the framework. An AI agent that initiates payments therefore falls into ICFR scope, which is consistent with PwC's ITGC/SOX point and KPMG's description of the COSO GenAI guidance as ICFR-oriented.

### Gaps
- **Positive pay.** I did not retrieve a source in this pass. It is a bank service that matches presented checks or ACH debits against an issued file. It is relevant to check fraud (58% of organisations in 2025, per AFP) but not to Ceiling's push-payment scope.
- **Primary texts not read.** I could not fetch the primary COSO 2013 or COSO GenAI text, so the quotes are via Deloitte, the University of Arizona and the IIA.
- **Other Big Four.** I found no Deloitte, EY or KPMG guidance that specifically applies SoD or approval limits to *AI agents*. Only PwC's agentic-controls page, now blocked, addresses it directly.
