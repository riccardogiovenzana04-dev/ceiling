# Premium and Claims Money Flows in US Commercial Property Insurance, and Where a Deterministic Gateway Can Check Each Payment

Scope: US, NY first. Research done 5 Dec 2026. 17 tool calls, mostly primary sources (NY statutes and regulations, DFS opinions, NAIC, ELANY, AM Best). Some items are secondary (vendor help pages, exam-prep guides) and are marked as such. "Gateway" means Ceiling's deterministic payment-check layer.

---

## 1. Billing models and the intermediary chain (agency bill vs direct bill; retail -> wholesale/MGA -> carrier; layered/shared and surplus lines programs)

### Takeaway
Large CRE property programs ($300K–$5M premium) are usually agency billed and often placed as shared/layered programs, many of them excess & surplus (E&S) lines through a wholesaler. The insured normally wires the retail broker's premium (fiduciary) account. The money then passes broker -> wholesaler/MGA -> each carrier, and E&S taxes and stamping fees go to the state or stamping office. In NY, paying a broker the insurer authorised to collect premium counts as paying the insurer. The broker is therefore the right payee, and a payment that goes to the wrong account is the insured's loss.

### Cited Findings
- **Agency bill vs direct bill.** In agency bill, the intermediary collects premium and passes the carrier's share on. This requires trust-account handling, commission retention and a carrier remittance schedule. Wholesalers and MGAs collect from the insured (via the retailer) and are responsible for remitting the carrier's share. In direct bill, the carrier invoices the insured and pays the agent's commission later. — [Select Systems: agency bill vs direct bill accounting](https://www.selectsys.com/resources/agency-bill-vs-direct-bill-accounting); [Old Republic Surety: direct bill vs agency bill](https://www.orsurety.com/blog/direct-bill-versus-agency-bill); [Pathpoint help](https://help.pathpoint.com/en/articles/963584)
- **E&S policies are generally agency billed.** One E&S carrier says its surplus lines policies "remain agency billed" even where its admitted products are direct billed. — [Coalition direct billing FAQ](https://help.coalitioninc.com/hc/en-us/articles/21060234043675-Direct-Billing-FAQ)
- **Washington rules (as an example of a strict state).** Agency-bill premiums, return premiums and surplus lines taxes must be deposited in a separate premium account, and bank fees may not reduce those amounts. — [WA OIC: agency bill accounts](https://insurance.wa.gov/agency-bill-accounts); [WA OIC: general premium handling](https://www.insurance.wa.gov/general-requirements)
- **NY Ins. Law §2121(a): payment to the broker counts.** An insurer that delivers a policy to a broker (or to the broker's insured) at the broker's request "shall be deemed to have authorized such broker to receive on its behalf payment of any premium", provided the broker receives the payment "within ninety days after the due date". — [NY Ins. Law §2121](https://www.nysenate.gov/legislation/laws/ISC/2121)
- **How shared/layered programs are built.** Carriers write large commercial property on primary, quota-share and excess-of-loss participations (Sompo: "primary, quota share, and excess participations"). Several carriers write shared/layered property only through appointed wholesale brokers (AUW, Nationwide E&S). Lloyd's syndicates, such as Inigo, write quota share, primaries and excess layers through brokers, with lines up to $50M. — [Sompo Intl shared/layered sell sheet](https://www.sompo-intl.com/wp-content/uploads/SI-Commercial-Specialty-Property-US-Shared-Layered-Sell-Sheet-0123.pdf); [AUW real estate](https://moretolove.auw.com/what-we-offer/more-to-love-real-estate); [Nationwide E&S property programs](https://www.nationwide.com/excessandsurplus/programs/partners/property/); [Inigo commercial property 2024](https://inigoinsurance.com/wp-content/uploads/2024/03/Commercial-Property_Download-Summary_2024.pdf)
- **How quota share works.** Several insurers co-subscribe to one layer; for example, four insurers each take 25% of a $20M layer. Each participant issues its own policy or certificate and is severally liable. — [PropertyCasualty360, Jan 2026](https://www.propertycasualty360.com/fcs/2026/01/07/quota-share-arrangements-in-excess-and-umbrella-liability-policies-definitions-challenges-and-strategies/)
- **E&S taxes in NY.** Surplus lines tax is 3.6%, paid by the broker to the state, plus an ELANY stamping fee. — [Locke Lord Surplus Lines Manual, NY (undated)](https://surplusmanual.lockelord.com/?p=243)
- **Remittance of E&S tax.** Surplus lines tax filings and payments in many states go through NAIC OPTins. — [Michigan DIFS market conduct newsletter 2018](https://www.michigan.gov/documents/difs/Market_Conduct_Agency_Audit_News_2018_619278_7.pdf)

### Inferences
- **Typical wire path for an E&S layered program.** Insured -> retail broker premium/fiduciary account (one invoice covering all layers, plus taxes and fees) -> wholesaler/MGA premium account (gross premium less retail commission) -> each carrier or Lloyd's coverholder (net of wholesale commission). E&S tax goes to the state (NY DFS) and the stamping fee to ELANY, both paid by the licensed excess-line broker. That broker is often the wholesaler, but not always.
- **Gateway checks for "right payee".**
  - The beneficiary must be the retail broker's premium/fiduciary account named in the broker-of-record letter or engagement.
  - Direct-bill items must go to the carrier's published lockbox or ACH.
  - Any other payee, such as a wholesaler or an individual, should be blocked unless it was pre-registered.
- **§2121 favours the insured.** Once a payment reaches an authorised broker, the insured has discharged its duty to pay the carrier. The main exposure is therefore misdirection *before* the money reaches the broker (business email compromise, changed bank details), not broker-to-carrier remittance. Broker insolvency or defalcation is a secondary risk that the insured can't verify from outside.
- **Multi-carrier reconciliation.** Each layer or quota-share line has its own carrier, policy number and premium. The sum of the line-item premiums plus taxes and fees should equal the invoice total, and the gateway can enforce that exactly.

### Gaps
- No source found that states standard remittance timing from wholesaler to carrier (commonly cited as 30–45 days after the end of the month of the account current). This is unverified, and binding-authority or MGA agreements govern it.
- No public source found for Marsh/Aon/WTW/Gallagher practice on whether large accounts pay the retail broker or the carrier directly. The view that agency bill dominates for large E&S property is inferred.
- §2121 is limited to its own conditions: the policy delivered via the broker and payment within 90 days of the due date. How it applies to MGA/wholesale chains under binding authority was not researched.

---

## 2. Premium trust and fiduciary account rules (NY §2120, 11 NYCRR 20 / Reg 29; CA, TX, FL)

### Takeaway
In NY, agents and brokers hold premium as fiduciaries. They may not commingle it without the principal's consent, and if they don't remit at once they must hold it in "appropriately identified" premium accounts at a bank authorised in NY. CA requires FDIC-insured trust accounts, and FL treats premium as trust funds. None of these states publishes a registry of broker trust-account numbers, so the insured can't verify an account against a state record.

### Cited Findings
- **NY Ins. Law §2120(a).** Agents and brokers "shall be responsible in a fiduciary capacity for all funds received or collected" and "shall not, without the express consent of his, her or its principal, mingle any such funds" with their own funds or funds held in another capacity.
- **NY Ins. Law §2120(c).** A separate bank account for each principal is not required, as long as the amounts held for each principal can be determined from the books and records.
- **NY Ins. Law §2120(d).** A retail producer who fails to give the required written notice to a premium finance agency (Banking Law §577-a) is liable for actual damages. — [NY Ins. Law §2120](https://www.nysenate.gov/legislation/laws/ISC/2120)
- **11 NYCRR 20.3 (Reg 29), premium accounts.**
  - A broker or agent who doesn't remit immediately must deposit fiduciary funds in "appropriately identified accounts in a bank or banks duly authorized to do business in this State".
  - Withdrawals are allowed only for: premiums to insurers, return premiums to insureds, other fiduciary payments, and transfer of earned commissions.
  - Interest may move to the operating account only with the principals' written consent.
  - No withdrawal may leave the balance below "aggregate net premiums received but not remitted".
  - Voluntary deposits are allowed, and depositing gross premium (including commission) is not commingling. — [Cornell LII: 11 NYCRR 20.3](https://www.law.cornell.edu/regulations/new-york/N-Y-Comp-Codes-R-Regs-Tit-11SS-20.3)
- **Records.** Recordkeeping requirements are in 11 NYCRR 20.4. — [Cornell LII: 11 NYCRR 20.4](https://www.law.cornell.edu/regulations/new-york/N-Y-Comp-Codes-R-Regs-Tit-11SS-20.4)
- **DFS on account naming.** An "appropriately identified account" is one in the licensee's name that identifies it as a "premium" account, and the fiduciary duty applies whatever the account is named. — [DFS OGC Opinion 04-11-17](https://www.dfs.ny.gov/insurance/ogco2004/rg041117.htm)
- **Sweep accounts.** DFS has reportedly approved sweep accounts as premium trust accounts if they comply with Reg 29. This is a secondary source (Big I NY). — [Big I NY, Aug 2023](https://biginy.org/eo/TLC/2023/august-2023-premium-trust-accounts.aspx)
- **California (Ins. Code §1733, §1734).** Premium and return premium a licensee receives are held in a fiduciary capacity, and diverting them is theft (§1733). Funds must be kept in a trust account at an FDIC-insured bank or savings and loan, with limited commingling allowed (§1734). — [Cal. Ins. Code §1734](https://california.public.law/codes/insurance_code_section_1734); [FindLaw §1734](https://codes.findlaw.com/ca/insurance-code/ins-sect-1734/)
- **Florida (Fla. Stat. §626.561).** Premiums and return premiums are trust funds held in a fiduciary capacity, and diverting them is a crime. Funds belonging to insurers for which the agent is not appointed must be kept in a separate account. — [Fla. Stat. 626.561 (2025)](https://m.flsenate.gov/Statutes/626.561)
- **50-state surveys.** The NAIC "Producers' Fiduciary Responsibilities – Premiums" chart and a CIAB fiduciary trust account survey (2020) compile the state rules. — [NAIC model law chart PR-60](https://content.naic.org/sites/default/files/model-law-chart-pr-60-producers%27-fiduciary-responsibilities-premiums.pdf); [CIAB trust account survey 2020](https://www.ciab.com/wp-content/uploads/2020/07/DRAFT_Fiduciary-Trust-Account-Survey-c2.pdf)

### Inferences
- **What the insured can actually check.**
  - The beneficiary account title on the wire instructions should identify a premium, fiduciary or trust account in the broker's licensed legal name.
  - The receiving bank should be authorised to do business in NY, which a Federal Reserve or FDIC bank lookup can confirm.
  - The broker entity name on the account should match the licensed entity found in NIPR or DFS (section 6).
- **Deterministic rule.** Reject when the beneficiary name is not the licensed broker or carrier entity, or when the account title lacks "premium", "fiduciary" or "trust". Treat that second rule as a heuristic (a "warn" signal), not a legal test.
- **Changed bank details.** Because no state registry of trust accounts exists, the only reliable control is a payee master record verified out of band: a call-back to a number from the original engagement letter, plus bank-account ownership verification such as an account-validation service. The gateway can enforce "no payment to a beneficiary account added or changed in the last N days without a recorded call-back".

### Gaps
- **Texas.** No source retrieved on its premium fiduciary statute. The relevant chapter (believed to be Tex. Ins. Code ch. 4005 or 4053) is unverified and should be checked on statutes.capitol.texas.gov.
- **Remittance deadlines.** The text of 11 NYCRR 20.3 retrieved gives no deadline for remitting premium to insurers. Deadlines may be in agency contracts or other sections.
- **Full current text.** The full current text of CA §1733 and §1734.5 was not retrieved.

---

## 3. Documents the insured holds that a gateway can match against

### Takeaway
Before paying, the insured normally holds a quote or proposal, a binder (or confirmation of binding), and the broker's invoice. After issue it holds the policy declarations for each carrier or layer. Matchable fields include:
- carrier legal name, NAIC company code and AM Best number
- policy number, effective dates, limit and attachment
- premium for each layer or participant
- taxes and fees as separate lines (E&S tax, stamping fee, policy or inspection fees, broker fee)
- for E&S, the surplus lines broker's licence number and the required disclosure/affidavit

### Cited Findings
- **Policy fees are premium for tax.** Policy fees charged by an excess line insurer are excess line premium, subject to both the 3.6% tax and the ELANY stamping fee (2007 DFS opinion, as cited by Locke Lord). — [Locke Lord Surplus Lines Manual, NY](https://surplusmanual.lockelord.com/?p=243)
- **Fee reporting.** ELANY has issued bulletins on how insurer and broker fees are characterised and reported, including policy fees paid to producers, with a correction deadline of 1 Jan 2026. — [ResourcePro on ELANY fee bulletin](https://www.resourcepro.com/bulletin/elany-issues-bulletin-clarifying-characterization-and-reporting-of-insurer-and-broker-fees/); [AgentSync: ELANY policy fees paid to producers](https://agentsync.io/compliance-library/regulatory-updates/elany-update-on-policy-fees-paid-to-producers)
- **ELANY stamping fee (conflicting rates).**
  - The ELANY site says the stamping fee "will be 0.17%" for policies incepting on or after 1 Jan 2027 (Bulletin 2026-20).
  - Locke Lord says the rate was cut from 0.17% to 0.15% effective 1 Jan 2023.
  - So 0.15% probably applies to 2026 inceptions and 0.17% to 2027 inceptions. This should be confirmed against Bulletin 2026-20. — [ELANY home](https://www.elany.org); [Locke Lord](https://surplusmanual.lockelord.com/?p=243)
- **Filing deadlines.** ELANY affidavits and premium-bearing endorsements for 2025 were due 17 Feb 2026, and 2025 annual premium tax statements were due via the DFS Portal by 16 Mar 2026. — [ResourcePro: ELANY Bulletin 2026-04](https://www.resourcepro.com/?p=30055)
- **Stamping-fee enforcement.** A 2025 court decision held that ELANY has no power to sue to collect stamping fees. — [National Law Review, Aug 2025](https://www.natlawreview.com/article/court-finds-elany-has-no-power-to-sue-to-collect-stamping-fees)
- **Standard data fields.** The ACORD Property & Casualty data standards define the policy, billing and commission data exchanged between carriers and agencies, carried as AL3 or XML. — [ACORD P&C Data Standards](https://acord.org/standards-architecture/acord-data-standards/Property_Casualty_Data_Standards)

### Inferences
Proposed deterministic matches, invoice vs the bound record held in the gateway:
1. **Carriers.** Each invoiced carrier is in the binder, with the same legal name and NAIC code.
2. **Arithmetic.** Each line's premium equals the bound premium, to the cent.
3. **NY E&S tax.** Tax equals 3.6% of taxable premium, including policy fees, within ±$1 rounding.
4. **Stamping fee.** The fee equals 0.15% (2026 inceptions) or 0.17% (2027+) of the same base.
5. **Dates.** The invoice date and due date fall within the policy period or binder terms.
6. **Duplicates.** The policy number has not already been paid, and any instalment number is next in sequence.
7. **Payee.** The payee is the billing entity named on the binder: the retail broker for agency bill, the carrier for direct bill.

Taxes that don't recompute exactly signal invoice tampering or error.

### Gaps
- No public source found for standard binder or invoice templates from large brokers. The field lists above are inferred from ACORD standards and practice.
- NY 3.6% tax rate: no 2026 primary source (NY Tax Law or Ins. Law §2118 / DFS page) was retrieved to confirm it is still current.

---

## 4. Premium financing for large commercial accounts

### Takeaway
A premium finance agency (PFA, licensed under NY Banking Law Art. 12-B) pays the full premium up front, usually to the producer, and the insured repays it in instalments. The finance agreement gives the PFA a power of attorney to cancel on default. After cancellation, the carrier returns unearned premium to the PFA, not the insured. Instalments go to the PFA's account. This creates a second payee type the gateway must verify, with its own fraud risk around changed bank details.

### Cited Findings
- **Power of attorney.** If the agreement contains a power of attorney to cancel, the policy "shall not be cancelled unless such cancellation is effectuated" under §576's conditions. — [NY Banking Law §576](https://www.nysenate.gov/legislation/laws/BNK/576)
- **Notice of intent to cancel.** The PFA must mail the insured at least 10 days' written notice of intent to cancel (plus 3 days for mailing), during which default can be cured, and copy the agent or broker. It then mails the insurer a notice of cancellation in the insured's name. — [NY Banking Law §576](https://www.nysenate.gov/legislation/laws/BNK/576)
- **Unearned premium.** The insurer must return gross unearned premiums, computed pro rata, to the PFA for the insured's account "within a reasonable time not to exceed sixty days". It may keep a minimum earned premium of the greater of 10% of gross premium or $60. — [NY Banking Law §576](https://www.nysenate.gov/legislation/laws/BNK/576)
- **Insurers may honour the PFA's power.** An insurer may honour a power of attorney to cancel given by an insured to an Art. 12-B licensee. — [DFS Banking Interpretation](https://www.dfs.ny.gov/legal/interpret/lo070222.htm)
- **Strict compliance.** Courts treat failure to comply with §576(1) as fatal to the cancellation. — [Matter of GEICO v Lopez, 2007](https://www.nycourts.gov/reporter/3dseries/2007/2007_06464.htm)
- **Producer duty to notify.** Producers must notify the PFA in writing (Banking Law §577-a(2)(a)) and are liable for actual damages if they fail to. — [NY Ins. Law §2120(d)](https://www.nysenate.gov/legislation/laws/ISC/2120)
- **Licensing.** Article 12-B of the Banking Law governs premium finance agencies, which DFS licenses. — [NY Banking Law Art. 12-B](https://nysenate.gov/legislation/laws/BNK/A12-B)

### Inferences
- **Typical flow.** The insured signs a PFA agreement and pays the down payment (often to the broker). The PFA funds the balance to the broker's premium account or straight to the carrier/wholesaler. The insured then pays monthly instalments to the PFA's lockbox or ACH.
- **Gateway checks:**
  - the PFA holds an active DFS licence
  - the instalment amount and due date match the signed finance agreement schedule
  - the PFA's bank details are unchanged since the agreement
  - a missed or blocked instalment triggers the 10+3-day cure-window alert, so the gateway's own block doesn't cause a policy cancellation
- **Fail-closed risk.** Because of the power of attorney, a gateway that fails closed on a legitimate instalment could put coverage at risk. Hold rules for PFA payments need escalation to a human within the cure window.

### Gaps
- No source found on typical large-commercial PFA terms (APR, down payment percentage) or on whether large brokers run affiliated PFAs. Not researched.
- No public DFS licence-lookup API for premium finance agencies was confirmed. DFS has a web licensee search, which was not tested.

---

## 5. Claims proceeds (large property losses)

### Takeaway
Property claim payments are made to the named insured and, subject to the mortgagee or loss-payee clause, are commonly issued jointly with the mortgagee or lender. Where a public adjuster (PA) is retained in NY, the insured can direct that the PA's fee be paid separately, but the PA can never be a payee for more than the contracted fee, which is capped at 12.5%. This gives the gateway checkable facts on inbound claim money: expected payee set, PA fee cap, and the mortgagee on the declarations.

### Cited Findings
- **Insurer duty to the mortgagee.** A mortgagee clause gives the mortgagee independent rights, and an insurer "before paying a claim, should ascertain whether it owes any obligation to the mortgagee". — [DFS OGC Opinion 05-09-08](https://www.dfs.ny.gov/insurance/ogco2005/rg050908.htm)
- **Mortgage clause conflicts.** IRMI commentary covers tensions between the property mortgage clause and fair-claims practices. — [IRMI: fair claims vs the property insurance mortgage clause](https://irmi.com/articles/expert-commentary/fair-claims-versus-the-property-insurance-mortgage-clause)
- **Direction to pay (11 NYCRR 25.12).** The insurer follows the insured's direction on payees, subject to loss payee or mortgagee interests. The PA may be named only at the insured's request and never for more than the PA's fee. — [Justia: 11 NYCRR 25.12](https://regulations.justia.com/states/new-york/title-11/chapter-ii/part-25/section-25-12); [Cornell: 11 NYCRR 25.13 exhibits](https://www.law.cornell.edu/regulations/new-york/11-NYCRR-25.13)
- **PA fee cap.** PA fees in NY are capped at 12.5% of the recovery. A supplemental claim may carry up to 20% if the aggregate fee stays within 12.5% of the total claim. — [DFS: adjusters, appraisers, umpires](https://www.dfs.ny.gov/consumers/disaster_flood/adjusters_appraisers_umpires)
- **When the PA can be on the check.** A DFS circular letter says the only time an insured can ask for a check payable to both insured and PA is at settlement. — [DFS Circular Letter 1993-17](https://www.dfs.ny.gov/industry_guidance/circular_letters/cl1993_17)
- **Check options (secondary source).** Form 4 options include: one check to the PA for the fee plus a separate check to insured and mortgagee for the balance; or a joint check to PA and insured for the fee. — [Open Exam Prep: NY direction to pay](https://open-exam-prep.com/study-guides/ny-public-adjuster/ny-practice-standards-ethics/ny-direction-to-pay-records)
- **Unsettled rule text.** A 2021 DFS amendment process debated two-party PA/insured checks, and the final adopted text was not confirmed. — [DFS 2021 amendment doc](https://www.dfs.ny.gov/system/files/documents/2021/07/rf10_a7_apc.pdf)

### Inferences
- **Inbound claim money.** The gateway can check that an incoming claim wire or check comes from the carrier named on the policy and references the right claim and policy number. It can also check that the payees match the policy's mortgagee/loss-payee schedule plus the insured.
- **Outbound PA fee.** If the agent pays a PA, the fee must be ≤12.5% of recovery and match the signed PA agreement filed with the insurer. The PA must hold an active DFS PA licence (checkable via NIPR or DFS).
- **Lender disbursement.** Commercial loan documents usually require claim proceeds above a threshold to go into a lender-controlled account for restoration draws. Payments out of that account (to contractors) are a further gateway point: draw request vs approved budget.

### Gaps
- No source found on how carriers pay large commercial property claims (wire vs check, partial or advance payments, lender escrow). The lender-escrow point is inferred from general CRE loan practice and not sourced here.
- The current adopted text of 11 NYCRR 25.12 (post-2021) was not confirmed.

---

## 6. Verification data sources and APIs

### Takeaway
Several free public web lookups exist:
- NAIC company search/CIS
- NIPR's free producer lookup and NPN search
- NY DFS licensee search
- ELANY eligible-insurer lists
- the NAIC Quarterly Listing of Alien Insurers (PDF)
- AM Best's free rating search

Very little is officially machine-queryable for free. NIPR PDB/Gateway API access needs a subscriber agreement. NAIC has no documented self-serve company API, and bulk data is licensed. AM Best data feeds are commercial. IVANS/ACORD AL3 is a licensed carrier-to-agency batch network, not an API an insured can call. For a hackathon, plan on cached or snapshotted lists plus a few scraped or mocked lookups.

### Cited Findings
- **NAIC.**
  - NAIC's public API posture is described as partner-gated, with no documented self-serve API; bulk regulatory data is licensed by contract via idp@naic.org.
  - A public JSON:API at content.naic.org exists, but the company search there returns a link to an interactive dashboard rather than structured fields.
  - NAIC assigns company codes to US risk-bearing entities. — [apis.io NAIC profile](https://apis.io/providers/naic/); [Parse.bot listing of content.naic.org API](https://parse.bot/marketplace/aa5b8426-9819-457e-86b1-50f7ee638bbf/content-naic-org-api); [NAIC industry page](https://content.naic.org/industry)
  - Unofficial scrapers exist for NAIC company and SBS licence lookups (e.g. Apify, priced per result). Whether NAIC sanctions them is unclear. — [Apify NAIC company search scraper](https://apify.com/brave_paradise/naic-company-search-scraper/api/cli)
- **NIPR.**
  - Producer Database (PDB) access requires completing the PDB access form and licence agreement, and API access goes through NIPR business development. No published pricing was found. — [NIPR subscriber services](https://nipr.com/subscriber-services); [NIPR products](https://nipr.com/node/8)
  - NIPR has a free NPN lookup page. — [NIPR NPN search](https://nipr.com/PacNpnSearch)
  - NIPR background from NAIC. — [NAIC CIPR on NIPR](https://content.naic.org/cipr_topics/topic_national_insurance_producer_registry_nipr.htm)
- **NAIC Quarterly Listing of Alien Insurers.**
  - Published by the NAIC International Insurers Department and limited to non-admitted alien insurers that meet the IID Plan of Operation. The NAIC says listing is not an endorsement.
  - The latest edition found is Edition 253 (1 Oct 2026), as a PDF.
  - Several states (e.g. IL, CA) require alien surplus lines insurers to be on it. — [NAIC Quarterly Listing Oct 2026 (PDF)](https://content.naic.org/sites/default/files/publication-qls-as-quarterly-alien-insurers-october-2026.pdf); [NAIC Quarterly Listing Jul 2026](https://content.naic.org/sites/default/files/publication-qls-as-quarterly-alien-insurers-july-2026.pdf); [NAIC model law chart CA-70](https://content.naic.org/sites/default/files/model-law-chart-ca-70-lists-of-approved-surplus-lines-insurers.pdf); [SLA California page](https://slacal.com/insurers/naic-quarterly-listing-of-alien-insurers)
- **ELANY.**
  - Publishes lists of Eligible NY E&S Insurers, No Longer Eligible NY E&S Insurers, and NY Admitted Insurers.
  - Also publishes market statistics (premium by insurer and by coverage).
  - No API was mentioned on the site. — [ELANY](https://www.elany.org)
- **AM Best.**
  - Free rating search at ratings.ambest.com. Each company has an AMB number and a disclosure page with financial strength rating, outlook and effective date (e.g. AMB #004778 AmTrust Insurance Co, A-).
  - Unrated entities are excluded by default. — [AM Best Rating Services](https://ratings.ambest.com/SearchResults.aspx); [AM Best disclosure example](https://ratings.ambest.com/DisclosurePDF.aspx?AMBNum=4778)
  - Agency management systems such as Vertafore Sagitta import AM Best ratings via a spreadsheet keyed on AMB number. — [Vertafore Sagitta: AM Best ratings import](https://help.vertafore.com/Sagitta/content/howto/workwithpolicies/surpluslines/ambestratingsimport.htm)
- **IVANS and ACORD.**
  - IVANS Download is a transport and clearinghouse network moving policy, claims and direct-bill commission data from carriers to agency management systems, typically as ACORD AL3 batch files. ACORD XML is the API-style alternative.
  - Carriers register agencies for download. — [Vertafore AMS360: IVANS Download](https://help.vertafore.com/AMS360/content/contextsensitive/download-integration/dlivans_download.htm); [Big I ACT: Connecting agents with download](https://independentagent.com/ACT/Pages/efficient/Download/Connecting%20Agents%20with%20Download.aspx); [Employers IVANS download FAQ](https://www.employers.com/assets/user/eaccess-faqs/employers-ivans-download-faq_final.pdf); [Applied: IVANS download insurers](https://www1.appliedsystems.com/globalassets/all-documents/resources/brochures-data-sheets/ivans-download-insurers_en-us.pdf)
  - Use of AL3 requires a signed ACORD licence agreement. — [Informatica: ACORD AL3](https://onlinehelp.informatica.com/IICS/dev/Admin/en/qq-iics-administrator_dsrepo/ACORD_AL3.html); [ACORD P&C standards](https://acord.org/standards-architecture/acord-data-standards/Property_Casualty_Data_Standards)

### Inferences
Access summary for a gateway build:

| Fact to check | Source | Free / public? | Machine-queryable? |
|---|---|---|---|
| Carrier exists, NAIC code, domicile, admitted states | NAIC Company Search / CIS; NY DFS company search | Free web | No official API; scrape or snapshot |
| Carrier eligible for NY E&S | ELANY Eligible Insurers list | Free web | List download/scrape; no API found |
| Alien (e.g. Lloyd's, Bermuda) insurer eligible | NAIC Quarterly Listing of Alien Insurers | Free PDF, quarterly | Parse PDF into a table |
| Producer/broker licensed in NY (incl. excess-line broker) | NIPR PDB; NIPR NPN lookup; NY DFS licensee search; ELANY broker licence pages | Lookups free; PDB/API paid by subscription | API via NIPR agreement only |
| Carrier financial strength | AM Best rating search (AMB #) | Free web, per company | Commercial data feeds only (unconfirmed pricing) |
| Policy/invoice data from carrier | IVANS / ACORD AL3/XML | Licensed, agency side | Yes, but only for agencies and carriers |
| Premium finance agency licence | NY DFS licensee search | Free web | Not confirmed |

- **Hackathon approach.** Ship a cached registry built from snapshots: an ELANY eligible list, a QLAI PDF parsed to CSV, a small NAIC-code table, and NIPR/DFS look-ups mocked with real data for the demo entities. Disclose this as "would use NIPR Gateway and NAIC licensed data in production".

### Gaps
- The NIPR Gateway/PDB price and turnaround were not found.
- No public NY DFS licensee-search API was confirmed.
- AM Best data-feed pricing and terms were not found.
- The format of the ELANY eligible list (downloadable CSV, HTML or PDF) was not confirmed.
- IVANS pricing, and whether an insured or a third party can get feeds, was not researched. It is probably available only to carriers and agencies.

---

## 7. Industry guidance to insureds on verifying payment instructions

### Takeaway
Broker guidance is consistent: treat any change to wire instructions as a red flag, and verify by calling a trusted number already on file, never a number in the email. Incoming "confirmation" calls and caller ID can be spoofed. Fraudulent invoices that copy a broker's branding but carry an individual's bank account are a known pattern. These rules map directly onto deterministic gateway checks.

### Cited Findings
- **Marsh McLennan Agency (business email compromise).** Always verify payment instructions by calling a trusted phone number, and treat requests to change wire instructions as a warning sign. — [Marsh McLennan Agency: Business email compromise](https://www.marshmma.com/us/insights/details/business-email-compromise.html)
- **Marsh invoice-manipulation guidance.** The typical scenario is an unexpected invoice received by email, seemingly from a company the client does business with. — [Marsh: invoice manipulation](https://affinity.marsh.com/motto/us/en/resource-center/invoice-manipulation.html)
- **Marsh Commercial (UK) notice.** A fraudulent invoice posed as Marsh Commercial, copied a colleague's signature, changed the contact details and showed an individual's bank account. — [Marsh Commercial notice](https://www.marshcommercial.co.uk/campaigns/email-hacking-notice)
- **Graham Company (a Marsh McLennan Agency firm) wire-transfer flyer.** Pause and call a trusted number before processing any payment. — [Graham Co wire transfer risk alert](https://admin.grahamco.com/i/content/Cyber/1553_Wire_Transfer_Risk_Alert_Flyer_COMP3.pdf)
- **Marsh 2016 social engineering paper.** Covers retail/wholesale practice on social engineering. — [Marsh: Social Engineering — Taking Stock (2016)](https://www.marsh.com/content/dam/marsh/Documents/PDF/US-en/Social%20Engineering%20Taking%20Stock-09-2016.pdf)
- **Incoming calls are not verification.** Fraudsters have called while posing as the client to "confirm" the fake instructions they just sent. — [Law Society of Scotland: payment fraud](https://lawscot.org.uk/members/journal/issues/vol-61-issue-10/payment-fraud-take-five/)
- **Caller ID can be spoofed.** — [Colorado Bar: avoiding financial fraud](https://cl.cobar.org/departments/avoiding-financial-fraud/)
- **Coverage gaps.** Wire-fraud losses often fall between cyber and crime coverage. — [Insurance Business: wire fraud gaps](https://www.insurancebusinessmag.com/us/news/claims/wire-fraud-exposes-the-gaps-between-cyber-and-crime-coverage-595126.aspx)

### Inferences
Gateway rules taken directly from this guidance:
1. **Payee master record.** Beneficiary name, account and bank must match a payee record verified out of band, with the call-back logged, its date and the verifier recorded.
2. **Changed bank details.** Any change triggers a hold, a call-back to the number on file from before the change, and a cooling-off period.
3. **Individuals blocked.** Block a beneficiary that is an individual when the invoice issuer is a broker or carrier.
4. **Email-domain checks.** Block when the invoice's sending domain doesn't match the broker's known domain, or the domain is newly registered.
5. **Invoice matching.** Block an amount or policy number that has no matching binder.
6. **No new payees under urgency.** An urgent tone or a "new bank" note never creates a new payee.

### Gaps
- No Aon, WTW or Gallagher client invoice wording on wire fraud was retrieved; only Marsh-family sources were found.
- No industry statistics found on how often wire fraud hits commercial premium payments specifically.
