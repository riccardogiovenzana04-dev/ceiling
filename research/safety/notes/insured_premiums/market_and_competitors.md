# Market and competitors: insurance premium payments, payment security and AI agents in commercial insurance (as of 5 Dec 2026, US focus)

Method note: about 25 web searches and fetches, run on 5 Dec 2026. Many findings come from search-result snippets and vendor press releases rather than full primary documents. Vendor claims are marked as such. Analyst-firm market sizes are estimates and conflict with each other. Where I relied on a snippet and not a full page, the finding says so.

## 1. Insurance payment platforms: does any of them verify payees, prevent fraud or track remittance for the insured?

### Takeaway
The insurance payments stack is crowded on the **collection and payables side**: carrier billing (One Inc, Paymentus), agency and MGA collection and payables (ePayPolicy, Ascend, InsurePay, Applied Epic Payments) and premium finance (IPFS, First Insurance Funding, AFCO, Honor Capital). Their fraud controls protect the **merchant (carrier or agency)**. Typical controls are card BIN blocking, velocity checks, tokenization and verified networks among insurance companies. I found **no product that, on the insured's side, verifies that the payee or bank account on a broker or MGA premium invoice is legitimate, or confirms that the premium actually reached the carrier.** The closest analogue is ePayPolicy's "Network Payables": a pre-verified payee network, but only between carriers, MGAs and agencies, with insureds not mentioned.

### Cited Findings
**Ascend (agency and broker payments plus finance operations; now merging with a premium finance company)**
- Ascend and Honor Capital announced a definitive merger agreement around 14–19 May 2026. They describe the result as "the insurance industry's first fully vertically integrated financial operations platform". The deal was subject to regulatory approvals and closing conditions, and Honor Capital continues as the financing provider. — [FinTech Global, 19 May 2026](https://fintech.global/2026/05/19/ascend-and-honor-capital-create-integrated-insurance-finance-platform/); [Honor Capital blog](https://www.honor.capital/blog/honor-capital-ascend-merger)
- Closing status conflicts. CB Insights lists the merger as completed in May 2026. The announcement coverage says it was still subject to approvals. — [CB Insights](https://www.cbinsights.com/company/ascend-2) vs [InsurTech Insights](https://www.insurtechinsights.com/news/ascend-and-honor-capital-merge-to-create-integrated-insurance-finance-platform/3427/)
- Ascend claims more than 4,000 insurance businesses on its platform, including more than half of the 50 largest US brokers (vendor claim). Its products: cash application, direct bill commission processing, carrier payables, client invoicing, reconciliation, month-end close and premium financing. It describes itself as "AMS-agnostic". The merger article does **not** mention fraud prevention, payee verification or AI agents (only "AI-powered accounting automation"). — [FinTech Global](https://fintech.global/2026/05/19/ascend-and-honor-capital-create-integrated-insurance-finance-platform/)
- Honor Capital is described as the 4th-largest US premium finance company, licensed in all 50 states. In 2024 it bought about $700M of premium finance loans from Pathward, which doubled its loans under management. — search snippets from [Dealroom](https://dealroom.co/news/132649-ascend-and-honor-capital-merge-to-build-insurance-finops-platform/) and [SFNet/Winston & Strawn](https://www.sfnet.com/home/chapters/canada/news-detail/2024/11/04/winston-strawn-represents-honor-capital-holdings-in-acquisition-of-the-premium-finance-business-of-pathward-n.a)
- Ascend's AI products:
  - Smart Inbox (April 2025): reads and categorizes incoming documents.
  - Cash Application (November 2025): targets unapplied cash.
  - "Cora, an AI coworker", starting with commissions reconciliation. Launch date not confirmed.
  - Partnerships: CAA network (March 2026) and Keystone (November 2026).
  - Sources: [Coverager (Cora)](https://coverager.com/ascend-introduces-cora-an-ai-coworker-designed-to-enhance-automation-starting-with-commissions-reconciliation/); [IIR (Smart Inbox)](https://iireporter.com/ascend-launches-ai-smart-inbox-for-insurance-agencies/); [IIR (Cash Application)](https://iireporter.com/ascend-launches-cash-application-tool-to-address-unapplied-cash-balances/); [Insurance Journal newswire, 19 Nov 2026](https://www.insurancejournal.com/services/newswire/2026/11/19/893070.htm)
- Vertafore has an Ascend partner page, which suggests an integration or partnership with Vertafore. — [vertafore.com/ascend](https://www.vertafore.com/ascend)

**ePayPolicy: NOT acquired by Ascend**
- On 5 Aug 2025 ePayPolicy announced a "strategic investment" from LLR Partners, which joins Serent Capital (an investor since 2020). One aggregator headline says "LLR Partners to acquire ePayPolicy", so the deal structure is ambiguous. I found no Ascend acquisition. — [Business Wire, 5 Aug 2025](https://www.businesswire.com/news/home/20250805501663/en/ePayPolicy-Secures-Strategic-Investment-from-LLR-Partners); [MergerLinks](https://app.mergerlinks.com/transactions/2025-08-05-epaypolicy)
- CB Insights lists ePayPolicy as a top Ascend competitor. — [CB Insights](https://www.cbinsights.com/compare/ascend-2-vs-epaypolicy)
- **Network Payables (9 Jul 2025, vendor-sponsored release):** carriers, MGAs and agencies send and receive commissions and vendor payments by ACH or check to "pre-verified" partners on ePayPolicy's network. ePayPolicy "handles the complexity of verification", but the release does not describe the method. Payers no longer need to collect or store banking details. The network has "thousands" of insurance organizations, and the release cites 7,500+ customers overall. **Insureds are not mentioned as payers.** — [Insurance Journal newswire, 9 Jul 2025](https://www.insurancejournal.com/services/newswire/2025/07/09/830852.htm)
- Finys (a core insurance system vendor) partnered with ePayPolicy in January 2026. Another profile claims "10,000+ active insurance customers" as of August 2025, which conflicts with the 7,500+ figure. — [IIR](https://iireporter.com/finys-integrates-epaypolicy-digital-payments-into-core-insurance-suite/); [fintech.global, Aug 2025](https://fintech.global/2025/08/15/epaypolicy-bags-new-funding-to-speed-up-insurance-payments/)

**One Inc (carrier payments platform)**
- One Inc says it embeds fraud controls "from premium collections to claims and vendor disbursements", including BIN blocking and velocity controls evaluated in real time. These are merchant-side and card-centric controls. — [One Inc fraud page](https://www.oneinc.com/why-one-inc/fraud-prevention-test); [One Inc blog](https://www.oneinc.com/resources/blog/fighting-payment-fraud-key-trends-and-strategies-for-insurers)
- CB Insights lists One Inc's competitors as ePayPolicy, Sureti and Verituity. Verituity is a verified-payout (disbursement) player. — [CB Insights](https://www.cbinsights.com/compare/one-inc-1-vs-verituity)

**Paymentus (NYSE: PAY)**
- Paymentus is an electronic billing and payments provider for insurers, including commercial lines carriers, MGAs and workers' comp carriers. A vendor page says it processed about 600M transactions in 2024. It announced a Duck Creek partnership in July 2026. I found no insured-side payee verification. — [Paymentus insurance](https://www.paymentus.com/insurance/); [Duck Creek partnership PDF](https://www.duckcreek.com/wp-content/uploads/2026/07/Paymentus-Duck-Creek-Partnership_0726.pdf)

**InsurePay**
- InsurePay handles carrier premium collections, claims payouts and commissions. Its agency-to-carrier reconciliation lets the agency approve payables and move funds from the agency bank account to the carrier. It also offers pay-as-you-go workers' comp and BOP premiums based on payroll. No payee-fraud controls were found. — search snippets ([G2](https://www.g2.com/sellers/insurepay), [Capterra](https://www.capterra.com/p/10007426/Insurepay/))

**Applied Systems and Vertafore (agency management system billing)**
- Applied Pay, now called Applied Epic Payments, sends agency-bill and direct-bill invoices from the AMS to payers through a pay link. The vendor says data is tokenized to PCI Level 1 and NACHA standards, "reducing agency liability and fraud exposure". This protects the agency as merchant, not the payer. — [Applied Pay](https://www1.appliedsystems.com/en-us/solutions/for-agents/digital-payments/applied-pay)
- Vertafore's built-in online ACH bill payment caps a single payment at $20,000. That is far below the $300K–$5M premiums in the target segment. — [Vertafore help (AgencyEdge)](https://help.vertafore.com/agencyedge/content/administration/billing_management/make_an_online_payment.htm)
- An Applied executive said: "Agencies are losing money on payment fraud all the time within trucking." The article adds that fraud liability sits with the merchant, meaning the agency. — [Insurance Business](https://www.insurancebusinessmag.com/us/news/technology/the-check-fraud-pattern-costing-agencies-money-every-week-592668.aspx)

**Premium finance (IPFS, First Insurance Funding, AFCO, Honor)**
- IPFS: more than 850,000 loans in North America in 2025, totaling more than $17B financed in the US (company claim). In 2021 it reported about 700,000 loans and nearly $12B. — [IPFS About](https://www.ipfs.com/about)
- First Insurance Funding (Wintrust) is credited with more than $16B in annual loan volume, but the only source is an analyst profile, not the company. — [Credence Research](https://www.credenceresearch.com/report/premium-finance-market)
- AFCO (Truist Insurance Holdings) is listed as a key player, but I found no volume figure. — [GMI](https://gminsights.com/industry-analysis/premium-finance-market/market-share)

**The fraud problem these platforms do not address (insured-side redirection and premium diversion)**
- In a CFC cyber claims case study, a phished broker email account sent a client fake payment instructions. The client paid the fraudster, and because the funds were unrecoverable, **the client still owed the premium**. — [CFC case study](https://www.cfc.com/en-us/resources/case-studies/cyber-claims-case-study-poached-payment)
- Premium diversion by agents and brokers recurs in US enforcement actions in 2025–26 (from search snippets):
  - CA broker arraigned in February 2026 for about $105.8K in unremitted premiums ([Insurance Journal](https://www.insurancejournal.com/news/west/2026/02/26/859657.htm); [OC DA](https://ocdistrictattorney.gov/wp-content/uploads/2026/02/Andre-De-Gazon-2.25.2026.pdf)).
  - GA agent in May 2026 kept workers' comp premiums and issued fake COIs ([Insurance Journal](https://amp.insurancejournal.com/news/southeast/2026/05/15/870064.htm)).
  - MA BL Insurance Brokerage owners sentenced in July 2026 over a $962K premium diversion ([Agency Checklists](https://agencychecklists.com/2026/07/27/bl-insurance-sentencing-962k-premium-diversion-82942/)).
  - Delaware agent sentenced to 3 years ([Insurance Business](https://www.insurancebusinessmag.com/us/news/breaking-news/delaware-agent-gets-three-years-for-siphoning-client-money-meant-for-premiums-591197.aspx)).
  - CO broker indicted for about $97K ([InsuranceNewsNet](https://insurancenewsnet.com/oarticle/statewide-grand-jury-indicts-insurance-broker-for-fraud-and-theft)).
  - Common pattern: the client pays the agent, the agent doesn't forward the money, and the client finds out at cancellation or claim denial.
- FBI IC3 2025 report (released 6 Apr 2026): business email compromise (BEC) losses were $3.046B, the #2 category. Total reported losses were $20.9B, up 26% from 2024. Most BEC losses came through wire transfers. — [SecurityWeek](https://securityweek.com/fbi-cybercrime-losses-neared-21-billion-in-2025); [ABA Banking Journal](https://bankingjournal.aba.com/2026/04/fbi-cybercrime-losses-increased-26-in-2025/)

### Inferences
- All major platforms are **sell-side tools**. They are chosen and controlled by the carrier, MGA, agency or premium finance company, and they optimize collection, reconciliation and the merchant's own fraud exposure. None of them stands **between the insured's treasury and the invoice** and asks: "Is this payee, account and amount actually what our policy and binder say, and did the carrier receive it?"
- ePayPolicy's verified network and Ascend plus Honor show the incumbents are moving toward **owning the full premium money flow**, including financing. A future "verified premium remittance" feature from either is plausible. Ceiling should expect them to answer "we already verify our network".
- The $20K Vertafore ACH cap and the pay-link model suggest large commercial premiums still often move by wire or check from the owner's AP. That is exactly the channel BEC targets. This is an inference, not confirmed for the CRE segment.

### Gaps
- Primary documentation on how ePayPolicy "pre-verifies" network partners, and whether insureds can see verification status.
- Whether Ascend or Honor exposes any payer-facing confirmation that funds reached the carrier (e.g. a remittance receipt). Not found.
- InsurePay and Paymentus fraud-control specifics. Not found.
- I did not research Bold Penguin in this pass. From general knowledge it is a commercial quoting exchange, not a payments player; unverified here.
- AFCO and Truist volume. Total US premium finance volume from a non-vendor source.

## 2. AI agents in commercial insurance brokerage and operations (2025–2026): do any pay or move money, and how is that controlled?

### Takeaway
AI agents are being deployed widely, but in **underwriting, submission intake, document processing and reconciliation**, not in executing premium payments. Large brokers (e.g. Marsh) run agents "with humans in the loop". Startups (Sixfold, Kalepa, Federato) sell to carriers and MGAs on the underwriting side. Agent-executed payment is emerging only at the edges:
- Ra Pay AI: one reinsurer payment (June 2026).
- Buddy: MCP-based quote, bind and pay for policies (consumer and SMB-type distribution).

None of these describe a deterministic payee-verification gateway.

### Cited Findings
- **Marsh:** its COO describes agentic deployments with humans in the loop, and "hundreds of thousands" of agent-handled transactions. In July 2026 SS&C said Marsh would use Blue Prism to scale agentic automation. — [Insurance Business](https://www.insurancebusinessmag.com/us/news/technology/inside-marshs-ai-build-one-million-prompts-a-week-and-agents-586696.aspx)
- **Broker stocks and AI fear:** in February 2026 broker stocks fell after AI insurance apps launched inside ChatGPT (WTW about 12%, Aon 9.3%, Gallagher 9.9%, per one outlet; figures vary by source). Barclays later called the fears overdone and upgraded Gallagher and WTW. — [Insurance Thought Leadership](https://www.insurancethoughtleadership.com/agent-broker/ai-threat-insurance-brokers); [AOL/Barclays](https://www.aol.com/ai-disruption-fears-overdone-says-134732324.html)
- **Gallagher, WTW, Aon:** the search surfaced only generic AI statements, e.g. Gallagher moving toward "end-to-end orchestration" and WTW's Neptune for catastrophe modelling. I found no agent deployments that move money. — [Insurtech Digital](https://insurtechdigital.com/top10/top-10-digital-brokers); [Business Insurance (WTW)](https://www.businessinsurance.com/?p=825950)
- William Blair published a 2026 deep dive on broker efficiency and AI (title only seen). — [William Blair PDF](https://www.williamblair.com/-/media/downloads/eqr/2026/williamblair-insurance-distribution_deep-dive-on-broker-efficiency-and-ai.pdf)
- **Sixfold:**
  - $30M Series B (January 2026) to build an "AI Underwriter" with autonomous agents.
  - Launched it for P&C in June 2026, then extended it to life and health in September 2026.
  - Claims more than 1M processed submissions across 40+ lines.
  - Underwriting only; no money movement.
  - Sources: [FinTech Global, 30 Jan 2026](https://fintech.global/2026/01/30/insurtech-firm-sixfold-secures-30m-to-advance-ai-underwriting/); [FinTech Global, 17 Jun 2026](https://fintech.global/2026/06/17/sixfold-launches-ai-underwriter-for-pc-insurers/)
- **Kalepa:** $75M Series B at a reported $470M valuation, date unconfirmed (possibly November 2026). AI for underwriting, pricing and portfolio management. Customers include W.R. Berkley, Bowhead and AmRisc. — [Dealroom](https://dealroom.co/news/169972-kalepa-raises-75m-series-b-to-automate-insurance-underwriting/)
- **Federato:** $100M Series D in November 2025 (per CB Insights). Underwriting and risk platform. — [CB Insights](https://www.cbinsights.com/compare/federato-vs-sixfold-ai)
- **Ra Pay AI:** "CLI-native" agent payments. Press release dated 4 June 2026 claims "the first CLI AI agent payment" for a regulated (re)insurer, Tabit Insurance.
  - It says human-in-the-loop authorization applies to all payments and mentions "integrated compliance controls" without detail.
  - **No payee verification is described.** The amount and purpose were not disclosed.
  - It names premium collection, claims payouts and broker commissions as target use cases.
  - Source: [National Law Review press release](https://natlawreview.com/press-releases/ra-pay-ai-powers-first-cli-ai-agent-payment-insurance-and-reinsurance)
- **Agents buying coverage:**
  - The Zebra opened its pricing engine to third-party AI agents on 10 November 2026.
  - Buddy announced in April 2026 that any MCP-compatible AI tool can quote, bind and **pay** for policies.
  - Source: [PYMNTS, 2026](https://www.pymnts.com/news/artificial-intelligence/2026/insurers-let-ai-agents-shop-for-coverage-on-their-own-terms/)

### Inferences
- The market has validated "AI agents in insurance ops" but has kept them **away from moving money**. Where agents do touch money (Ra Pay, Buddy), the controls described are human approval or nothing specific. A **deterministic, model-external payment gateway** checking payee, amount, policy and binder match is a differentiated control story. It also fits brokers' public "human in the loop" posture.
- The likely buyer objection is "my broker or AMS already handles payment". Ceiling's positioning should be **insured-side (owner treasury) controls**, not a replacement for broker payment rails.

### Gaps
- Nirvana, Pibit, Lumber, Indemn and Hyperexponential were not covered in this pass; the search returned nothing on them. From general knowledge these are underwriting, pricing or service AI players, not payment players; unverified here.
- No Aon- or Gallagher-specific agentic deployment details were found.
- Buddy's primary announcement was not reviewed, so its payment controls are unknown.

## 3. Payment fraud and vendor-verification players (Trustpair, Eftsure, Paymode-X, AvidXchange, Bottomline): do they cover insurance payees?

### Takeaway
Generic vendor-verification tools (bank-account ownership validation, change-of-details alerts, payment guarantees) would technically cover a CRE owner paying a broker. But they are horizontal accounts-payable tools. They have no insurance context: policy, binder, carrier-of-record, agency-bill vs direct-bill, premium finance payoff or remittance confirmation. Their insurance-vertical marketing targets **insurers' outbound payouts**, not insureds paying premiums.

### Cited Findings
- **Trustpair:** its insurance page targets insurers' third-party payouts and vendor fraud. It claims bank-account validation in 190 countries, with 85% of validations instant and the rest done within 48 hours (vendor claims). — [Trustpair insurance](https://trustpair.com/?p=21041); [Trustpair vs Eftsure](https://trustpair.com/eftsure-alternative/)
- **Eftsure:**
  - Verifies the vendor's account name, routing number, account number and TIN against bank records.
  - Flags mismatches before payment and guarantees payment losses up to $1M per customer for "green thumbs-up" payments (vendor claim).
  - Insurance-related deals are in Australia: icare (NSW workers' comp) and Moneytech for SMEs and brokers.
  - Sources: [Eftsure bank account validation](https://eftsure.com/use-case/bank-account-validation-software/); [Eftsure payment protection](https://www.eftsure.com/en-sg/payment-protection/); [icare](https://icare.nsw.gov.au/news-and-stories/icare-strengthens-payment-security-for-service-providers); [Moneytech partnership](https://www.eftsure.com/en-au/blog/company-news/moneytech-eftsure-sme-broker-payment-security/)
- **Verituity** (verified payouts) is listed as a One Inc competitor, so verified disbursement is already a category on the carrier side. — [CB Insights](https://www.cbinsights.com/compare/one-inc-1-vs-verituity)
- **Coverage disputes** over BEC and wire fraud are frequent and mixed: crime vs cyber vs social-engineering sublimits, and "false pretenses" exclusions. So an insured cannot assume it is covered for a misdirected premium. — [Troutman Pepper](https://www.troutman.com/insights/wtf-wire-transfer-fraud-coverage-disputes-continue/); [Insurance Business](https://www.insurancebusinessmag.com/us/news/claims/wire-fraud-exposes-the-gaps-between-cyber-and-crime-coverage-595126.aspx); [Carlton Fields](https://www.carltonfields.com/propertycasualtyfocus/arizona-federal-court-finds-false-pretenses-exclusion-bars-coverage-for-fraudulent-wire-transfer-und)

### Inferences
- A CRE owner's AP team using Paymode-X, AvidXchange or Eftsure-type controls gets **bank-account-level** assurance: the account belongs to "XYZ Insurance Agency LLC". It does not get **insurance-semantic** assurance: that XYZ is the broker of record on this policy, the invoice matches the binder or quote, the carrier received the funds, and the premium finance payoff went to the right lender. That semantic layer is where Ceiling can differentiate.

### Gaps
- Whether carriers, MGAs and brokers are enrolled as verified payees in Bottomline's Paymode network or AvidXchange. Not found. Primary network directories are not public.
- AvidXchange ownership changes in 2025 (believed taken private) were not verified in this pass.

## 4. Commercial real estate side: how large owners pay insurance; RMIS and insurance-tracking tools

### Takeaway
Large CRE owners buy **portfolio or master programs** through brokers and allocate premiums across properties and entities. Allocation lives in RMIS (Origami Risk, Riskonnect, Ventiv) or niche real estate tools (LineSlip). Payment itself flows through the owner's AP or treasury, or through premium finance. Certificate-tracking AI (Jones, myCOI/illumend, Billy) checks **tenants' and vendors' insurance**, not the owner's own premium payments. **No tool I found connects the program, allocation and invoice data to a controlled, verified premium payment.**

### Cited Findings
- **Portfolio programs:** master, shared or layered programs put multiple properties under one schedule and one renewal cycle. — [NEREJ](https://nerej.com/the-8-key-items-that-come-into-consideration-when-pricing-insurance-for-a-real-estate-portfolio)
- Some CRE owners are turning to **captives** as premiums surge (April 2026). — [Commercial Observer](https://commercialobserver.com/2026/04/as-insurance-premiums-surge-some-property-owners-are-turning-to-captive-insurance/)
- **Origami Risk (RMIS):**
  - Allocation module with weighted or custom formulas by exposure or loss, applied at any hierarchy level.
  - Total cost of risk (TCOR) analytics and policy and premium tracking.
  - Publishes a broker solution sheet (August 2026).
  - Nothing about executing or verifying payments.
  - Sources: [Origami allocations](https://www.origamirisk.com/solutions/rmis/allocations/); [Origami insurance program management](https://www.origamirisk.com/solutions/rmis/insurance-program-management/); [Origami broker sheet](https://www.origamirisk.com/wp-content/uploads/2026/08/OrigamiRisk_SolutionSheet_Brokers.pdf)
- **LineSlip Solutions:** real estate offering launched in March 2023 with premium allocation visualization, "premiums paid by location" and natural-catastrophe event tracking for risk managers and brokers. It raised about $5.6M (sources conflict). It is the closest owner-side insurance-data tool, but has no payments. — [Business Insurance, 14 Mar 2023](https://www.businessinsurance.com/article/20230314/NEWS06/912356154/LineSlip-adding-real-estate-offering); [Coverager](https://coverager.com/lineslip-solutions-raises-5-6-million/)
- **Jones:** "vertical AI agents" for insurance verification (tenant and vendor COIs) in real estate and construction. $15M Series B led by NewSpring; the date varies by source (December 2024, early 2025 or February 2026). — [Jones blog](https://getjones.com/blog/15m-series-b-announcement-2025/); [Construction Dive](https://www.constructiondive.com/press-release/20250107-jones-raises-15m-series-b-to-solve-insurance-verification-with-vertical-ai-1/)
- **myCOI:** backs a newer AI product, illumend (2025). Last raised $5M in 2021, $15.38M total. **Billy:** launched an AI Review Assistant in January 2026; raised $4.5M in March 2024. — [CB Insights myCOI](https://www.cbinsights.com/company/mycoi); [CB Insights Billy](https://www.cbinsights.com/company/billy-4)
- **Yardi, MRI, RealPage, VTS, Juniper Square:** no source found describing native insurance-premium payment or verification workflows. — (search returned nothing relevant)

### Inferences
- The owner-side workflow looks like this: broker sends an invoice by email (often a PDF with wire instructions), then the owner's risk manager approves, then AP or treasury pays by wire or ACH (or a premium finance down payment plus a finance agreement), then the cost is allocated in the RMIS or GL. Every step is outside the insurance payment platforms above. That email-to-wire step is the BEC-exposed seam. This is inferred from the pieces above and from the CFC case; I did not confirm it with a CRE operator.
- Cert-tracking AI vendors (Jones especially) already sell "AI agents for insurance verification" to real estate owners. They are the **most adjacent go-to-market competitor and potential partner**: same buyer (owner risk and compliance), different direction of verification (inbound COIs vs outbound premium payments).

### Gaps
- No primary evidence on how Yardi, MRI or other property-management ERPs handle insurance invoices, e.g. whether premiums are coded as standard AP or as recoverable CAM.
- Ventiv and Riskonnect real estate features were not individually checked. Note: Origami Risk and Riskonnect are separate competing RMIS vendors; the search tool's summary conflated them.
- No survey data on what share of large CRE premiums is paid by wire vs ACH vs premium finance.

## 5. Market size

### Takeaway
- US P&C direct premiums written (DPW) passed $1T in 2024 and reached about $1.1T in 2025.
- US commercial lines DPW were about $502B in 2024.
- The three commercial property lines (fire, allied and commercial multi-peril non-liability) were about $104B in 2024.
- CRE property premiums roughly doubled from 2021 to 2024 for multifamily. **Rates have been falling since 2025**: Marsh reports US property down 8% in Q4 2025, 10% in Q1 2026 and 13% in Q2 2026. This softening market weakens a "rising premiums" pitch but not a fraud or control pitch.
- Premium finance: IPFS alone reports more than $17B financed in the US in 2025. Analyst market sizes conflict widely.

### Cited Findings
- **Industry totals:**
  - US P&C DPW exceeded $1T for the first time in 2024 (S&P Global).
  - **Commercial lines DPW were $502.35B in 2024, up 4.0%.**
  - **Allied lines, fire and CMP non-liability combined were $103.97B in 2024.**
  - Sources: [S&P Global, March 2025](https://www.spglobal.com/market-intelligence/en/news-insights/articles/2025/3/in-industry-first-us-pc-insurers-exceed-1-trillion-in-direct-annual-premiums-88062276); [PIA West](https://piawest.com/news-releases-and-bulletins/annual-pc-direct-premiums-hit-1-trillion)
- NAIC: 2025 P&C DPW rose 4.6% to about $1.1T. H1 2025 DPW were $561.0B, up 6.1%, and commercial earned premium rose 12.3% year on year in H1 2025. — [NAIC 2025 annual P&C report](https://content.naic.org/sites/default/files/2025-annual-property-and-casualty-and-title-insurance-industries-analysis-report.pdf)
- NAIC mid-2026: H1 2026 DPW were about $574B (the report's table and text disagree, $574.1B vs $574.4B). Commercial property premiums fell 6.3% per the CIAB survey, the fourth consecutive quarterly decrease. — [NAIC 2026 mid-year report](https://content.naic.org/sites/default/files/2026-mid-year-propertyandcasualtyand-title-insurance-industries-analysis-report.pdf)
- 2025 commercial-lines DPW and commercial property DPW were **not found**. The 2026 Treasury FIO annual report (September 2026) has a 2025 combined-lines figure, but the values were not extracted. — [FIO 2026 Annual Report](https://home.treasury.gov/system/files/311/2026-FIO-AR.pdf)
- **Rate cycle (Marsh Global Insurance Market Index, which skews to large accounts):**
  - Q1 2026: US property −10% (vs −8% in Q4 2025). — [Marsh Q1 2026](https://www.corporate.marsh.com/news-events/2026/april/global-commercial-insurance-falls-5-percent-q1-2026.html)
  - Q2 2026: US property −13%. Catastrophe-exposed US programs above $1M in premium fell 20%; non-catastrophe programs under $1M fell 10%. US composite −2% (casualty +7%). — [Marsh Q2 2026](https://www.marsh.com/en/about/media/global-commercial-insurance-falls-6-percent-q2-2026.html); [Insurance Journal, 23 Jul 2026](https://www.insurancejournal.com/news/national/2026/07/23/878716.htm)
  - Q3 2026: global −5%, US composite +1%. The US property figure was not extracted. — [Marsh Q3 2026](https://www.marsh.com/en/about/media/global-commercial-insurance-falls-5-percent-q3-2026.html)
- CIAB: average commercial premium rose 1.9% in Q4 2025 vs 5.4% in Q4 2024 (cited in the NAIC report). — [NAIC 2025 annual](https://content.naic.org/sites/default/files/2025-annual-property-and-casualty-and-title-insurance-industries-analysis-report.pdf)
- **CRE premium increases, 2022–2024:**
  - Average multifamily property insurance premiums in 2024 were double their 2021 level, more than 6x CPI growth (Minneapolis Fed, via a Federal Reserve FEDS Note, September 2025). — [Federal Reserve FEDS Note, 19 Sep 2025](https://www.federalreserve.gov/econres/notes/feds-notes/rising-property-insurance-costs-and-pass-through-to-rents-for-apartment-buildings-20250919.html)
  - Marcus & Millichap: insurance cost per apartment unit up 33% year on year to $180 (2023). — [PropertyCasualty360, Aug 2023](https://propertycasualty360.com/2023/08/28/insurance-prices-per-apartment-unit-rise-33-yoy-414-242692/?amp=1)
  - CBRE: insurance costs cut multifamily values 3.6% nationally since the end of 2019, and 9.6% in Jacksonville, where premiums more than doubled in two years. CBRE saw insurance cost growth slow in Q2 2024 for the first time since mid-2022. — [GlobeSt, Jul 2024](https://www.globest.com/2024/07/23/multifamily-property-values-fall-as-insurance-premiums-climb); [CBRE brief](https://www.cbre.com/insights/briefs/insurance-costs-suppress-multifamily-values-most-in-certain-sun-belt-markets)
  - Moody's Analytics: CRE insurance costs grew about 7.6% per year on average since 2017 (secondhand citation), vs a historical 2–3% per year. — [Moody's PDF](https://ma.moodys.com/rs/961-KCJ-308/images/Insurance%20Costs%202024pdf.pdf?version=0)
- **Premium finance:**
  - IPFS: more than $17B financed in the US in 2025 (company). — [IPFS](https://www.ipfs.com/about)
  - Analyst estimates (**flagged; scopes differ**): global about $52.2B in 2023 at 10%+ CAGR (GMI); global about $51.2B in 2024 at about 11.3% CAGR (another firm); North America about $17.1B in 2024 (Credence). These conflict with each other and with IPFS's own US volume, so do not rely on them. — [GMI](https://gminsights.com/industry-analysis/premium-finance-market); [Credence Research](https://www.credenceresearch.com/report/premium-finance-market); [GlobeNewswire/R&M](https://rss.globenewswire.com/news-release/2025/07/02/3109222/28124/en/Premium-Finance-Market-Report-2025-2034-Industry-Trends-Key-Growth-Drivers-Challenges-Future-Opportunities-and-Regulatory-Landscape.html)

### Inferences
- Rough serviceable-market framing: commercial property DPW was about $104B in 2024. The segment of owners with $100M–$3B in assets paying $300K–$5M a year is a slice of that plus their liability, umbrella and other lines. Even a few thousand such owners would represent tens of billions of dollars in premium flows. This is a top-down guess, not sourced; no count of US owners in this AUM band was found.
- The soft property market (rates falling 10–20% for large catastrophe accounts in 2026) means "premiums are spiking" is outdated as a 2026 hook. Use the **cumulative 2021–2024 doubling** and the **BEC and premium-diversion** evidence instead.

### Gaps
- 2025 commercial lines DPW and 2025 commercial property DPW (FIO or S&P 2026 figures not extracted).
- The number of US CRE owners in the $100M–$3B AUM band.
- Share of commercial premium that is premium-financed.

## 6. Is "nobody else is doing this" defensible? Closest products and the honest gap

### Takeaway
Partly. The precise combination is uncovered:
- **insured-side** (CRE owner) control of premium payments,
- an AI agent preparing payments,
- a **deterministic gateway outside the model** that verifies payee, account, amount and policy or binder match, plus remittance confirmation to the carrier.

But each component exists elsewhere:
- verified insurance payee networks (ePayPolicy Network Payables),
- full-stack premium payment and finance (Ascend plus Honor),
- horizontal bank-account verification with loss guarantees (Eftsure, Trustpair),
- real estate insurance AI agents (Jones),
- RMIS premium allocation (Origami, LineSlip),
- agent-payment rails in insurance (Ra Pay).

The defensible claim is **"nobody protects the insured's side of the premium payment"**, not "nobody does insurance payments security".

### Cited Findings
- Closest on **verified payees**: ePayPolicy Network Payables. It uses pre-verified insurance-company payees, but only among carriers, MGAs and agencies, and the verification method is undisclosed. — [Insurance Journal newswire, Jul 2025](https://www.insurancejournal.com/services/newswire/2025/07/09/830852.htm)
- Closest on **owning the premium flow end to end**: Ascend plus Honor Capital. It covers invoicing, carrier payables, reconciliation and premium finance for more than 4,000 insurance businesses, including more than half of the top-50 US brokers. It is broker-side, with no fraud or payee-verification messaging. — [FinTech Global, May 2026](https://fintech.global/2026/05/19/ascend-and-honor-capital-create-integrated-insurance-finance-platform/)
- Closest on **bank-account verification with a guarantee**: Eftsure, up to $1M per customer. It is horizontal AP, not insurance-aware. — [Eftsure](https://www.eftsure.com/en-sg/payment-protection/)
- Closest on **AI agents sold to real estate owners for insurance**: Jones (COI verification). — [Jones](https://getjones.com/blog/15m-series-b-announcement-2025/)
- Closest on **AI agents executing insurance payments**: Ra Pay AI (human approval; no payee verification described) and Buddy (MCP quote, bind and pay). — [NatLawReview](https://natlawreview.com/press-releases/ra-pay-ai-powers-first-cli-ai-agent-payment-insurance-and-reinsurance); [PYMNTS](https://www.pymnts.com/news/artificial-intelligence/2026/insurers-let-ai-agents-shop-for-coverage-on-their-own-terms/)
- Evidence the gap causes real loss to insureds:
  - The CFC poached-payment case: the insured still owed the premium. — [CFC](https://www.cfc.com/en-us/resources/case-studies/cyber-claims-case-study-poached-payment)
  - Recurring 2026 premium-diversion prosecutions that left businesses uninsured. — [Insurance Journal](https://www.insurancejournal.com/news/west/2026/02/26/859657.htm); [Agency Checklists](https://agencychecklists.com/2026/07/27/bl-insurance-sentencing-962k-premium-diversion-82942/)
  - BEC losses of $3.0B in 2025 (IC3). — [SecurityWeek](https://securityweek.com/fbi-cybercrime-losses-neared-21-billion-in-2025)

### Inferences
- **Honest positioning:** "Ceiling is the insured's control plane for premium payments." An AI agent reads the broker invoice, binder and policy schedule. A deterministic gateway outside the model then:
  1. checks the payee and account against a verified broker, MGA or carrier record (could integrate ePayPolicy-style networks or bank-account validation APIs);
  2. checks the amount against the quote, binder or finance agreement and the RMIS allocation;
  3. enforces policy limits and dual approval;
  4. tracks remittance through to carrier or premium finance company confirmation.

  Incumbents are sell-side, so they lack the insured's policy context and incentives.
- **Main risks to the "nobody" claim:**
  - Ascend plus Honor or ePayPolicy adds a payer-facing "verified remittance" receipt.
  - Eftsure or Trustpair adds insurance-specific payee data.
  - Jones extends from COI verification into premium payment verification for the same real estate buyers.
  - Big brokers (Marsh agentic programs) offer clients a portal-based remittance confirmation.
- The "large brokers handle payments correctly" objection is real for Marsh, Aon and WTW clients. The documented fraud cases cluster in **smaller agencies**. For $100M–$3B owners, the stronger threat is likely **BEC impersonation of the broker**, not broker theft. The demo should emphasize spoofed wire-instruction changes.

### Gaps
- No primary evidence was found on whether large brokers (Marsh, Aon, WTW, Gallagher) offer clients premium-remittance confirmation or payee verification portals. They may exist inside client portals; this needs direct checking.
- I found no dataset quantifying BEC losses specific to insurance premium payments.
- I did not check in this pass whether any stealth or seed-stage startup is building owner-side premium-payment controls. The Crunchbase and CB Insights search was not run.
