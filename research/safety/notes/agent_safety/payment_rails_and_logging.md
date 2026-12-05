# Payment-rail reversibility and tamper-evident audit logging (with MongoDB Atlas specifics) — evidence for "Ceiling"

Research date: 5 December 2026. US rails only. Each fact carries an inline source. Where a source is secondary or sources conflict, that is stated. Atlas command and API syntax that I did not verify against a doc page is labelled "unverified" in Inferences.

---

## A1. Fedwire Funds and domestic wires: finality under UCC 4A / Regulation J, recall, and recall success rates

### Takeaway
A Fedwire payment is final and irrevocable as soon as it is credited to, or sent to, the receiving bank. After the beneficiary's bank accepts the order, the sender cannot cancel it on its own. Recovery relies on the beneficiary bank's cooperation or an FBI freeze. In 2025 the freeze process recovered only 58% of targeted funds, and recovery depends on reporting fast. Wires belong at Irreversibility 3.

### Cited Findings
- Fedwire finality: "Payment to the receiving participant over the Fedwire Funds Service is final and irrevocable when the amount of the payment order is credited to the receiving participant's account or when the payment order is sent to the receiving participant, whichever is earlier." — [Federal Reserve, Fedwire Funds core principles](https://www.federalreserve.gov/paymentsystems/fedfunds_coreprinciples.htm)
- The Fed also describes the credit to the receiving participant's master account as being in central bank money and final and irrevocable, and points to Operating Circular 6 for the terms. — [Federal Reserve, Fedwire Funds Service about page](https://www.federalreserve.gov/paymentsystems/fedfunds_about.htm)
- Regulation J Subpart B (12 CFR Part 210) sets the terms under which Reserve Banks receive and deliver payment orders over Fedwire and incorporates UCC Article 4A. § 210.26 defines "actually and finally collected funds" by reference to payments that are "final and irrevocable." — [eCFR 12 CFR Part 210](https://www.ecfr.gov/current/title-12/chapter-II/subchapter-A/part-210); [Federal Reserve commentary on Regulation J](https://www.federalreserve.gov/frrs/regulations/commentary-on-regulation-j.htm)
- UCC § 4A-211(b): a cancellation or amendment works only if the receiving bank gets it "at a time and in a manner affording the receiving bank a reasonable opportunity to act on the communication before the bank accepts the payment order." — [LII, UCC 4A-211](https://www.law.cornell.edu/ucc/4A/4A-211)
- UCC § 4A-211(c): after acceptance, cancellation is not effective unless the receiving bank agrees or a funds-transfer system rule allows it. Once the **beneficiary's bank** has accepted, cancellation is not effective unless the order was unauthorized, or a sender's mistake produced (i) a duplicate order, (ii) payment to a beneficiary not entitled to it, or (iii) an overpayment. Even then, the bank recovers from the beneficiary only "to the extent allowed by the law governing mistake and restitution." — [LII, UCC 4A-211](https://www.law.cornell.edu/ucc/4A/4A-211)
- The FBI IC3 Recovery Asset Team (RAT) was set up in February 2018 to work with banks to freeze funds that victims sent to domestic accounts "under fraudulent pretenses." Victim guidance: "Contact the originating Financial Institution as soon as fraud is recognized to request a recall or reversal as well as a Hold Harmless Letter or Letter of Indemnity," then file at ic3.gov. — [IC3 Domestic Financial Fraud Kill Chain brochure (PDF)](https://www.ic3.gov/Outreach/Brochures/IC3-FFKC_Domestic.pdf)
- D-FFKC results for 1 Jan to 31 Dec 2025: 3,574 incidents, $832,965,941 in losses, $507,042,623 frozen, **61% recovery rate** (domestic only). — [IC3 D-FFKC brochure](https://www.ic3.gov/Outreach/Brochures/IC3-FFKC_Domestic.pdf)
- 2025 IC3 annual report, all FFKC actions as reported by secondary coverage: about 3,900 incidents, about $1.16B in attempted theft, $679,013,183 frozen, a **58%** success rate ($507.0M domestic and $172.0M international). — [Help Net Security, 7 Apr 2026](https://helpnetsecurity.com/2026/04/07/online-crime-financial-losses-fbi-report); [Adams and Reese summary](https://www.adamsandreese.com/the-ledger/fbi-releases-2025-internet-crime-report-key-takeaways-for-the-payments-industry); primary: [2025 IC3 Report PDF](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf) (I did not open the PDF myself)
- 2024: RAT froze about $561.6M across 3,020 cases, a **66%** success rate. 2023: $538.39M frozen on 3,008 incidents, a **71%** success rate. — [TRM Labs on the 2024 IC3 report](https://www.trmlabs.com/resources/blog/a-record-breaking-year-for-cybercrime-key-findings-from-the-fbis-2024-ic3-report-k1c94); primary: [2024 IC3 Report PDF](https://ic3.gov/AnnualReport/Reports/2024_IC3Report.pdf)
- Funds frozen by RAT were only about 4.3% of total reported losses in 2023. — secondary, via [TRM Labs / IC3 coverage](https://www.trmlabs.com/resources/blog/a-record-breaking-year-for-cybercrime-key-findings-from-the-fbis-2024-ic3-report-k1c94)

### Inferences
- For the pitch, a successful wire freeze is a best-case, law-enforcement-assisted outcome. Even then, about 4 in 10 targeted dollars were not frozen in 2025, and freezes need the victim to notice and report quickly. Freezing is also not the same as getting the money back.
- The FFKC success rate is falling (71% in 2023, 66% in 2024, 58% in 2025) while the dollars involved rise. That supports treating wires as the top irreversibility tier.
- In UCC 4A terms, the agent's only safe window is **before the sender's own bank accepts or executes** the order. That is why the gateway must decide before release, not after.

### Gaps
- Domestic FFKC eligibility thresholds. I recall them as roughly "wire, ≥$50,000, reported within 72 hours," but I could not extract them from the brochure PDF and found no primary text. Do not cite them without checking.
- I did not retrieve the operative text of Reg J § 210.31 or Operating Circular 6. The finality quote above comes from the Fed's core-principles page.
- CHIPS finality rules were not researched.

---

## A2. ACH: Nacha return windows, reversal rules, and 2026 fraud-monitoring rules

### Takeaway
An originator can pull back an ACH credit only through a "reversal." Reversals are allowed only for listed errors (duplicate, wrong receiver, wrong amount, wrong date, and a narrow payroll case), must be sent within 5 banking days of settlement, and can still be returned by the receiving bank. Fraud-induced payments such as BEC are not a listed reason. Most returns are due within 2 banking days, and unauthorized consumer debits get 60 days. From March and June 2026, Nacha requires originators to run risk-based fraud monitoring. ACH credits fit Irreversibility 2: harder to undo than a draft, easier than a wire, and only within a short window.

### Cited Findings
- **Permissible reversal reasons:** duplicate entry, incorrect receiver, incorrect dollar amount, certain PPD credits tied to termination or separation from employment, and, added by the 2021 rule, a "wrong date" error (a debit that settles earlier than intended or a credit that settles later than intended). — [Nacha, Reversals and Enforcement](https://www.nacha.org/rules/reversals-and-enforcement)
- **Reversal window:** the reversal must be available to the RDFI "within 5 banking days following the Settlement Date of the Erroneous Entry." — [Nacha, Reversals and Enforcement](https://www.nacha.org/rules/reversals-and-enforcement)
- **Improper reversals:** a reversal sent for any unlisted reason, because the originator failed to fund the original entry, or outside the time window is improper and can lead to a rules enforcement proceeding. RDFIs can return improper reversals with R11 for consumer accounts (60-day extended window, Written Statement of Unauthorized Debit required) or R17 for non-consumer accounts (by opening of business on the 2nd banking day after settlement). The Reversals rule took effect 30 June 2021 and the Enforcement rule on 1 January 2021. — [Nacha, Reversals and Enforcement](https://www.nacha.org/rules/reversals-and-enforcement)
- **Standard return window:** most returns must reach the ODFI by the 2nd banking day after settlement. — [Plaid, ACH return codes guide](https://plaid.com/en-eu/resources/ach/ach-return/) (secondary); [Nacha, Differentiating Unauthorized Return Reasons](https://www.nacha.org/rules/differentiating-unauthorized-return-reasons)
- **Extended window for unauthorized consumer debits (R10/R11):** the entry must reach the ODFI "no later than the opening of business on the banking day following the 60th calendar day" after settlement, and the RDFI must obtain a Written Statement of Unauthorized Debit. — [Nacha, Differentiating Unauthorized Return Reasons](https://www.nacha.org/rules/differentiating-unauthorized-return-reasons); see also [Nacha, "Which 60 Days Is It?"](https://www.nacha.org/news/which-60-days-it-understanding-different-periods-regulation-e-and-nacha-rules)
- Corporate SEC codes (CCD/CTX) to non-consumer accounts carry only the standard 2-banking-day right of return. Plaid lists R05 as the extended-window code for CCD/CTX debits posted to *consumer* accounts. — [Plaid, ACH return codes](https://plaid.com/en-eu/resources/ach/ach-return/) (secondary)
- **2026 fraud-monitoring rule, Phase 1, effective 20 March 2026:** applies to all ODFIs and to non-consumer Originators, TPSPs and TPSs with 2023 ACH origination volume of 6 million or more. Each must "establish and implement risk-based processes and procedures" reasonably intended to identify entries suspected of being unauthorized or authorized under False Pretenses, and review them at least annually. The rule does not require screening every entry or monitoring before processing. — [Nacha, Fraud Monitoring Phase 1](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-1); [Nacha news, 20 Mar 2026](https://www.nacha.org/news/new-nacha-risk-management-rules-now-effect)
- **Phase 2:** removes the volume threshold so that all remaining non-consumer Originators, TPSPs and TPSs are covered. **Date conflict:** Nacha's Phase 1 and Phase 2 rule pages say **19 June 2026**. Regions Bank and Nacha's "new rules" page say **22 June 2026**. — [Nacha, Fraud Monitoring Phase 2](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-2); [Regions](https://www.regions.com/commercial-banking/treasury-management/managing-payments/nacha-rule-changes); [Nacha new rules](https://www.nacha.org/rules/new)
- **"False Pretenses"** means "the inducement of a payment by a Person misrepresenting" its identity, its authority to act for another, or its ownership of the account to be credited. Nacha says this covers BEC, vendor impersonation and payroll impersonation, but not scams over fake or poor-quality goods. — [Nacha, Fraud Monitoring Phase 1](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-1)
- A separate RDFI-side credit-monitoring rule has its own phases and uses a 10-million receipt-volume threshold. — [WebSearch summary of Nacha pages](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-1) (secondary characterization)

### Inferences
- Vendor-impersonation BEC is the core AP threat, and it is **not** a permissible reversal reason. If an agent pays a fraudster's account because of a spoofed bank-details change, the reversal route is weak. A reversal is also just a debit to the receiving account, so it fails once the funds are withdrawn.
- Ceiling maps directly onto Nacha's 2026 obligation for non-consumer originators: risk-based processes to spot False-Pretenses entries, reviewed annually. Every business that originates ACH has been in scope since June 2026. Scoring and logging each payment action is a concrete, auditable control of that kind.

### Gaps
- I did not read Nacha's full Operating Rules (they sit behind a subscription), so the R-code timeframes come from Nacha summary pages plus Plaid.
- A May 2026 Nacha proposal on extended-return deadlines exists ([PDF](https://www.nacha.org/index%2ephp/system/files/2026-05/Proposed%20Modifications%20to%20the%20Rules_2.pdf)). I did not confirm whether it has been adopted.

---

## A3. Instant payments (RTP and FedNow): irrevocability and request-for-return

### Takeaway
Both RTP and FedNow settle in seconds, finally and irrevocably, and neither supports reversals. The only tool is a bank-to-bank "Request for Return of Funds" (ISO 20022 camt.056). The receiving bank can refuse it (camt.029), and it moves no money by itself. Instant payments belong at Irreversibility 3, arguably worse than wires because the 24/7, seconds-to-settle timing leaves no window to intervene.

### Cited Findings
- RTP: "Sending financial institutions are not able to revoke or recall a payment once it has been submitted to the RTP network. Settlement is final and irrevocable." Exceptions are defined in the RTP Rules. — [The Clearing House RTP landing page](https://view.ceros.com/vox-global/tch-rtp-landing-page-1) (marketing; the rulebook was not reviewed)
- RTP provides a Request for Return of Funds (camt.056) and a Response to Request for Return of Funds (camt.029) as bank-to-bank messages for errant and fraudulent payments. — [TCH RTP technical documentation](https://theclearinghouse.org/payment-systems/rtp/technical-documentation)
- The return response is non-monetary. Any actual return of funds is a separate new credit transfer. Neither network supports reversals. — [Cross River RTP docs](https://docs.crossriver.com/Content/Payments/RTP/RTPAPIs/InstPmntRequestResponseCodes.htm) (bank-partner documentation)
- FedNow: the operating procedures have a section titled "Return Request (camt.056) and Payment Return (pacs.004)." The current version, file-dated 13 Oct 2026, is at — [FedNow Service Operating Procedures (PDF)](https://www.frbservices.org/wp-content/uploads/101326-fednow-service-operating-procedures.pdf)
- A Federal Reserve ISO 20022 FAQ says a camt.056 requests return of a previously settled payment, and the recipient answers with a camt.029, which can be a refusal. — [FRB Services ISO 20022 format FAQ](https://frbservices.org/resources/financial-services/wires/faq/iso-20022/format)
- FedNow payments "are designed to be irrevocable and there is no mechanism for the originator or receiving bank to unilaterally claw back the funds." A return request can be ineffective if the beneficiary has already withdrawn the funds. — [NCLC letter to the Federal Reserve, 2022](https://www.nclc.org/wp-content/uploads/2022/09/FedNow_fraud_ltr.pdf) (advocacy source, describing Fed design)
- FedNow and RTP are not interoperable. — [Cross River / search synthesis](https://docs.crossriver.com/Content/Payments/RTP/RTPOverview.htm)

### Inferences
- The asymmetry is the argument for a pre-execution gate: settlement takes seconds, while recovery depends on the other bank and the customer agreeing to give the money back.

### Gaps
- I could not verify the exact FedNow operating-procedures wording on whether the receiving bank is obliged to answer or honor a camt.056.
- I did not read the RTP Operating Rules' list of "limited exceptions."

---

## A4. Card / virtual card payments, chargebacks, and cheques / positive pay

### Takeaway
Card payments, including B2B virtual cards, are the most reversible rail an AP agent will use. Network dispute rights generally run about 120 days for Visa. Cheques can be stopped before they are paid, and positive pay lets the payer reject unmatched items before they clear. Both fit Irreversibility 1–2.

### Cited Findings
- Visa's cardholder dispute window is commonly 120 days, counted from the transaction date or the expected delivery or service date depending on the reason code. Some future-delivery cases extend up to 540 days from purchase. — [Chargebacks911, Visa time limits](https://chargebacks911.com/chargeback-rules/chargeback-time-limits/visa-chargeback-time-limit/); [ClearSale](https://www.clear.sale/blog/understanding-visa-chargeback-time-limits) (secondary; Visa Core Rules not reviewed)
- Merchant response windows are reported as 20 or 30 days depending on the source. The sources conflict. — [ClearSale](https://clear.sale/blog/what-is-the-time-limit-on-chargebacks); [Chargebacks911](https://chargebacks911.com/chargeback-time-limit/)
- J.P. Morgan's commercial-card (PaymentNet) dispute procedures list the Visa timeframe in a table. I could not read the full table. — [J.P. Morgan PaymentNet help](https://www.paymentnet.jpmorgan.com/help/ch/PNet4_User_Guide/PNet4_UG_Transactions/Following_Dispute_Procedures.htm)
- **Positive pay:** the bank matches presented cheques against the issuer's "issue file," and mismatches (amount, no issue record, payee) become exceptions for the customer to decide by a cutoff. Undecided exceptions fall to a default pay or return decision. **Payee positive pay** also matches the payee name, which defeats altered-payee fraud. — [Corpay, positive pay](https://www.corpay.com/fr-CA/resources/blog/positive-pay); [Huntington/Cadence Business Security Suite](https://www.huntington.com/landing-pages/cadencebank/treasury-management/tm-integration-center/business-security-suite); [U.S. Bank payment fraud solutions guide](https://www.usbank.com/dam/documents/pdf/corporate-and-commercial-banking/payment-fraud-solutions-guide-FINAL.pdf)
- **ACH controls:** ACH positive pay holds any debit not on an authorized list. An ACH debit block rejects all debits. ACH debit filters allow only specific company IDs. — [Corpay, positive pay](https://www.corpay.com/fr-CA/resources/blog/positive-pay); [Eastern Bank ACH Positive Pay guide](https://www2.easternbank.com/media/15861)

### Inferences
- Paying a supplier by virtual card moves fraud risk toward the card network's dispute process. It is the safest rail for an autonomous agent, but suppliers often refuse cards or charge a fee for them.
- A cheque is reversible only until it is paid. Stop-payment and positive-pay decisions must happen before the bank's daily exception cutoff, so a cheque is Irreversibility 2 rather than 1.

### Gaps
- No primary Visa or Mastercard commercial-card dispute rules were reviewed. Commercial and B2B card dispute rights can differ from consumer rights (for example, Reg Z protections do not apply to business cards). That needs a primary source.
- UCC 4-403 stop-payment rules (14 days oral, 6 months written) were not researched in this session and come from memory only, so do not cite them without checking.

---

## A5. Suggested Irreversibility mapping (1–3) by rail and action

### Takeaway
3 = settles finally within seconds or hours, with recall only by the counterparty's consent or a law-enforcement freeze (wire, RTP, FedNow). 2 = a short, rule-bound unwind window (ACH credit reversal within 5 banking days for listed errors only; cheques before payment; scheduled-but-unreleased payments). 1 = reversible inside the company's own systems, or covered by strong dispute rights (drafts, holds, card payments).

### Cited Findings
- Wire: final when credited or sent; cancellation after beneficiary-bank acceptance only for unauthorized orders or listed mistakes; FBI freeze success 58% in 2025. — [Federal Reserve](https://www.federalreserve.gov/paymentsystems/fedfunds_coreprinciples.htm); [UCC 4A-211](https://www.law.cornell.edu/ucc/4A/4A-211); [Help Net Security](https://helpnetsecurity.com/2026/04/07/online-crime-financial-losses-fbi-report)
- RTP/FedNow: final and irrevocable; only a refusable camt.056 request. — [TCH](https://view.ceros.com/vox-global/tch-rtp-landing-page-1); [FRB FAQ](https://frbservices.org/resources/financial-services/wires/faq/iso-20022/format)
- ACH credit: reversal within 5 banking days for listed errors only; False Pretenses (BEC) is not a listed reason. — [Nacha Reversals](https://www.nacha.org/rules/reversals-and-enforcement); [Nacha Fraud Monitoring Phase 1](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-1)
- Cards: dispute window of about 120 days (Visa). — [Chargebacks911](https://chargebacks911.com/chargeback-rules/chargeback-time-limits/visa-chargeback-time-limit/)

### Inferences (proposed scoring table for the gateway)
| Action | Score | Justification (cite the row's sources above) |
|---|---|---|
| Release Fedwire / domestic wire | **3** | Final on credit or send; recall needs beneficiary-bank consent (UCC 4A-211(c)); FBI freeze recovers 58–61% at best |
| Send RTP / FedNow instant credit | **3** | Final and irrevocable in seconds, 24/7; camt.056 can be refused |
| International wire (SWIFT) | **3** | Same as wire, plus cross-border recovery (FFKC international froze only $172M in 2025) |
| Change a supplier's bank details | **3 (by consequence)** | Easy to undo in the system, but it decides where every later irreversible payment goes; BEC vendor impersonation falls under "False Pretenses" |
| Release ACH credit (same-day or next-day) | **2** | 5-banking-day reversal, listed errors only; fails if funds are withdrawn; BEC not a listed reason |
| Issue cheque | **2** | Stop payment or positive-pay return possible before presentment; final once paid |
| Schedule a payment (not yet released to bank) | **2** | Can be cancelled until the bank accepts it (UCC 4A-211(b)); risk rises as the cutoff nears |
| Pay by virtual card | **1** | Network dispute rights (about 120 days for Visa) |
| Draft payment, approve invoice match, flag for review, hold | **1** | Internal state only |

- Optional modifier: raise any score by one level (capped at 3) when the beneficiary account is new or changed in the last N days, since that is the BEC pattern behind most RAT cases.

### Gaps
- The "supplier bank-detail change = 3" row is a design judgement, not a rule-based fact.

---

## B1. Hash-chained / tamper-evident logs: concept, precedents, verification

### Takeaway
A tamper-evident log does not stop deletion or edits. It makes any change detectable. Each entry commits to its predecessor by hash, or the log is a Merkle tree, and the latest root or head hash is published or signed somewhere the logger cannot rewrite. Certificate Transparency (RFC 6962, later RFC 9162) and Crosby & Wallach (USENIX Security 2009) are the standard precedents.

### Cited Findings
- Crosby & Wallach, "Efficient Data Structures for Tamper-Evident Logging," 18th USENIX Security Symposium, Montreal, 2009 (Rice University). It proposes a tree-based "history tree" (a Merkle binary tree with events on the leaves) that is "logarithmic for all auditing and lookup operations." The threat model is an **untrusted logger**. The paper stresses that a tamper-evident log "requires frequent auditing." It compares the design with hash chains and skip lists, which cost linear time to audit. — [USENIX paper page](https://www.usenix.org/conference/usenixsecurity09/technical-sessions/presentation/efficient-data-structures-tamper-evident); [author slides](https://static.usenix.org/events/sec09/tech/slides/crosby.pdf)
- RFC 9162, "Certificate Transparency Version 2.0" (Experimental, December 2021, obsoletes RFC 6962): "A log is a single, append-only Merkle Tree of submitted certificate and precertificate entries." **Inclusion proofs** (audit paths) prove that an entry is in the tree. "Merkle consistency proofs prove the append-only property of the tree," showing that a newer tree extends an older one without rewriting history. Logs periodically sign a **Signed Tree Head (STH)** that binds tree size and root hash. — [RFC 9162](https://datatracker.ietf.org/doc/html/rfc9162)
- CT's purpose is to let anyone "audit certification authority (CA) activity" and "audit the certificate logs themselves." — [RFC 9162](https://datatracker.ietf.org/doc/html/rfc9162)

### Inferences (how verification would work in Ceiling)
- **Per-entry hash chain:** `entry_hash = SHA-256(canonical_json(entry_without_hash) || prev_hash)`, plus a monotonically increasing `seq` with a unique index on `seq`. A verifier walks from genesis and recomputes each hash. Any edit, deletion, or reorder breaks the chain at that point.
- **The weak spot of a bare chain** is truncation or a full rewrite by someone holding write access. Their fix, as in CT and Crosby & Wallach, is **external anchoring**: periodically publish `(seq, head_hash)`, ideally signed by a gateway key the agent never holds, to places outside the Atlas project. Options include a separate store with object lock, a public Git commit or gist, an RFC 3161 timestamp authority, the demo screen, or emailing the head to the judges. A rewrite then cannot match an already-published head.
- Demo script: tamper with one Atlas document using an admin account, then run `verify()` and show the exact `seq` where the chain breaks. That demonstrates tamper-*evidence* concretely.

### Gaps
- I did not fetch the full Crosby & Wallach paper, so its benchmark numbers are not verified.
- I did not research RFC 3161 timestamping services or AWS S3 Object Lock as anchors in this session.

---

## B2. Regulatory WORM / log-protection requirements (SEC 17a-4, FINRA, SOX, PCI DSS)

### Takeaway
Regulators accept either physical WORM storage or, since the SEC's 2022 amendments, a complete time-stamped **audit trail** that lets the original record be recreated after any change. PCI DSS asks that logs be protected from modification and that change detection be in place. A hash-chained, insert-only log with external anchors fits the "audit trail plus change detection" model better than a claim of true WORM.

### Cited Findings
- SEC amended Rule 17a-4 (broker-dealers) and adopted parallel changes to Rule 18a-6 (security-based swap entities) in Release 34-96034, adopted October 2022 and published in the Federal Register on 3 November 2022. Effective **3 January 2023**. Compliance date for 17a-4 is **3 May 2023**; for 18a-6 it is 3 November 2023. — [Federal Register 87 FR (3 Nov 2022)](https://www.govinfo.gov/content/pkg/FR-2022-11-03/html/2022-22670.htm); [SEC release PDF](https://www.sec.gov/rules/final/2022/34-96034.pdf); [SEC FAQ](https://www.sec.gov/tm/faq-rule-amendments-broker-dealer-security-based-swap)
- The amendments added an **audit-trail alternative** to the WORM requirement for electronic records. WORM remains available for firms that want to keep using it. — [Mayer Brown, Oct 2022](https://www.mayerbrown.com/en/perspectives-events/publications/2022/10/sec-adopts-amendments-to-electronic-recordkeeping-requirements-for-broker-dealers-and-security-based-swap-entities); [Davis Polk](https://www.davispolk.com/index%2Ephp/insights/client-update/crawling-modernity-sec-amends-worm-recordkeeping-requirements-broker-dealers); [SEC release](https://www.sec.gov/rules/final/2022/34-96034.pdf)
- PCI DSS v4.0.1, **10.3.2**: audit log files are protected from modification by individuals. The assessor checks access controls, physical segregation and/or network controls. — [WithPCI 10.3.2](https://withpci.pages.dev/requirements/10/10.3/10.3.2); [PCI DSS v4.0.1 PDF](https://www.middlebury.edu/sites/default/files/2025-01/PCI-DSS-v4_0_1.pdf)
- PCI DSS v4.0.1, **10.3.3**: logs are promptly backed up to a secure, central, internal log server or other media that is difficult to modify. — [Ampcus summary](https://www.ampcuscyber.com/blogs/pci-dss-requirement-10/); [PCI DSS v4.0.1 PDF](https://www.middlebury.edu/sites/default/files/2025-01/PCI-DSS-v4_0_1.pdf)
- PCI DSS v4.0.1, **10.3.4**: "File integrity monitoring or change-detection mechanisms is used on audit logs to ensure that existing log data cannot be changed without generating alerts." — [Cloudaware 10.3.4](https://ce.prod.cloudaware.com/frameworks/pci-dss-v4.0.1/10/03/04)
- Numbering note: older v3.2.1-era material numbers log protection as 10.5.x. Check the v4.0.1 PDF before citing. — [KirkpatrickPrice](https://audit.kirkpatrickprice.com/videos/pci-v4-0-10-2-1-audit-logs-are-enabled-and-active)

### Inferences
- The audit-trail wording is a good fit for the pitch. From memory of the rule text, which should be verified in the SEC release, the alternative requires a time-stamped trail of all modifications and deletions and who made them, in a way that "will permit re-creation of the original record if it is modified or deleted." An insert-only collection where corrections are new entries, chained by hash and anchored externally, satisfies the spirit of this. PCI 10.3.4's "cannot be changed without generating alerts" maps onto hash-chain verification plus Atlas database auditing.
- Ceiling is not a broker-dealer. Cite 17a-4 as the regulatory benchmark for what "unalterable" means in practice, not as a requirement that applies to Ceiling.

### Gaps
- I did not retrieve the exact 17a-4(f)(2)(i)(A) audit-trail text. The quote above is from memory and must be verified in the [SEC release](https://www.sec.gov/rules/final/2022/34-96034.pdf).
- FINRA Rule 4511 (6-year default retention, 17a-4 format) was not researched in this session.
- SOX (Section 802 / 18 U.S.C. § 1519–1520, and SEC Rule 2-06 of Regulation S-X with 7-year retention of audit workpapers) was not researched. Those details are from memory and need sources before use.

---

## B3. MongoDB Atlas: insert-only custom role, database auditing, Backup Compliance Policy, capped collections

### Takeaway
In Atlas, create a project-level **custom database role** that grants only `INSERT` and `FIND` on `<db>.audit_log` and assign it to the gateway's database user. With no `UPDATE`, `REMOVE`, `DROP_COLLECTION`, `COLL_MOD`, `RENAME_COLLECTION_SAME_DB` or `CONVERT_TO_CAPPED`, that user cannot change or delete log entries. **Database Auditing** records every write attempt against the log (including failed `authCheck`s). The **Backup Compliance Policy** stops any user, Project Owners included, from deleting snapshots or shortening their retention without MongoDB Support. All of these need dedicated clusters (M10+), not Free or Flex.

### Cited Findings
**Custom roles**
- UI path: Project → **Security → Database & Network Access → Custom Roles → Add New Custom Role**. Set the Custom Role Name, choose actions under *Collection Actions* / *Database Actions and Roles* / *Global Actions and Roles*, then enter the **Database** and **Collection** (or "Apply to any database/collection"), then **Add Custom Role**. The Collection field "is required for all roles and actions under Collection Actions." — [Atlas: Configure Custom Database Roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)
- Creating roles requires Organization Owner, Project Owner, or Project Database Access Admin. — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)
- Roles must be managed through the Atlas UI, CLI, Admin API or a supported integration. "Otherwise, Atlas rolls back any role modifications." So `db.createRole()` from a driver will not stick. — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)
- CLI: `atlas customDbRoles create <roleName> [options]` (plus `list`, `describe`, `update`, `delete`). Admin API: "Create One Custom Role" (`createGroupCustomDbRoleRole`). — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/); [Admin API v2 operation](https://www.mongodb.com/docs/api/doc/atlas-admin-api-v2/operation/operation-creategroupcustomdbrolerole)
- **Exact API action enum names** (passed in `actions.action`): Query and Write: `FIND`, `INSERT`, `UPDATE`, `REMOVE`, `BYPASS_DOCUMENT_VALIDATION`, `BYPASS_DEFAULT_MAX_TIME_MS`, `USE_UUID`. Database Management: `CREATE_COLLECTION`, `CREATE_INDEX`, `DROP_COLLECTION`, `ENABLE_PROFILER`. Change Stream: `CHANGE_STREAM`. Server Administration: `COLL_MOD`, `COMPACT`, `CONVERT_TO_CAPPED`, `DROP_DATABASE`, `DROP_INDEX`, `RE_INDEX`, `RENAME_COLLECTION_SAME_DB`, `SET_USER_WRITE_BLOCK`, `BYPASS_USER_WRITE_BLOCK`. Custom-role actions are "a subset of the privilege actions available for built-in roles." — [Atlas custom role actions reference](https://www.mongodb.com/docs/atlas/reference/custom-role-actions/)
- Lowercase equivalents in the MongoDB manual are `find`, `insert`, `update`, `remove`. — [MongoDB privilege actions](https://www.mongodb.com/docs/manual/reference/privilege-actions/)
- **Roles are additive:** "If you assign multiple roles to a user and those roles grant conflicting permissions for an object, Atlas honors the highest permissions within any role." — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)
- "Apply to any database" also grants permissions on `admin`, `local`, `config` and `__mdb_internal_`, and MongoDB does not recommend writes there. Limits: 20 custom roles per user and 100 per project by default (can be raised to 1400). — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)

**Database auditing**
- Not available on Free or Flex clusters. UI path: Project → Security → **Database & Network Access → Advanced → Database Auditing** toggle, then choose users/roles and actions, or supply a custom JSON filter. CLI: `atlas auditing update` / `atlas auditing describe`. — [Atlas: Set Up Database Auditing](https://www.mongodb.com/docs/atlas/database-auditing/)
- `authCheck` covers CRUD (`find`, `insert`, `update`, `delete`...). Failed attempts are logged by default. Successful CRUD is logged only if **auditAuthorizationSuccess** is on, which carries a warning: "you might severely impact cluster performance." — [Atlas database auditing](https://www.mongodb.com/docs/atlas/database-auditing/)
- Example filter for write attempts: `{"atype":"authCheck","param.command":{"$in":["insert","update","delete"]}}`. — [Atlas database auditing](https://www.mongodb.com/docs/atlas/database-auditing/)
- Audit logs can be downloaded through MongoDB Logs or the Logs API, and a guide exists for pushing logs to AWS S3. — [Atlas database auditing](https://www.mongodb.com/docs/atlas/database-auditing/)

**Backup Compliance Policy (WORM-like backups)**
- Once enabled, "no user, regardless of role" can: delete a backup snapshot; shorten a snapshot's retention after it is taken; disable Cloud Backup; lower per-cluster backup policy below the minimum; shrink the continuous-backup restore window, delete policy items, or disable PIT (if required) without MongoDB Support; or delete a project while snapshots exist. — [Atlas Backup Compliance Policy](https://www.mongodb.com/docs/atlas/backup/cloud-backup/backup-compliance-policy/)
- Disabling it requires the named **security or legal representative** to open a support case and "complete an extensive verification process." After MongoDB Support approves, a Project Owner can disable it. The exception is an empty project, where an Org or Project Owner can disable it directly. — [Atlas BCP](https://www.mongodb.com/docs/atlas/backup/cloud-backup/backup-compliance-policy/)
- Applies to **M10+ dedicated clusters only**. Configuring it requires Project Owner. Configure via Project Settings → Backup Compliance Policy toggle, CLI `atlas backups compliancePolicy enable`, or Admin API `updateGroupBackupCompliancePolicy`. Changes are recorded in the Project Activity Feed. The doc never uses the term "WORM"; it is a policy-enforced deletion block. — [Atlas BCP](https://www.mongodb.com/docs/atlas/backup/cloud-backup/backup-compliance-policy/)

**Capped collections (not recommended for this purpose)**
- A capped collection overwrites its oldest documents when full ("old log entries are automatically overwritten"). It cannot be sharded or written in transactions. MongoDB generally recommends TTL indexes over capped collections and advises against updates. The doc does not say capped collections are immutable. — [MongoDB capped collections](https://www.mongodb.com/docs/manual/core/capped-collections/)

### Inferences
- **Do not use a capped collection for the audit log.** Silent overwriting of old entries is the opposite of what an audit log needs.
- An insert-only role cannot overwrite an entry with the same `_id` (an insert of a duplicate `_id` fails with a duplicate-key error). Without `UPDATE` the gateway also cannot `replaceOne` or upsert. Add a unique index on `seq` so that a forked chain cannot be inserted.
- Put a `$jsonSchema` validator on `audit_log` that requires `seq`, `prev_hash`, `entry_hash`, `ts`, `decision` and `scores`. Because neither app user has `COLL_MOD` or `BYPASS_DOCUMENT_VALIDATION`, neither can loosen the validator.
- **Unverified syntax** (check before the demo): CLI `atlas customDbRoles create gatewayAuditAppend --privilege INSERT@ceiling.audit_log,FIND@ceiling.audit_log`. Admin API body `{"roleName":"gatewayAuditAppend","actions":[{"action":"INSERT","resources":[{"db":"ceiling","collection":"audit_log"}]},{"action":"FIND","resources":[{"db":"ceiling","collection":"audit_log"}]}]}`.
- Hackathon caveat: database auditing and BCP need **M10+**. On a free M0 or a Flex cluster, the custom-role plus hash-chain approach still works, but neither auditing nor BCP is available. Budget for an M10 if the team wants to show BCP.

### Gaps
- Atlas audit-log retention period and whether audit logs can be deleted were not found on the auditing page.
- I did not confirm whether `INSERT`-only users need `FIND` for driver operations such as `insertOne` with write concern. They should not, but granting `FIND` on `audit_log` is harmless and useful for `verify()`.

---

## B4. Limits: Project Owners can still delete data, so argue tamper-evidence, not tamper-proofness

### Takeaway
Database-level controls stop the **agent** and the **gateway's credentials** from altering the log, but they cannot stop an Atlas Organization or Project Owner. Such a person could grant themselves `REMOVE`, drop the collection, or delete the cluster, although with BCP enabled snapshots survive and project deletion is blocked. The honest claim is: "The agent cannot change the log, and any change by anyone else is detectable and recoverable." That is tamper-evident, not tamper-proof.

### Cited Findings
- Org Owners, Project Owners and Project Database Access Admins can create and modify custom roles, so they can grant `REMOVE` or `UPDATE` to anyone. — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)
- Even with BCP on, snapshots cannot be deleted by any user, and a project with snapshots cannot be deleted. The live data, however, is not protected by BCP, which only covers backups. — [Atlas BCP](https://www.mongodb.com/docs/atlas/backup/cloud-backup/backup-compliance-policy/)
- A tamper-evident log assumes an **untrusted logger** and depends on frequent auditing, not on preventing writes. — [Crosby & Wallach 2009](https://www.usenix.org/conference/usenixsecurity09/technical-sessions/presentation/efficient-data-structures-tamper-evident)
- CT uses signed tree heads and consistency proofs so that third parties can detect a log that rewrites history. — [RFC 9162](https://datatracker.ietf.org/doc/html/rfc9162)
- Successful and failed writes can be recorded by Atlas database auditing, which sits outside the collection. — [Atlas database auditing](https://www.mongodb.com/docs/atlas/database-auditing/)

### Inferences (defensible claim, layered)
1. **Agent cannot write:** the agent's DB user has no privilege on `audit_log` at all, and the agent never holds gateway credentials. This is enforced by Atlas RBAC.
2. **Gateway can only append:** `INSERT` + `FIND` only, with no update, remove, drop or collMod. This is enforced by Atlas RBAC.
3. **Any other change is detectable:** the hash chain plus externally published head hashes, so a Project Owner rewrite breaks verification.
4. **Deletion is recoverable:** BCP snapshots, which no user can delete or shorten (M10+).
5. **Who tried what is recorded:** Atlas database auditing of `authCheck` on `audit_log`, with failed attempts logged by default.
- Suggested demo line: *"Not even we can quietly change it. If anyone edits a single entry, verification fails at exactly that entry."*

### Gaps
- No source was found on whether MongoDB staff or Atlas internal processes could alter customer data. That is out of scope.

---

## C1. MongoDB's official positioning for AI agents (agent memory, Vector Search, MCP Server, LangChain/LangGraph), with dates

### Takeaway
MongoDB markets Atlas as a unified operational, vector and agent-memory store. Key dates: MCP Server public preview on 1 May 2025 and GA on 17 Sept 2025; LangGraph Python long-term memory store on 20 Aug 2025; LangChain–MongoDB partnership on 31 Mar 2026; LangGraph.js long-term memory on 8 May 2026; hosted **Atlas Managed MCP Server** GA on 13 Aug 2026.

### Cited Findings
- **MongoDB MCP Server**: public preview announced **1 May 2025**. — [MongoDB blog, Announcing the MongoDB MCP Server](https://mongodb.com/blog/post/announcing-mongodb-mcp-server)
- **GA on 17 September 2025.** It connects MongoDB deployments to AI developer tools such as Cursor, Windsurf and GitHub Copilot. — [MongoDB product update: MCP Server GA](https://www.mongodb.com/products/updates/mongodb-mcp-server-generally-available/); [TechTarget](https://www.techtarget.com/data-technologies/news/366631455/MongoDB-adds-MCP-server-expands-AI-development-capabilities). Note: the MCP release notes list versions 3.0.0/3.0.2 as "Released September 17, 2026," which may be a coincidence or a typo. — [MCP release notes](https://www.mongodb.com/docs/mcp-server/local-mcp/release-notes.md)
- **Atlas Managed MCP Server** (hosted, separate product): GA on **13 August 2026**, announced as "MongoDB Brings Live Operational Data to the Agentic Coding Stack." — [MongoDB product update](https://www.mongodb.com/products/updates/now-ga-mongodb-atlas-managed-mcp-server/); [MongoDB press release, 13 Aug 2026](https://mongodb.com/company/newsroom/press-releases/mongodb-brings-live-operational-data-to-the-agentic-coding-stack); [InfoWorld](https://www.infoworld.com/article/4210798/mongodb-unveils-mongodb-atlas-managed-mcp-server.html)
- **LangGraph long-term memory (Python)**: the `langgraph-store-mongodb` package was introduced on **20 Aug 2025** ("Powering Long-Term Memory for Agents with LangGraph and MongoDB"). — [MongoDB blog](https://www.mongodb.com/company/blog/product-release-announcements/powering-long-term-memory-for-agents-langgraph)
- **LangGraph.js long-term memory**: on **8 May 2026**, MongoDB became a supported backend for long-term memory, adding to the existing short-term memory (checkpointers). It was later listed as GA in a MongoDB press release, alongside automated Voyage AI embeddings in Vector Search (public preview). — [MongoDB product update](https://www.mongodb.com/products/updates/mongodb-support-for-langgraph-js-long-term-memory/); [MongoDB press release, "MongoDB Makes Enterprise AI Production Ready"](https://www.mongodb.com/press/mongodb-makes-enterprise-ai-production-ready)
- **LangChain + MongoDB partnership (31 Mar 2026)**: an Atlas Vector Search "drop-in retriever" (Python/JS; semantic, hybrid, GraphRAG, pre-filtering); a **MongoDB Checkpointer** for LangSmith Deployment (`LS_DEFAULT_CHECKPOINTER_BACKEND`); a Text-to-MQL `MongoDBDatabaseToolkit` in `langchain-mongodb`; LangSmith tracing and evaluation of MongoDB calls; and "Zero lock-in" across clouds and self-managed Enterprise Advanced. — [LangChain blog, 31 Mar 2026](https://www.langchain.com/blog/announcing-the-langchain-mongodb-partnership-the-ai-agent-stack-that-runs-on-the-database-you-already-trust)
- Atlas docs on the LangGraph integration (checkpointer and store): — [MongoDB Docs: LangGraph integration](https://www.mongodb.com/docs/atlas/ai-integrations/langgraph/); LangChain docs: [MongoDB long-term memory](https://docs.langchain.com/oss/python/integrations/memory/mongodb-long-term-memory.md)
- MongoDB's site banner (December 2026) promotes "Atlas Infinite and MongoDB 9.0." — seen on [mongodb.com pages](https://www.mongodb.com/pt-br/company/blog/product-release-announcements/powering-long-term-memory-for-agents-langgraph) (banner only; not researched)

### Inferences
- Pitch framing: "Ceiling runs on the same Atlas cluster MongoDB positions as the agent memory layer (LangGraph checkpointer and store, Vector Search over invoices and contracts), but the audit log sits in a privilege-isolated collection that the agent's own credentials cannot touch."
- Note that MongoDB's MCP Server and the Text-to-MQL toolkit give agents broad, general-purpose database access. That is exactly why Ceiling's least-privilege DB users (C3) and the MCP read-only mode (C2) matter.

### Gaps
- I did not open the GA product-update page itself. The 17 Sept 2025 date comes from the search summary of that page title.
- The exact date of the "MongoDB Makes Enterprise AI Production Ready" press release was not captured.

---

## C2. MongoDB MCP Server: read-only mode and disabling write tools (exact flags)

### Takeaway
Yes. Set `--readOnly` / `MDB_MCP_READ_ONLY=true` to allow only read, connect and metadata tools. For finer control, use `--disabledTools` / `MDB_MCP_DISABLED_TOOLS` with tool names, operation types (`create`, `update`, `delete`, ...) or categories (`atlas`, `mongodb`). Destructive tools also require confirmation by default. These are client-side guards, so pair them with a read-only database user.

### Cited Findings
- **Read-only:** CLI `--readOnly`, env `MDB_MCP_READ_ONLY`, default `false`. "When set to true, only allows read, connect, and metadata operation types, disabling create/update/delete operations." Blocked tools are not registered, and the server logs which were blocked. — [mongodb-js/mongodb-mcp-server README](https://github.com/mongodb-js/mongodb-mcp-server)
- **Disabled tools:** CLI `--disabledTools`, env `MDB_MCP_DISABLED_TOOLS`, default empty. Accepts "Comma separated values of tool names, operation types, and/or categories." Categories are `atlas` and `mongodb`. Operation types are `create`, `update`, `delete`, `read`, `metadata`, `connect`. Env values are comma-separated; CLI values are space-separated. — [README](https://github.com/mongodb-js/mongodb-mcp-server)
- **Confirmation-required tools:** `--confirmationRequiredTools` / `MDB_MCP_CONFIRMATION_REQUIRED_TOOLS`. The default list is `atlas-create-access-list, atlas-create-db-user, drop-database, drop-collection, delete-many, drop-index, atlas-streams-manage, atlas-streams-teardown`. It needs client elicitation support, and an empty value disables the prompts. `aggregate` asks for confirmation before running a pipeline with `$out` or `$merge`. — [README](https://github.com/mongodb-js/mongodb-mcp-server)
- **Index check:** `--indexCheck` / `MDB_MCP_INDEX_CHECK` rejects queries that would do a collection scan. — [README](https://github.com/mongodb-js/mongodb-mcp-server)
- **Precedence:** CLI args override env vars, which override the config file (`MDB_MCP_CONFIG`, camelCase JSON keys). Node.js 22.13.0 or later is required. — [README](https://github.com/mongodb-js/mongodb-mcp-server)
- Example tools: `find`, `aggregate`, `insert-many`, `delete-many`, `drop-database`, `explain`, and `atlas-*` tools that need Atlas API credentials. — [README](https://github.com/mongodb-js/mongodb-mcp-server)

### Inferences
- Recommended agent config: `MDB_MCP_READ_ONLY=true` and `MDB_MCP_DISABLED_TOOLS=atlas` (so the agent cannot create DB users or access-list entries), with a connection string for the **agent** DB user from C3. Defense in depth: even if the MCP flags were bypassed, Atlas RBAC still blocks writes to `audit_log`.
- Do not give the MCP server Atlas API service-account credentials. The `atlas-create-db-user` and access-list tools would otherwise let an agent change its own privileges.

### Gaps
- I did not check whether the hosted Atlas Managed MCP Server (GA Aug 2026) exposes the same read-only and disabledTools controls.

---

## C3. Two least-privilege Atlas DB users: agent (reads invoices/suppliers, no audit-log access) and gateway (insert-only on audit log)

### Takeaway
Create two project-level custom roles, scoped to specific collections, and do not combine them with broad built-in roles. Atlas privileges are additive with no "deny," so giving the agent `readWrite@ceiling` would silently grant `UPDATE`/`REMOVE` on `audit_log`. Keep the audit log in its own database (for example `ceiling_audit`) so that a database-wide grant can never reach it.

### Cited Findings
- Atlas custom roles can be scoped per database and collection. The Collection field is required for Collection Actions, and **Add a database or collection** repeats the scope. — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)
- "Atlas honors the highest permissions within any role," so roles cannot subtract privileges. — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)
- Available action names: `FIND`, `INSERT`, `UPDATE`, `REMOVE`, `CHANGE_STREAM`, `CREATE_COLLECTION`, `CREATE_INDEX`, `DROP_COLLECTION`, `COLL_MOD`, `RENAME_COLLECTION_SAME_DB`, `CONVERT_TO_CAPPED`, `BYPASS_DOCUMENT_VALIDATION`, etc. — [Atlas custom role actions](https://www.mongodb.com/docs/atlas/reference/custom-role-actions/)
- Roles must be created through the UI, CLI or Admin API, or Atlas rolls them back. Creating them requires Org Owner, Project Owner, or Project Database Access Admin. — [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/)

### Inferences (setup recipe; action names are sourced, UI flow is sourced, CLI/API syntax is unverified)
**Layout:** `ceiling_app.invoices`, `ceiling_app.suppliers`, `ceiling_app.agent_memory` (LangGraph checkpoints/store), `ceiling_app.payment_proposals`, and **`ceiling_audit.audit_log`** in a separate database.

**Role 1: `ceilingAgent`**
- `FIND` on `ceiling_app.invoices`, `ceiling_app.suppliers`
- `FIND`, `INSERT`, `UPDATE` on `ceiling_app.agent_memory` and `ceiling_app.payment_proposals` (agent working state; add `REMOVE` only if the checkpointer needs to prune). LangGraph checkpointers may also need `CREATE_INDEX` / `CREATE_COLLECTION` at first run, so pre-create the collections and indexes with an admin account instead.
- **Nothing** on `ceiling_audit` (no `FIND` either, so the agent cannot read past decisions to learn how to game the scorer. Grant read later if wanted.)
- Supplier bank details are read-only for the agent. Any change goes through the gateway as a scored action (A5: Irreversibility 3).

**Role 2: `ceilingGatewayAppend`**
- `INSERT`, `FIND` on `ceiling_audit.audit_log` only.
- Explicitly **not** granted: `UPDATE`, `REMOVE`, `DROP_COLLECTION`, `DROP_DATABASE`, `RENAME_COLLECTION_SAME_DB`, `COLL_MOD`, `CONVERT_TO_CAPPED`, `BYPASS_DOCUMENT_VALIDATION`, `CREATE_INDEX`, `DROP_INDEX`.
- If the gateway also executes approved payments by writing to `payment_proposals`, give that to a **third** role or user (`ceilingGatewayExec`) so that the log-writer credential stays single-purpose.

**Steps (Atlas UI):**
1. As Project Owner, pre-create `ceiling_audit.audit_log` with a `$jsonSchema` validator and a unique index on `seq`.
2. **Security → Database & Network Access → Custom Roles → Add New Custom Role** → name `ceilingGatewayAppend` → Collection Actions: Insert, Find → Database `ceiling_audit`, Collection `audit_log` → **Add Custom Role**. Repeat for `ceilingAgent` with the scopes above (use **Add a database or collection** for each collection).
3. **Database Users → Add New Database User**: `agent_svc` with only the `ceilingAgent` role; `gateway_svc` with only `ceilingGatewayAppend` (plus `ceilingGatewayExec` on a separate user if used). Do **not** add built-in `readWrite`, `readWriteAnyDatabase` or `atlasAdmin`. If the UI offers "Restrict access to specific clusters," restrict each user to the cluster (not verified in this session).
4. Store `gateway_svc` credentials only in the gateway's secret store. The agent process and its MCP server get only `agent_svc`.
5. (M10+) Turn on Database Auditing with filter `{"atype":"authCheck","param.ns":"ceiling_audit.audit_log"}` (namespace field name not verified; the doc's example filters on `param.command`) and enable a Backup Compliance Policy.
6. **Prove it in the demo:** connect as `agent_svc` and try `db.getSiblingDB("ceiling_audit").audit_log.insertOne({})`, which should fail with Unauthorized. Connect as `gateway_svc` and try `updateOne` or `deleteOne` on `audit_log`, which should also fail with Unauthorized. Then show the failed `authCheck` entries in the Atlas audit log.
- **Unverified CLI sketch:** `atlas customDbRoles create ceilingGatewayAppend --privilege INSERT@ceiling_audit.audit_log,FIND@ceiling_audit.audit_log` and `atlas dbusers create --username gateway_svc --role ceilingGatewayAppend@admin`. Check flags against the [Atlas CLI reference](https://www.mongodb.com/docs/atlas/cli/current/command/atlas-customDbRoles-create/) before use.

### Gaps
- I did not verify the Atlas CLI `--privilege` flag format, the `dbusers create` role-assignment syntax, the "restrict to specific clusters" option, or the audit-filter field for namespace.
- I did not verify the exact privileges the LangGraph MongoDB checkpointer and store need at runtime (index creation on first use).
