# Cyber and fraud threats to premium and claims payments in US commercial insurance

Scope: how attackers and insiders steal or divert money as it moves between insured, retail broker, wholesaler/MGA, premium finance company and carrier, plus claim payouts flowing back. Compiled 5 Dec 2026 for the "Ceiling" adaptation (gateway-checked AI payments agent for CRE owners paying $300K–$5M/yr in premiums). Roughly 24 tool calls; several sources are trade-press or search-engine summaries rather than primary documents, and that is flagged inline.

## 1. Business email compromise (BEC) against insureds and brokers: fake remittance instructions, compromised broker mailboxes

### Takeaway
BEC is the largest business-fraud category the FBI tracks ($3.05B reported losses in 2025), and the "change of payment account" request is its standard mechanism. Insurance-specific write-ups describe exactly the Ceiling scenario: an email that appears to come from a commercial client or the agency asks to change where premiums go, several premiums go to the fraudster, and the policy faces cancellation for nonpayment. I did NOT find a published court opinion where a commercial insured and its broker litigated over one diverted premium wire. The closest documented cases are payment administrators and law or title firms litigating with their insurers.

### Cited Findings
- **FBI IC3 2025 Internet Crime Report (primary; text extracted from the PDF):** BEC = 24,768 complaints and **$3,046,598,558** in losses in 2025, versus $2,770,151,146 (2024) and $2,946,830,270 (2023). Total reported cyber-enabled losses were about $20.9B (per Adams and Reese summary). — [IC3 2025 Annual Report PDF](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf); [Adams and Reese summary](https://www.adamsandreese.com/the-ledger/fbi-releases-2025-internet-crime-report-key-takeaways-for-the-payments-industry)
- **IC3 definition of BEC:** a scam "targeting businesses or individuals working with suppliers and/or businesses regularly performing wire transfer payments." It is carried out by compromising email accounts "and other forms of communication such as phone numbers and virtual meeting applications" through social engineering or intrusion. — [IC3 2025 Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **How BEC money moves (conflicting reads of the same chart):** the IC3 2025 BEC payment-method pie chart shows an **86%** slice, followed by 7%, 3%, 2% and 2%. A blog summary reads the 86% as wire/ACH. Adams and Reese reads it as cryptocurrency, with wire/ACH at 7%. The PDF text extraction does not reliably map slices to labels. Treat this as unresolved, although the wire/ACH reading fits BEC's nature better. — [IC3 2025 Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf); [Adams and Reese](https://www.adamsandreese.com/the-ledger/fbi-releases-2025-internet-crime-report-key-takeaways-for-the-payments-industry); [meetpetershimp.com summary](https://meetpetershimp.com/blog/fbi-ic3-2025-real-estate-fraud/)
- **Recovery is time-critical.** In 2025 the IC3 Recovery Asset Team ran 3,900 Financial Fraud Kill Chain incidents covering $1,163,919,846 of attempted theft and froze $679,013,183, a **58% success rate**. Domestic: 3,574 incidents, $507.0M frozen. International: 326 incidents, $172.0M frozen. IC3 says the majority of past FFKC incidents were BEC, and its advice is "time is of the essence… request a recall." — [IC3 2025 Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **The same fraudulent account gets reused across victims.** A March 2025 freeze on a mule account used in a $1.3M real-estate BEC led to an April 2025 recall of a **$6M** BEC wire from an Oregon city government to the same account. — [IC3 2025 Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf); DOJ forfeiture referenced: [USAO-OR](https://www.justice.gov/usao-or/pr/united-states-files-forfeiture-action-recover-67-million-stolen-funds)
- **Insurance-agency premium-redirection scenario (law firm commentary; no case name):** an independent agency gets an email that appears to come from a commercial client asking to change the client's premium payment account. Several premium payments go to a fraudulent account, the real policy is put at risk of cancellation for nonpayment, and the client alleges the agency failed to verify the change. — [Marshall Dennehey, "Does an Agent Have a Legal Obligation To Verify Email Communications?"](https://marshalldennehey.com/articles/does-agent-have-legal-obligation-verify-email-communications) (via search summary; the article was not fetched in full)
- **"Invoice manipulation" (Rough Notes, 1 Oct 2025, Paul Broussard of Cavignac):** a criminal compromises a business's email and sends its customer a fraudulent invoice. The customer pays the fraudster, and the fraud surfaces when the real biller chases payment. Standard cyber forms exclude "the value of electronic funds, money, securities or wire transfer" unless a social-engineering or invoice-manipulation endorsement applies. The author describes an unnamed matter where the carrier settled a third-party negligence claim after a confirmed mailbox compromise. — [Rough Notes](https://roughnotes.com/invoice-manipulation/)
- **CFAS v. Federal Insurance Co. (W.D. Pa., reported 17 Jun 2022):** a hacker took over the email of SWF Construction, a client of the construction-fund administrator CFAS, and requested payments with new account details. A CFAS employee sent two wires ($600K and $700K, **$1.3M** total) without the required vouchers. The court held the policy's breach exclusions barred coverage "even under the narrowest construction." This shows a payment intermediary bearing the loss when a counterparty mailbox is compromised. — [Insurance Journal](https://www.insurancejournal.com/news/east/2022/06/17/672437.htm)
- **Medidata v. Federal (2d Cir., 2018):** a crime policy's computer-fraud coverage applied to a **$4.8M** wire induced by spoofed executive email. In the related Sixth Circuit ATC v. Travelers case, the insurer's argument that employee-authorized wires are not fraud was rejected. Contrary results: a D.N.J. case denied coverage for about $480K, and a Ninth Circuit case denied coverage for an accounting firm that wired funds on spoofed client instructions. — [Mintz](https://www.mintz.com/insights-center/viewpoints/2017-07-24-court-holds-crime-policy-covers-business-email-compromise-bec); [Troutman "WTF?!"](https://www.troutman.com/insights/wtf-recurring-issues-in-wire-transfer-fraud-coverage-disputes/); [K&L Gates PDF](https://files.klgates.com/files/publication/56b84bae-34f7-4398-9b63-c2f2b8e66449/presentation/publicationattachment/1b63abd6-5f8f-4ea3-856a-ca5cbbab73e4/insurance_coverage_for_business_email_compromise_losses.pdf)
- **Fifth Circuit (2026, Law360):** a Mississippi law firm lost about **$158K** to a "new client" impostor. A social-engineering endorsement limited to impersonation of *existing* clients did not respond. — [USA Herald](https://usaherald.com/law-firm-loses-bid-for-coverage-after-158000-wire-to-a-fraudster/); [Law360](https://law360.com/insurance-authority/articles/2561684/5th-circ-says-fake-new-client-scam-outside-firm-s-policy)
- **Chicago Title (S.D.N.Y., 2026):** sued the recipient of **$4,156,888.79** in closing funds diverted by an email-compromise scheme. This shows the scale of single real-estate wires being diverted. — [Insurance Business](https://www.insurancebusinessmag.com/us/news/cyber/chicago-title-sues-after-wire-fraud-drains-4-1-million-from-escrow-565147.aspx)

### Inferences
- A $300K–$5M annual premium (often paid in a few large wires at renewal) is the same size as the BEC wires above. The attacker's lever is the change-of-remittance email from a "broker" or "wholesaler." Ceiling's deterministic checks fit this directly: a new or changed beneficiary account means a high risk score, out-of-band callback, and the human approval band.
- Because FFKC recovery depends on speed (58% frozen overall), an append-only log plus kill switch that lets the treasury team issue a recall within hours is directly valuable.
- Liability allocation is murky. The insured may still owe the carrier, the broker may face an E&O claim, and the crime or cyber policy may exclude the loss.

### Gaps
- No reported US opinion found where a commercial insured sued its broker (or vice versa) over a single BEC-diverted *premium* wire. Such disputes likely settle or sit in unreported trial dockets. A targeted CourtListener search ("premium" AND "spoofed" AND "broker") was not completed.
- No carrier or broker statistic found on how many premium payments are diverted via BEC each year.

## 2. Premium diversion and misappropriation by agents and brokers

### Takeaway
Insider premium theft by retail agents is a recurring, prosecuted pattern. The agent collects the premium, forwards only part (or nothing), issues forged certificates of insurance, and the insured operates uninsured for months or years. Discovery usually comes from a third-party certificate check, a claim denial, or a cancellation or refund notice, not from the insured's own controls.

### Cited Findings
- **People v. Scott Kirtland (Manhattan DA indictment, 8 Feb 2022):** the owner of Stirling Insurance Services allegedly stole about **$350,000** from client Real Dependable Contracting Corp. between June 2016 and February 2021.
  - Mechanics: initial policies totaled $96,702. He embezzled $28,565, the policies were cancelled for nonpayment in March 2017, and he kept a $3,389 refund. The client then paid about $316K more over three years for coverage that did not exist.
  - Forged certificates of liability insurance showing coverage from June 2017 to June 2021 were filed with the NYC Department of Buildings and used to obtain **24 work permits at 14 Manhattan buildings**. He used new client money to cover earlier thefts from at least 3 other clients (a lapping scheme).
  - Discovery: an insurance consultant reviewing the client's policies for a project received forged documents in November 2020 and found the cancellations in March 2021.
  - Charges: second-degree grand larceny, scheme to defraud, offering a false instrument for filing (4 counts), falsifying business records.
  - Source: [Manhattan DA press release](https://manhattanda.org/d-a-bragg-insurance-broker-indicted-for-stealing-premium-payments-from-construction-industry-client/); [NY Construction Report](https://www.newyorkconstructionreport.com/insurance-broker-allegedly-steals-350000-in-premium-payments-from-contractor-leaving-it-uninsured-for-nyc-projects/)
- **Gulf Shores Power Sports v. McCarron Insurance Group (Ala. Sup. Ct., writ granted 23 Oct 2026):** a marine dealer's package was renewed in April 2023 through a retail agent, with wholesaler Maritime Program Group. Quoted premium was $279,968 and the dealer paid the agent $196,462.60 through October 2023. The policies were cancelled effective **1 Nov 2023**. The dealer alleges **$75,368** was never forwarded or returned. The agent tried to deposit the $15,114.17 unearned-premium refund with the court and exit the case, and the Supreme Court sent it back into the litigation. The claims are untried allegations. — [Insurance Business, 4 Nov 2026](https://www.insurancebusinessmag.com/us/news/risk-compliance-legal/75k-in-premiums-no-answers--and-the-agent-who-collected-them-tried-to-walk-596182.aspx)
- **Florida DFS case notes (July 2026):**
  - A public adjuster was charged in July 2024 and rearrested on 30 Mar 2026 on charges that include **"diversion and misappropriation of a premium"** and organized fraud. The theft was about $703K (claim proceeds), and an insurer's contracted SIU flagged pocketed claim checks.
  - A general lines agent issued fraudulent certificates and never placed coverage. One insured found out only after filing a claim, another when a partial refund arrived 7 months after cancellation. Licenses were suspended for 2 years.
  - Source: [Florida CFO "Case Notes – July 2026"](https://myfloridacfo.com/division/agents/insurance-insights/details/case-notes---july-2026)
- **Older commercial example (about 2020):** a California agent accepted more than **$400,000** from clients for homeowners, commercial liability and construction-bond premiums and spent it personally while clients held certificates suggesting coverage. — [search-result summary, source in Q2 search list: insurancebusinessmag / jacobijournal](https://jacobijournal.com/california-insurance-fraud-enforcement-2026/) (not verified in full; treat as secondary)
- **Older federal case (D.N.J., 2011):** Aconorate-linked defendants sold commercial liability "policies not issued by a legitimate insurance carrier," mostly to bars and nightclubs. They collected more than $1M in premiums from June 2004 to July 2006 and kept more than $597K. — [FBI Newark archive](https://archives.fbi.gov/archives/newark/press-releases/2011/fugitive-indicted-for-selling-bogus-insurance-policies-and-obstructing-justice)
- **Fiduciary framing:** premiums an agent collects are held in a fiduciary capacity. Converting them is a crime in most states, and Florida's statute is named "diversion and misappropriation of a premium." — [Florida CFO case notes](https://myfloridacfo.com/division/agents/insurance-insights/details/case-notes---july-2026); [Barry Zalma commentary](https://barryzalma.substack.com/p/insurance-agent-has-no-right-to-keep-insurer-s-money)

### Inferences
- Typical prosecuted retail cases are in the **$75K to low millions** range. A CRE owner paying $1M+ per year concentrates far more value per payment, which makes direct-to-carrier or direct-bill verification (carrier-confirmed binding and payment receipt) a high-value control.
- The detection signal Ceiling could automate is reconciliation: the payment was sent, so is there carrier or wholesaler confirmation of receipt and an in-force policy? A missing confirmation, a certificate that doesn't match carrier records, or a cancellation notice should raise the risk score on the next payment to that payee.

### Gaps
- No NYDFS consent order specifically about premium misappropriation against a large commercial broker was found in this pass; dfs.ny.gov enforcement was not searched directly.
- No aggregate statistics (number of cases per year, average loss) were found from NAIC or state DOIs.

## 3. Fake insurers, ghost brokers, fraudulent surplus-lines placements and forged certificates of insurance

### Takeaway
Fake insurance lands on commercial buyers mainly in two ways. Agents forge certificates of insurance (COIs) or binders for coverage never placed (see Q2). Organized schemes sell paper from fake offshore or unauthorized "insurers," a non-admitted market that buyers find hard to verify. COIs are trivially forgeable: an ACORD 25 can carry a real carrier name, NAIC number and agency letterhead.

### Cited Findings
- **Federal case: fake offshore insurers (about 2011):** six men were charged in a multiyear scheme selling **fake commercial liability policies through a series of fraudulent offshore insurers**. A policyholder was the operator of the *Ethan Allen* tour boat, which sank in 2005. — [Business Insurance](https://www.businessinsurance.com/article/20110227/STORY/302279980)
- **COI forgery mechanics:** a generated ACORD 25 can carry a real carrier's name and NAIC number, a plausible policy number, and a real agency's letterhead. Red flags include NAIC codes that belong to unrelated carriers and carriers that don't write the stated line. Recommended practice is to verify through the state license lookup and call the carrier or agent on a number from that lookup, not the one on the certificate. — [Resistant.ai](https://resistant.ai/blog/how-to-spot-fake-certificates-of-insurance); [Sphinx](https://sphinxhq.com/blog-posts/how-to-spot-a-fake-certificate-of-insurance)
- **Kirtland:** forged COIs filed with the NYC Department of Buildings for 4 years. — [Manhattan DA](https://manhattanda.org/d-a-bragg-insurance-broker-indicted-for-stealing-premium-payments-from-construction-industry-client/)
- **New Jersey:** a contractor was charged with forgery for a phony Certificate of Liability Insurance purportedly issued by Zurich. — [NJ OAG](https://nj.gov/lps/newsreleases05/pr20050321c.html)
- **Surplus-lines eligibility is checkable:** states publish lists of eligible non-admitted insurers (e.g., the Arizona list revised 17 Sep 2025), and the NAIC publishes a Quarterly Listing of Alien Insurers (e.g., July 2025). An unauthorized insurer that appears on neither generally cannot be used. — [Arizona DIFI list](https://difi.az.gov/sites/default/files/Approved%20List%20-%20Website%20-%2009-17-2025.pdf); [NAIC Quarterly Listing of Alien Insurers, July 2025](https://content.naic.org/sites/default/files/publication-qls-as-quarterly-alien-insurers-july-2025.pdf)
- **No guaranty fund:** coverage from unauthorized insurers lacks state guaranty-fund protection. State regulators issue cease-and-desist orders and fines against unlicensed surplus-lines agents. — [NAIC state enforcement list](https://content.naic.org/consumer_rsp_state_enforcement.htm); [Iowa Code §515I.12](https://www.legis.iowa.gov/docs/code/515I.12.pdf)
- **Fake collateral behind real reinsurance (Vesttoo, 2023):** about **$3.36B** of allegedly fraudulent standby letters of credit backed reinsurance deals ($2.81B purportedly from China Construction Bank). US carriers and fronts (Clear Blue, Porch's Homeowners of America, Aon's White Rock) sued CCB in New York. A former CCB employee faces Hong Kong bribery charges (about US$470K in crypto). Reports differ on whether he pleaded guilty. — [Artemis](https://www.artemis.bm/news/china-construction-bank-manager-pleads-guilty-to-accepting-bribes-from-vesttoo-employee/); [Artemis (Porch suit)](https://www.artemis.bm/news/porch-sues-china-construction-bank-vesttoo-reinsurance-fraud/); [Insurance Journal, May 2024](https://www.insurancejournal.com/news/international/2024/05/10/773731.htm)

### Inferences
- For Ceiling, a payee allow-list keyed to verifiable identifiers is a cheap deterministic control. That means carrier NAIC code checked against the state's admitted or eligible-surplus-lines list (or the NAIC alien list) and a licensed producer number checked against the state license lookup. Any premium payment to an entity not on these lists should go to the block band.
- Vesttoo shows that even the security behind a "real" fronted program can be fake. That matters to the MGA/fronting layer CRE programs often use, but it sits outside the premium-payment flow.

### Gaps
- No specific 2024–2026 NAIC or state consumer alert naming a fake commercial insurer was found in these searches. The NAIC consumer-alert pages and NYDFS "unlicensed entity" alerts should be checked directly.
- No recent (2023–2026) DOJ case of a fake surplus-lines carrier selling to commercial real estate was found.

## 4. Premium finance fraud and attacks on premium finance payment flows

### Takeaway
Premium finance companies (PFCs) are repeatedly defrauded by agents who submit fictitious finance agreements for nonexistent insureds or policies. They use new loans to pay old ones (lapping) until the scheme collapses. Losses run from hundreds of thousands to about $20M. Large CRE premiums are often financed, so the PFC disbursement to the agent or carrier and the insured's installment payments are both attack surfaces.

### Cited Findings
- **Starr brothers / One Stop Insurance Agency (S.D. Fla.):** beginning around July 2014, they submitted **300+ false finance application packages** monthly to Pro Premium and other finance companies, using real and fictitious company names. One defendant got 101 months and about **$20M** in restitution. — [DOJ SDFL](https://www.justice.gov/usao-sdfl/pr/second-brother-sentenced-multi-million-dollar-insurance-fraud-scheme)
- **Tonja Van Roy (C.D. Cal.):** from January 2021 to December 2023 she submitted dozens of fraudulent finance agreements to **AFCO Credit Corp.**, about **$3.7M** total. She pleaded guilty to wire fraud (January 2025) and was sentenced to **50 months** (July 2025), with $1.88M restitution. — [NICB](https://nicb.org/news/regional-news/former-insurance-agent-sentenced-50-months-after-stealing-37-million-finance); [Insurance Journal, 7 Jan 2025](https://www.insurancejournal.com/news/west/2025/01/07/807034.htm); [CA DOI release](https://www.insurance.ca.gov/0400-news/0100-press-releases/2025/release001-2025.cfm)
- **Rodriguez and Hogg (E.D. Pa.):** about **$21M** premium-finance and bank fraud. About 35–37 fraudulent "premium finance" loans were approved by a finance-company employee who got about 40 kickbacks totaling **$873,118**, and new loans paid off old ones. Hogg was sentenced to 6 years 3 months. — [DOJ EDPA charge](https://www.justice.gov/usao-edpa/pr/two-delaware-county-men-charged-21-million-insurance-financing-fraud-scheme); [DOJ EDPA sentencing](https://www.justice.gov/usao-edpa/pr/main-line-businessman-sentenced-over-six-years-21-million-bank-fraud-tax-evasion)
- **O'Garro (D. Conn.):** more than 6 years in prison for about **$2M** in fraud. He posed as an **AmTrust underwriter** by email to "verify" four nonexistent policies to Capital Premium Financing. This is impersonation of the carrier to defeat the PFC's verification step. — [DOJ D. Conn.](https://www.justice.gov/usao-ct/pr/former-insurance-agency-owner-sentenced-more-6-years-federal-prison-2-million-fraud)
- **Gavin Gatta (D.N.J., 2011):** 48 months for about **$20M**. He wrote fake finance applications for customers who had already paid in full. — [DOJ NJ archive](https://www.justice.gov/archive/usao/nj/Press/files/Gatta%20News%20Release.html)
- **Washington State:** a former agent was charged with theft of about **$2.8M** for loans on behalf of fake trucking companies for commercial policies that did not exist (2016–2018 conduct). — [WA OIC](https://insurance.wa.gov/news/former-insurance-agent-charged-theft-28-million-loan-case)
- **2026 cases (from search summaries; articles not opened):**
  - A Massachusetts couple tied to BL Insurance Brokerage was federally indicted on 30 Jan 2026 for taking more than $750K from insurers, PFCs and lenders affecting 50+ victims. — [Insurance Journal, 3 Feb 2026](https://www.insurancejournal.com/news/east/2026/02/03/856494.htm)
  - A Pensacola agent pleaded guilty to arranging more than $300K of financing for fake companies, caught when **AFCO Direct** became suspicious. — [Insurance Journal, 2 Oct 2026](https://www.insurancejournal.com/news/southeast/2026/10/02/887787.htm)
  - (Attribution of each story to each URL is inferred from the search summary; verify.)

### Inferences
- The fraud depends on the PFC trusting agent-supplied documents and email "verifications." Ceiling's analog: never accept a binder, invoice or finance agreement as proof of coverage without independent confirmation from the carrier or wholesaler via a pre-registered channel.
- For an insured, a fictitious or altered finance agreement can also mean installment payments flowing to an account controlled by the agent, so installments should be paid only to a PFC account verified independently.

### Gaps
- Found no public data on PFC-targeted BEC, such as fraudsters redirecting the PFC's disbursement or the insured's installments via fake "new bank details." This is plausible but undocumented in this pass.

## 5. Claims payment redirection: fraudsters impersonating insureds or adjusters; carrier-side BEC

### Takeaway
Evidence for claim-payout redirection against commercial insureds is thin in public sources. The documented patterns are insider diversion of claim checks (public adjusters and agents) and generic payment-change BEC. I found no named criminal case of an outsider impersonating a commercial insured to redirect a carrier's claim wire.

### Cited Findings
- **Florida public adjuster (charged 2024, rearrested 30 Mar 2026):** pocketed claim checks owed to multiple insureds, with more than $117K owed to the first victim and about $703K in total theft. An insurer's contracted SIU firm flagged the pattern. — [Florida CFO case notes, July 2026](https://myfloridacfo.com/division/agents/insurance-insights/details/case-notes---july-2026)
- **Claim settlement redirection as a payment-change tactic:** once a fraudster is inside a policyholder's email, they correspond with the insurer while appearing legitimate (agency blog; low-authority source). — [Gonzalez Insurance](https://gonzalezinsurance.com/insurance-identity-theft-risk-why-policyholders-fear-impersonation-more-than-scam-calls/)
- **Impersonating the payee to a counterparty:** in a D.N.J. case, an impostor posing as the insured's accounting employee got the insured's *customer* to wire **$630,058** to the impostor. The court found no commercial crime coverage because the insured never "owned" the funds. By analogy, a diverted claim payment intended for an insured may fall outside the insured's own crime cover. — [Wiley Executive Summary blog](https://www.executivesummaryblog.com/no-crime-coverage-for-amounts-wired-by-insureds-customer-to-fraudster-posing-as-insured)

### Inferences
- For Ceiling the main claims-side control is inbound: alert when a carrier or adjuster is asked to change the insured's payee details. Out of scope for an outbound payment gateway, but worth noting as a "watcher" use case.

### Gaps
- No named US criminal case, carrier report (Coalition, Chubb, Beazley) or regulator alert specifically on outsiders redirecting commercial claim payouts. Claims-report data from Coalition, Beazley and Chubb was not retrieved in this pass.

## 6. Breaches at brokers, agencies, MGAs and carriers (2023–2026); real estate as a BEC target

### Takeaway
Insurance intermediaries and carriers were directly targeted in 2023–2025. Keenan & Associates (broker, 1.5M people) and the June 2025 Scattered Spider wave (Aflac, Erie, Philadelphia Insurance; later Farmers via a third party) used help-desk social engineering. Exposed data was mainly PII and health data. No public source tied these breaches to follow-on *premium-payment* fraud. Real estate is a heavy BEC target: IC3's narrow "real estate" category alone reached $275M in 2025, up 58% from 2024, and closing-wire fraud is counted inside BEC.

### Cited Findings
- **Keenan & Associates (California broker):** intrusion from about 21–27 Aug 2023, with notices dated 26 Jan 2024. **1,573,844** people affected. Data included names, dates of birth, SSNs, driver's license or passport numbers and health insurance information, held because of work for its clients. — [Maine AG filing](https://www.maine.gov/agviewer/content/ag/985235c7-cb95-4be2-8792-a1252b4f8318/2c41b24a-36c1-451d-aa99-13303efb5c68.shtml); [Business Insurance](https://www.businessinsurance.com/keenan-notifies-clients-of-data-breach-possibly-affecting-15-million-assuredpar/); [SecurityWeek](https://www.securityweek.com/1-5-million-affected-by-data-breach-at-insurance-broker-keenan-associates/)
- **June 2025 insurance wave:**
  - Google Threat Intelligence Group attributed attacks on **Aflac, Erie Insurance and Philadelphia Insurance Companies**, within about 5 days in June 2025, to Scattered Spider-style help-desk social engineering.
  - Aflac later said about **22.65M** people had data involved (confirmed 23 Dec 2025); an HHS filing listed about 13.9M with PHI.
  - **Farmers:** about 1.1M customers affected via a third-party vendor, claimed by ShinyHunters, which works with Scattered Spider.
  - Most sources here are secondary security blogs.
  - Sources: [Crowell & Moring PDF](https://theaicounsel.net/wp-content/uploads/2025/09/series-of-major-data-breaches-targeting-the-insurance-industry.pdf); [breached.company](https://breached.company/aflac-data-breach-exposes-22-65-million-in-scattered-spider-insurance-campaign/); [Hackread](https://hackread.com/shinyhunters-scattered-spider-farmers-insurance-data-breach/)
- **IC3 real estate category:** **12,368** complaints and **$275,110,419** in 2025, versus $173,586,820 (2024) and $145,243,348 (2023). IC3 defines it as "loss of funds from a real estate investment or fraud involving rental or timeshare property." Closing or escrow diversion is generally reported as BEC (labelled "BEC/Real Estate" in FFKC data), so $275M understates real-estate-related payment diversion. — [IC3 2025 Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf); [meetpetershimp.com](https://meetpetershimp.com/blog/fbi-ic3-2025-real-estate-fraud/)
- **IC3 2025 real-estate BEC examples:**
  - March 2025: a "title company" email routed **$1.3M** to a fraudulent account, which the RAT froze.
  - August 2025: an email impersonating the buyers' attorneys diverted a **$449K** wire, and the full amount was held at the recipient bank.
  - IC3 also notes voice cloning used to request wire payments.
  - Source: [IC3 2025 Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)
- **Critical infrastructure organizations:** 655 FFKC incidents with $261.5M reported lost and $146.6M frozen (56%). — [IC3 2025 Report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf)

### Inferences
- Breaches at brokers and carriers give attackers names, policy relationships and renewal timing. That is the context needed to write a convincing "your renewal premium, updated wire instructions" email. The link is plausible, but no documented case was found.
- CRE owners sit where two heavily targeted flows meet (real-estate transactions and large B2B vendor wires).

### Gaps
- Found no 2024–2026 breach disclosure from a large commercial broker (Marsh, Aon, WTW, Gallagher, Brown & Brown, Lockton, HUB) or a named MGA specifically exposing client billing or bank data. Not searched exhaustively.
- No source documents follow-on premium fraud from a specific breach.

## 7. Are social-engineering / funds-transfer-fraud coverages sublimited, leaving large diverted premium wires uninsured?

### Takeaway
Yes, by broad consensus across broker and insurer commentary. Social-engineering ("voluntary parting") cover is usually a sublimit, commonly **$100K–$250K** in cyber forms and sometimes up to $1M+ on a dedicated crime policy. Courts also enforce exclusions and narrow definitions strictly. A diverted $1M+ premium wire would likely be mostly uninsured for a typical buyer.

### Cited Findings
- **WTW (A&E technical brief, Feb 2024):** in cyber forms, social engineering or fraudulent-transfer cover is typically subject to a sublimit "such as $100,000 or less." — [WTW](https://www.wtwco.com/en-us/insights/2024/02/social-engineering-and-fraudulent-funds-transfer)
- **Broker sources:** "most policies cap social engineering… at $250,000." Typical ranges are cited as $50K–$250K and $10K–$250K. Example: a $5M aggregate cyber policy with only a $100K social-engineering sublimit. Higher limits ($1M+) are available under commercial crime. — [Alton Risk](https://altonrisk.com/blog/crime-fidelity-insurance/); [Grand Bay Financial](https://www.grandbayfinancial.com/insights/funds-transfer-fraud-social-engineering-coverage); [Insurnest](https://insurnest.com/blog/social-engineering-fraud-coverage-cyber-insurance/); [Vouch](https://www.vouch.us/blog/funds-transfer-fraud-vs-social-engineering)
- **Courts enforce narrow wording:**
  - The Fifth Circuit (2026) denied a $158K claim because the endorsement covered only impersonation of *existing* clients. — [USA Herald](https://usaherald.com/law-firm-loses-bid-for-coverage-after-158000-wire-to-a-fraudster/)
  - In CFAS (W.D. Pa.), breach exclusions barred a $1.3M BEC loss. — [Insurance Journal](https://www.insurancejournal.com/news/east/2022/06/17/672437.htm)
- **Cyber forms commonly exclude** "the value of electronic funds, money, securities or wire transfer" absent a social-engineering endorsement. — [Rough Notes](https://roughnotes.com/invoice-manipulation/)
- **Reporting timing matters:** a title agency's cyber claim was denied on notice and timing conditions. — [Alliant National, 21 May 2026](https://alliantnational.com/2026/05/21/when-wire-fraud-happens-your-cyber-policy-clock-may-already-be-running/)

### Inferences
- The insurance gap is a strong framing for Ceiling's pitch. At a typical $100K–$250K sublimit, a diverted $1M renewal wire leaves roughly 75–90% of the loss uninsured. The owner may also still owe the premium, or face cancellation for nonpayment and a lapse in coverage on the buildings.

### Gaps
- Sources on sublimits are mostly broker blogs, with only one large-broker brief (WTW). No carrier-published statistics on average sublimits for real-estate owners with $100M–$3B of property were found. Large CRE owners may carry crime towers with higher social-engineering limits.
- Coalition, Beazley and Chubb claims reports (FTF frequency and severity) were not retrieved in this pass.
