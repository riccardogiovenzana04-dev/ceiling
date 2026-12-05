# Vendor security, privacy and AI rules for Ceiling (a premium-trust-account monitoring vendor)

Researched 5 Dec 2026. Labels: [verified: primary] means the primary text was read this session. [secondary] means a law-firm or other secondary source. [unconfirmed] means from memory or not checked against the primary text.
Framing: Ceiling is a **third-party service provider (TPSP)** to the insurer (and, through the bordereau, to the MGA). Most of these duties fall on the insurer as a *covered entity* or *licensee*. They reach Ceiling through due diligence and contract terms.

---

## Q1. NYDFS 23 NYCRR Part 500: §500.11, §500.17, §500.6, §500.15
**Takeaway:** NY-regulated insurers and MGAs must have a written TPSP policy. Under it they must vet Ceiling and contractually require MFA, encryption in transit and at rest, notice of cybersecurity events, and reps and warranties. An incident *at a TPSP* starts the insurer's own 72-hour clock to notify DFS.

- §500.11(a): requires written, risk-based policies for the security of information systems and NPI "accessible to, or held by" TPSPs. They must cover (1) identifying and risk-assessing TPSPs, (2) the minimum cybersecurity practices a TPSP must meet, (3) due diligence to evaluate those practices, and (4) periodic reassessment. [verified: primary] https://www.law.cornell.edu/regulations/new-york/23-NYCRR-500.11
- §500.11(b): the policies must include relevant guidelines for due diligence and/or contractual protections covering (1) TPSP access controls, including MFA (per §500.12), to limit access to systems and NPI; (2) TPSP encryption of NPI in transit and at rest (per §500.15); (3) notice to the covered entity of a cybersecurity event that directly affects its systems or its NPI held by the TPSP; and (4) reps and warranties on the TPSP's cybersecurity policies. [verified: primary, same URL. Text summarised from Cornell LII. The cross-references to 500.12 and 500.15 come from the Nov 2023 amended text: unconfirmed wording.]
- §500.17(a)(1): the covered entity notifies the superintendent electronically "as promptly as possible but in no event later than 72 hours after determining that a cybersecurity incident has occurred at the covered entity, its affiliates, or a third-party service provider." [verified: primary] https://www.law.cornell.edu/regulations/new-york/23-NYCRR-500.17
  - Implication: a Ceiling incident can trigger the insurer's 72-hour DFS notice, so Ceiling's contract notice window must be shorter (e.g. 24h).
  - Other §500.17 timing (from memory, [unconfirmed]): the entity must give DFS requested information within 90 days of notice; extortion payments need 24-hour notice plus a written explanation within 30 days (§500.17(c)); and an annual compliance certification or acknowledgment of noncompliance is due by April 15 (§500.17(b)).
- §500.6: the entity keeps systems that (1) can reconstruct material financial transactions and (2) include audit trails designed to detect and respond to cybersecurity events. Records must be kept for **at least five years** (§500.6(b)). [verified: primary] https://www.law.cornell.edu/regulations/new-york/23-NYCRR-500.6
  - This maps directly onto Ceiling's hash-chained audit log. Recommendation: keep it for 5 years or more.
- §500.15: a written encryption policy meeting industry standards, covering NPI in transit over external networks and at rest. If encryption at rest is infeasible, the CISO may approve compensating controls in writing, and must review that decision at least annually. [verified: primary] https://www.law.cornell.edu/regulations/new-york/23-NYCRR-500.15

## Q2. NAIC Insurance Data Security Model Law #668
**Takeaway:** Section 4F requires licensees to vet TPSPs and to require them to implement safeguards. Section 6D says a TPSP event is treated like the licensee's own (72-hour notice). As of Summer 2026, **28 jurisdictions** appear in NAIC's "Model Adoption" column.

- §3P, "Third-Party Service Provider": a non-licensee that contracts with a licensee to maintain, process or store NPI, or is otherwise permitted access to it. Ceiling fits this definition. [verified: primary] https://content.naic.org/sites/default/files/model-law-668.pdf
- §4F, Oversight of TPSP arrangements: (1) the licensee "shall exercise due diligence in selecting its Third-Party Service Provider"; (2) it shall require the TPSP to "implement appropriate administrative, technical, and physical measures to protect and secure" information systems and NPI. [verified: primary, same PDF]
- §5C: if a cybersecurity event occurs in a system maintained by a TPSP, the licensee completes the investigation steps itself or confirms and documents that the TPSP did. §5D: event records are kept for at least 5 years. [verified: primary]
- §6A: notice to the commissioner "as promptly as possible but in no event later than 72 hours" after determining an event occurred. This applies if the state is the insurer's domicile, or if the event involves NPI of 250 or more residents and is otherwise reportable or reasonably likely to cause material harm. [verified: primary]
- §6D: a TPSP event "of which the Licensee has become aware" is treated as it would be under §6A. The clock starts "the day after the Third-Party Service Provider notifies the Licensee" or the licensee gets actual knowledge, whichever is sooner. §6D(3) lets the parties allocate investigation and notice duties by contract. [verified: primary]
- §9A(1): licensees with fewer than 10 employees are exempt from §4 (relevant to small MGAs). [verified: primary]
- The drafting note says compliance with NYDFS Part 500 counts as compliance with #668. [verified: primary]
- **Adoption count: 28 jurisdictions** (27 states plus PR) in the "Model Adoption" column of NAIC's state page ST-668 ("Summer 2026"): AL, AK (2026), CT, DE, HI, IL, IN, IA, KY, LA, ME, MD, MI, MN, MS, MO (2026), NH, ND, OH, OK, PA, PR, RI, SC, TN (portions only), VT, VA, WI. NY (Part 500), CA, CO and others are listed as "Related Activity". [verified: primary, counted from the PDF] https://content.naic.org/sites/default/files/model-law-state-page-668.pdf
  - The NAIC adoption map is dated "status as of December 3, 2026", but it is an image, so the count was not re-checked against it. https://content.naic.org/sites/default/files/legal-adoption-map-668-idsm.pdf
  - Older figure for context: an NAIC brief of Jan 2024 said 23 jurisdictions. [secondary]

## Q3. NYDFS industry letter, 16 Oct 2024: "Cybersecurity Risks Arising from AI and Strategies to Combat Related Risks"
**Takeaway:** The letter adds no new requirements. It maps AI risks onto existing Part 500 duties and expressly covers vendors that use AI, NPI fed to AI, and MFA that deepfakes cannot defeat.

- Source: https://www.dfs.ny.gov/industry-guidance/industry-letters/il20241016-cyber-risks-ai-and-strategies-combat-related-risks [verified: primary]
- It states it "does not impose any new requirements beyond obligations" in Part 500. [verified: primary]
- Four risks named: (1) AI-enabled social engineering, including deepfakes by email, phone, video and text, and evasion of biometrics. DFS calls it "one of the most significant threats to the financial services sector". (2) AI-enhanced cyberattacks. (3) Exposure or theft of the large volumes of NPI that AI uses, including biometric data. (4) Third-party, vendor and supply-chain vulnerabilities. [verified: primary]
- Controls named:
  - Risk assessments and programs must address the entity's own AI, AI used by TPSPs, and AI vulnerabilities (§§500.2, 500.3, 500.9).
  - TPSP management: due diligence on AI threats to TPSPs; require timely notice of events. If a TPSP uses AI, the entity "should consider incorporating additional representations and warranties" on secure use of NPI (§500.11).
  - Access controls: MFA that resists deepfakes, such as digital certificates or physical security keys, "avoiding authentication via SMS text, voice, or video"; liveness detection for biometrics; least privilege; access reviewed at least annually (§§500.7, 500.12).
  - Training on deepfakes and social engineering, plus verification procedures for unusual funds-transfer requests (§500.14).
  - Monitoring of unusual AI query behaviour that may signal NPI extraction, and blocking NPI from being sent to public AI tools.
  - Data minimisation and disposal of NPI used for AI (§500.13(b)), plus inventories of data and AI-dependent systems. Full asset inventories were required from 1 Nov 2025.
  [verified: primary]
- Relevance to Ceiling: redacting data before Gemini is a direct answer to the "block NPI to public AI" point. The deterministic gateway and out-of-band verification answer the social-engineering-of-funds-transfer point.

## Q4. NAIC AI Model Bulletin and NAIC AI work in 2025–2026
**Takeaway:** **30 jurisdictions** have adopted the Bulletin (NAIC map, 3 Dec 2026). The Bulletin asks insurers to do due diligence on third-party AI and data, and to obtain contractual audit rights and regulator-cooperation terms. In Nov 2026 the NAIC adopted the AI Risk Evaluation Supplement at committee level and re-exposed a third-party vendor framework.

- **Adoption:** NAIC map, "Status as of December 3, 2026", lists 30 adopters: AK, AR, CT, DE, DC, HI, IL, IA, KY, MD, MA, MI, MS (Jul 2026), NE, NV, NH, NJ, NC, ND (Oct 2026), OK, PA, PR (Jun 2026), RI, SC (Sep 2026), TX (Jun 2026), VT, VA, WA, WV, WI. CA (Bulletin 2022-5), CO (3 CCR 702-10) and NY (CL 7) are listed under "Insurance Specific Regulation/Guidance". [verified: primary] https://content.naic.org/sites/default/files/legal-adoption-map-ai-model-bulletin.pdf
  - Earlier counts for context: NAIC implementation report, Mar 2026: 25. Mayer Brown, Apr 2026: 24 states plus DC. [secondary]
- **Bulletin Section 3, item 4, "Third-Party AI Systems and Data":** the insurer's AIS Program should cover:
  - 4.1: due diligence so that third-party AI decisions "will meet the legal standards imposed on the Insurer itself".
  - 4.2: contract terms that (a) "Provide audit rights and/or entitle the Insurer to receive audit reports by qualified auditing entities" and (b) require cooperation with regulatory inquiries.
  - 4.3: actually exercising those audit rights.
  [verified: primary] https://content.naic.org/sites/default/files/cmte-h-big-data-artificial-intelligence-wg-ai-model-bulletin.pdf.pdf
- **Bulletin Section 4, item 2 (exam documentation on third parties):**
  - 2.1: due diligence on third parties.
  - 2.2: contracts covering reps, warranties, data security and privacy, data sourcing, IP, confidentiality and cooperation with regulators.
  - 2.3: audits and confirmation processes.
  - 2.4: validation, testing and auditing documentation, "including evaluation of Model Drift".
  [verified: primary, same PDF]
- **AI Risk Evaluation Supplement** (formerly the AI Systems Evaluation Tool):
  - Piloted Mar–Sep 2026 with 12 states.
  - Adopted by the Big Data & AI (H) WG and the (H) Committee at the Fall National Meeting (Dallas, 14–17 Nov 2026).
  - The NAIC Executive Committee is due to consider it on 14 Dec 2026, with voluntary regulator use expected in 2027.
  - It is optional and "does not independently create substantive legal duties".
  - It has four exhibits: A (AI use), B (governance), C (high-risk AI), D (data). It covers generative and agentic AI.
  [secondary: Willkie, NAIC Report 2026 Fall National Meeting] https://www.willkie.com/publications/2026/11/naic-report-2026-fall-national-meeting
- **Third-Party Data and Models (H) WG:** re-exposed its draft framework for third-party data and model vendors in P&C pricing and underwriting. Comments close 31 Dec 2026; adoption is targeted for the 2027 Spring meeting. It proposes a voluntary, NAIC-hosted multistate vendor registry covering governance and data and model governance. [secondary: Willkie, same URL]
  - Scope note: this targets pricing and underwriting vendors, not trust-account monitoring, so Ceiling is likely out of scope. Our inference.
- No NAIC AI *model law* has been adopted as of Dec 2026. [unconfirmed: nothing found]

## Q5. Privacy of insured NPI in bordereaux
**Takeaway:** Insurers are subject to GLBA Title V privacy through state law based on NAIC Model #672. Sharing NPI with a service provider like Ceiling falls under a service-provider exception that requires a confidentiality and use-limitation contract. State comprehensive privacy laws generally carve out GLBA-covered data.

- GLBA §505(c) (15 USC 6805(c)) leaves enforcement against insurers to state insurance authorities, through state law based on NAIC #672 (2000), "Privacy of Consumer Financial and Health Information Regulation". [unconfirmed: statutory cite from memory]
- Service-provider exception: in #672 (2000), Section 15 ("Exception to opt out requirements … for service providers and joint marketing"), a licensee may disclose NPI to a nonaffiliated third party that performs services for it if it gives the initial privacy notice and has a contract that prohibits the third party from disclosing or using the information other than to carry out the purposes for which it was disclosed. This mirrors Reg P, 12 CFR 1016.13. [unconfirmed: section number and wording from memory. The search confirmed only that the service-provider exception is Section 15 in the 2026 revised draft TOC.]
  - Section 16 (processing and servicing exceptions) may also apply. [unconfirmed]
  - The 2017 model's numbering may differ by state; Kansas's adopted text cites Sections 14–16. [secondary]
- NAIC #672 rewrite: the Privacy Protections (H) WG exposed a full revised draft (24 Jul 2026), which uses "third-party service provider" language. It got an extension to the **2027 Fall National Meeting**. [secondary: Willkie; NAIC exposure draft https://content.naic.org/sites/default/files/national_meeting/Attachment%20A%20Revised%20MO672%20-%20Full%20Exposure%20Draft%207.24.26.pdf]
- CCPA/CPRA: Cal. Civ. Code §1798.145(e) exempts personal information collected, processed, sold or disclosed under GLBA and its implementing rules, but not from the §1798.150 private right of action for data breaches. [unconfirmed: from memory]
- Other state comprehensive privacy laws (e.g. VA, CO, CT): most exempt GLBA-subject *entities* or *data*, and several exempt insurers outright. They vary. [unconfirmed]
- NY SHIELD Act: GBL §899-bb(2)(b)(i) deems a "compliant regulated entity" compliant with the reasonable-safeguards requirement. §899-bb(1)(a) defines that as one subject to and compliant with GLBA, HIPAA or **23 NYCRR Part 500**. [verified: primary] https://www.nysenate.gov/legislation/laws/GBS/899-BB
  - SHIELD's breach notice duty (§899-aa) still applies separately. [unconfirmed]

## Q6. Sending redacted data to a cloud LLM API (Gemini)
**Takeaway:** No insurance regulator rule found that bans sending NPI to third-party AI. The citable points are NYDFS's Oct 2024 letter and the general TPSP rules: the LLM provider is itself a TPSP.

- NYDFS Oct 2024 letter: monitor and block queries that would send NPI to public AI tools; add reps and warranties for TPSPs using AI; minimise and dispose of NPI used for AI. [verified: primary, see Q3]
- If any NPI reaches Gemini, Google becomes a TPSP or subcontractor of the insurer. §500.11 and #668 §4F then apply: due diligence plus contract terms. Redacting to de-identified data before the call is the cleanest way to keep the LLM outside the NPI perimeter. [our inference, grounded in the definitions under Q1 and Q2]
- No insurance-specific data-residency rule was found for NPI processing in US states. [gap]

## Q7. Vendor assurance evidence and organising frame
**Takeaway:** SOC 2 Type II and ISO/IEC 27001 are the standard evidence insurers request from vendors. The NAIC Bulletin's "audit reports by qualified auditing entities" (§3, item 4.2(a)) is the regulatory hook. NIST CSF 2.0 provides six functions to organise controls.

- NAIC AI Bulletin §3, item 4.2(a): contracts may entitle the insurer "to receive audit reports by qualified auditing entities". This is the regulatory basis for asking for a SOC 2 report. [verified: primary]
- That SOC 2 and ISO 27001 are the de facto evidence is industry practice. No primary regulator statement was found this session. [gap: cite AICPA SOC 2 and ISO 27001 descriptions if needed]
- NIST CSF 2.0 (NIST CSWP 29, 26 Feb 2024) has six functions: Govern, Identify, Protect, Detect, Respond, Recover. Govern was added in 2.0. [unconfirmed this session: well known] https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf
- Suggested mapping:
  - Govern: kill switch, deterministic gateway policy, model and vendor inventory.
  - Identify: risk assessment of the MGA and TPSP.
  - Protect: MFA, encryption, redaction, read-only feed.
  - Detect: reconciliation anomalies, audit trail (§500.6).
  - Respond: 72-hour clocks (§500.17, #668 §6).
  - Recover: evidence retention and transaction reconstruction (§500.6(a)(1)).

## Gaps
- Exact §500.11(b) amended wording was read from a Cornell LII summary, not the DFS PDF.
- The §500.17 90-day, extortion and certification details are unconfirmed.
- #672 service-provider exception wording and the CCPA §1798.145(e) cite are unconfirmed (from memory).
- No primary regulator source states that SOC 2 or ISO 27001 is required.
- The NAIC Executive Committee vote on the AI Supplement (14 Dec 2026) is pending.
