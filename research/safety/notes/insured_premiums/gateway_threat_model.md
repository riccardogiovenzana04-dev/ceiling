# Ceiling: Security Engineering and Threat Model for a Deterministic Payment Gateway Protecting an AI Agent Paying Insurance Premiums

Scope: Gemma 3 4B (local via Ollama) reads invoices and emails and proposes payments as JSON. A deterministic Python gateway scores each proposal as Sensitivity × Reach × Irreversibility (S×R×I, each 1–3). Possible products are 1, 2, 3, 4, 6, 8, 9, 12, 18 and 27, so the bands 1–4 auto, 6–9 human and 12–27 block leave no gaps. Other parts: an append-only hash-chained audit log in MongoDB Atlas, a Gemini watcher that can pause, a kill switch, You.com lookups, and possibly Coder workspaces. Premiums run $300K–$5M per year and are paid to brokers, MGAs and carriers.

Research date: 5 Dec 2026. About 17 search or fetch calls. Many statistics come from secondary write-ups; those are flagged.

---

## 1. Threats per component (STRIDE, mapped to OWASP Agentic Top 10 and MITRE ATLAS)

### Takeaway
The main threat is indirect prompt injection or a spoofed invoice that makes the agent propose a payment to an attacker. Business email compromise (BEC) already does this to people without any AI involved. The structural mitigation is to give the agent no authority. It may only reference a `payee_id` and an invoice; the gateway resolves bank details from its own master data, applies hard rules before the S×R×I score, and holds every credential that can move money.

### Cited Findings
**Frameworks**
- STRIDE stands for Spoofing, Tampering, Repudiation, Information disclosure, Denial of service and Elevation of privilege. Microsoft's Threat Modeling Tool uses it as its threat categorisation. — [Microsoft Learn: Threat Modeling Tool threats](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats) (well-known reference, not re-fetched this session)
- The OWASP Top 10 for Agentic Applications was released 9 Dec 2025; some sources call it the "2026" edition. Its entries are: ASI01 Agent Goal Hijack; ASI02 Tool Misuse; ASI03 Identity & Privilege Abuse; ASI04 Agentic Supply Chain Vulnerabilities; ASI05 Unexpected Code Execution; ASI06 Memory & Context Poisoning; ASI07 Insecure Inter-Agent Communication; ASI08 Cascading Failures; ASI09 Human-Agent Trust Exploitation ("polished, confident explanations lead human operators to approve harmful actions"); ASI10 Rogue Agents. — [OWASP GenAI Security Project, 9 Dec 2025](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)
- MITRE ATLAS AML.T0051 is LLM Prompt Injection, with sub-techniques .000 Direct and .001 Indirect. In the indirect form the model picks up the instructions from another data source during normal operation, such as a document, an email or tool output. — [MITRE D3FEND view of AML.T0051](https://d3fend.mitre.org/offensive-technique/attack/AML.T0051/); [AML.T0051.001](https://d3fend.mitre.org/offensive-technique/attack/AML.T0051.001/). I could not fetch atlas.mitre.org directly, so verify there.
- MITRE ATT&CK now also lists "Indirect Prompt Injection" as T1698. — [attack.mitre.org/techniques/T1698](https://attack.mitre.org/techniques/T1698/). This appeared in search results only; the page was not opened.

**Base-rate threat: BEC and wire fraud**
- The FBI IC3 2025 report (published April 2026) lists BEC as the #2 crime type by loss: about $3.04B across 24,768 complaints, up from $2.77B in 2024. Wire transfers make up the bulk of BEC losses. — [SecurityWeek](https://securityweek.com/fbi-cybercrime-losses-neared-21-billion-in-2025); [ABA Banking Journal](https://bankingjournal.aba.com/2026/04/fbi-cybercrime-losses-increased-26-in-2025/). These are secondary write-ups; check the IC3 PDF before quoting on a slide.
- FBI guidance is to verify all payment changes in person or through a known telephone number, never one supplied in the email; to use secondary channels or two-factor checks for account-information changes; and businesses report adding a second sign-off for changes to vendor payment details. — [IC3 PSA 2023 "BEC: The $50 Billion Scam"](https://www.ic3.gov/PSA/2023/PSA230609); [IC3 PSA 2020 (cloud email BEC)](https://www.ic3.gov/media/2020/200406.aspx)

**Agent host exposure**
- Ollama's API has no authentication by default and binds to localhost. Cisco Talos (Sept 2025) found more than 1,100 internet-exposed Ollama servers, about 20% of them serving models anyone could use. Later scans report far more: a SentinelOne/Censys figure of 175K hosts, which is secondary and unverified. Docker port publishing can bypass host firewalls such as UFW. — [Cisco blog](https://blogs.cisco.com/security/detecting-exposed-llm-servers-shodan-case-study-on-ollama); [The Register](https://www.theregister.com/2025/09/02/exposed_ollama_servers_insecure_research/); [UpGuard](https://www.upguard.com/blog/understanding-and-securing-exposed-ollama-instances.md); [CSA research note, Nov 2026](https://labs.cloudsecurityalliance.org/research/csa-research-note-exposed-ollama-third-party-occupation-2026/)
- The search summary mentioned a 2026 Ollama CVE (CVE-2026-7482, "Bleeding Llama") enabling data exfiltration from reachable instances. — Secondary only, via the search summary; **unverified**, so do not put it on a slide without checking NVD.

### Inferences: per-component STRIDE table (slide-ready)

| Component | Key threats (STRIDE / OWASP ASI / ATLAS) | Gateway-side mitigation (deterministic) |
|---|---|---|
| **Invoice/email ingestion** | **S**: spoofed or lookalike broker domain, compromised real broker mailbox (vendor email compromise). **T**: altered PDF bank details. Hidden text injection (ASI01, AML.T0051.001). | Record SPF/DKIM/DMARC results, sender domain age and lookalike score as *features*, never as trust grants. Bank details in an invoice are **never** used for payment; they are only diffed against master data, and a mismatch triggers a block or hold. Hash the raw .eml/PDF into the log. |
| **Agent (Gemma 3 4B)** | Goal hijack (ASI01), tool misuse (ASI02), confident wrong rationale (ASI09), hallucinated amounts or payees. **E**: the agent tries to call the payment rail directly. | The agent holds **no payment credentials** and can only POST a proposal. Strict JSON schema (`additionalProperties:false`, enums, Decimal amounts, ISO currency). The proposal may only carry `payee_id`, `policy_id`, `invoice_hash` and `amount`. Unknown `payee_id` means block. Rationale text is shown to approvers *after* the facts, labelled as "agent's explanation (untrusted)". |
| **Gateway** | **T**: tampering with code or rule config. **E**: privilege escalation from the agent process. **D**: a flood of proposals. | Separate OS user, process and container from the agent. Rules config is read-only and its hash is logged at startup. Per-minute proposal rate limit. Hard-rule vetoes run *before* S×R×I and can only raise the band, never lower it. Fail closed: any exception means block. |
| **Payee master data** | **T**: attacker or insider changes the bank account (the classic BEC end-state). **S**: a fake "new carrier" gets added. | Changes need dual control (maker ≠ checker) plus a call-back to a number on file and a cooling-off hold (see §2). Each record carries `verified_at`, `verified_by`, `changed_at` and a CoP/VoP/ownership-check result. |
| **Approval UI** | Rubber-stamping and fatigue (ASI09). **S**: session hijack. **R**: "I didn't approve that". Approval replay. | WebAuthn/passkey step-up *per approval*, with the challenge = hash(proposal) (transaction binding). Show the diff prominently. Four-eyes above a threshold. Single-use approval tokens with a TTL (see §3). |
| **Audit log (MongoDB Atlas)** | **T/R**: entries rewritten or deleted. **I**: PII or bank numbers exposed to the watcher. | Gateway-only custom role with `insert`+`find` only. `entry_hash = SHA256(prev_hash ‖ canonical_json(entry))`. Periodically anchor the chain head *outside* Atlas (e.g. a local file or printed on the demo screen), because an Atlas project owner could rewrite the whole chain. Store bank numbers as last-4 digits plus a salted hash. |
| **Gemini watcher** | Injection *through log content* (attacker text in an invoice reaching the watcher prompt). **D**: a false-positive pause. **I**: data sent to a cloud LLM. | The watcher only sees redacted, structured fields; free text is quoted or escaped. The watcher can only **pause** (monotone safe direction) and never approve or unpause. Unpausing is a human action, logged. |
| **Kill switch** | **D**: unreachable when needed. **T**: disabled by a compromised agent. | Implement as a flag checked by the gateway on *every* execution. The agent cannot write it. Default state is paused on gateway restart. |
| **External lookups (You.com)** | SEO poisoning, lookalike or fake insurer sites, clone firms (see §4). | Web search results are advisory, never a verification. Verification uses authoritative registries (NAIC/state DOI/NIPR) cached in master data. |
| **Model host / Coder workspace** | Exposed Ollama port, exfiltration of email contents, model-file tampering (ASI04 supply chain). | Bind Ollama to 127.0.0.1, with no Docker `-p 0.0.0.0:11434`. Egress allowlist (see §7). Pin and verify the model digest. |

- Biggest inference for the pitch: S×R×I is a *risk-appetite* score, while BEC defences are *hard invariants*. Implement both, with invariants taking precedence: `final_band = max(score_band, rule_band)`.

### Gaps
- The official OWASP page shows ASI titles but not its per-item mitigation text; the companion "Agentic Threats & Mitigations" doc was not fetched.
- I did not open the ATLAS site directly. Newer agent-specific ATLAS technique IDs (e.g. for AI agent tool invocation) were not verified.

---

## 2. Payee master data integrity

### Takeaway
Best practice converges on five controls. Bank-detail changes never come from the requesting channel. They are confirmed by call-back to a number already on file, approved under dual control, held for a cooling-off period, and checked with an account-ownership or name-match service where one exists. Name-check services include EWS Verify Account and Nacha-listed vendors in the US, CoP in the UK, and VoP in the EU.

### Cited Findings
- **FBI:** verify payment changes via a known telephone number. Call the business's main line rather than numbers in the email. Businesses add a secondary sign-off for changes to vendor payment locations. — [IC3 PSA 2023](https://www.ic3.gov/PSA/2023/PSA230609); [IC3 PSA 2020](https://www.ic3.gov/media/2020/200406.aspx)
- **Nacha WEB Debit Account Validation Rule (effective 19 Mar 2021):** first-use consumer account numbers for online-initiated debits must be validated. The minimum is that the account is open and accepts ACH. Nacha's FAQ says verifying *ownership* "may be appropriate" to be commercially reasonable. The rule is method-neutral (prenote, micro-entries, third-party services). Note that it applies to WEB *debits*, not to premium credits or wires; it is cited here as an analogous standard. — [Nacha Account Validation Resource Center](https://www.nacha.org/content/account-validation-resource-center); [Nacha Account Validation FAQs](https://www.nacha.org/system/files/2023-04/Account-Validation-FAQs-Oct-19-2020.pdf)
- **Early Warning Verify Account** checks whether supplied information matches the authorised account owner or signer. Nacha lists it among third-party validation vendors as a "Preferred Partner", with Nacha stating the list is not an endorsement. — [Early Warning Verify Account](https://www.earlywarning.com/node/2126); [Nacha resource center](https://www.nacha.org/content/account-validation-resource-center)
- **Nacha 2026 Risk Management / Fraud Monitoring rules:** Phase 1 took effect 20 Mar 2026 and Phase 2 on about 22 Jun 2026. The rules define **"false pretenses"**, explicitly covering BEC and vendor impersonation, and require risk-based fraud monitoring by ODFIs, large non-consumer originators and RDFIs (credit monitoring). R17 returns can be used for false-pretenses entries. Volume thresholds vary across secondary sources. — [Nacha: Fraud Monitoring Phase 1](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-1); [Nacha Phase 2](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-2); [Regions summary](https://www.regions.com/insights/commercial/article/2026-nacha-rule-changes)
- **EU Verification of Payee:** under the Instant Payments Regulation (EU) 2024/886, euro-area PSPs had to offer a free VoP before standard *and* instant SEPA credit transfers from **9 Oct 2025**; the deadline for non-euro EU states is 9 Jul 2027. The EPC VoP Scheme sets a maximum response time of 5 s and runs on the EPC Directory Service. VoP verifies payee data but "cannot be used to reliably identify" a person. — [ECB IPR page](https://www.ecb.europa.eu/paym/integration/retail/instant_payments/html/instant_payments_regulation.en.html); [PwC Legal](https://legal.pwc.de/en/news/articles/verification-of-payee-requirements-vop-under-the-eus-instant-payments-regulation-ipr); [Deloitte LU](https://www.deloitte.com/lu/en/Industries/banking-capital-markets/perspectives/verification-payee-compliance-integration-psp.html); regulation text: [EUR-Lex 2024/886](https://eur-lex.europa.eu/eli/reg/2024/886/oj)
- **UK Confirmation of Payee:** a name check on first-time payments. About 400 PSPs offer it, covering more than 99% of Faster Payments, Bacs and CHAPS. It reduces misdirected payments and "certain types" of APP fraud. The PSR calls it a "significant success story". APP losses were still more than £213M in H1 2024. — [Pay.UK CoP](https://www.wearepay.uk/confirmation-of-payee-fraud/); [PSR](https://www.psr.org.uk/news-and-updates/latest-news/news/fraud-prevention-is-key-during-international-fraud-awareness-week/)

### Inferences (implementable rules)
- `payee_bank_change`: create a *pending* record. It becomes active only when all of the following hold: (a) two distinct approvers; (b) a call-back logged with the number taken from the **pre-change** record or the carrier's/NIPR-listed main line, never from the change request; (c) `now ≥ changed_at + HOLD_DAYS`, a team-chosen value such as 5 business days; (d) an ownership or name-match result of `match` where available (stubbed for the demo). Until then, payments to that payee are blocked, not merely held.
- A first-time payee needs the same steps, plus a licensing check (§6).
- Because US wires and ACH credits have no universal mandatory CoP equivalent, model `ownership_check ∈ {match, close_match, no_match, unavailable}`. Treat `unavailable` as human-only, never auto.

### Gaps
- I found no public figure for the hold or cooling-off *duration* that banks use for vendor bank changes. The N-day value is a design choice; label it as such.
- EWS's current product scope (ownership versus status) varies across its own materials. I did not find pricing or API access for hackathon use.
- No quantified CoP fraud-reduction percentage was found in primary Pay.UK/PSR pages this session.

---

## 3. Approval-UI security

### Takeaway
Human approval is only a control if it is (1) cryptographically bound to *exactly* the proposal shown, (2) phishing-resistant, (3) rare enough not to cause fatigue, and (4) presented as a diff of risky facts rather than a persuasive agent narrative. OWASP names over-trust in agent explanations as ASI09.

### Cited Findings
- ASI09 Human-Agent Trust Exploitation: "polished, confident explanations lead human operators to approve harmful actions." — [OWASP Agentic Top 10](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)
- CISA urges phishing-resistant MFA, meaning FIDO/WebAuthn or PKI. Push MFA without number matching is vulnerable to "push bombing" or MFA fatigue; number matching is the fallback mitigation. SMS and voice MFA are vulnerable to phishing, SS7 and SIM-swap attacks. — [CISA phishing-resistant MFA fact sheet](https://cisa.gov/sites/default/files/publications/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf); [CISA number-matching fact sheet](https://www.cisa.gov/sites/default/files/publications/fact-sheet-implement-number-matching-in-mfa-applications-508c.pdf); [CISA alert, 31 Oct 2022](https://cisa.gov/news-events/alerts/2022/10/31/cisa-releases-guidance-phishing-resistant-and-numbers-matching)
- NIST SP 800-63B-4 was finalised 31 Jul 2025 and supersedes 800-63B-3. Passwords are not phishing-resistant. AAL3 requires a phishing-resistant authenticator, and AAL2 must *offer* a phishing-resistant option (§3.2.5, "verifier impersonation resistance"). — [CSRC record](https://csrc.nist.gov/pubs/sp/800/63/b/4/final); [NIST 800-63B-4 authenticators](https://pages.nist.gov/800-63-4/sp800-63b/authenticators)
- Transaction binding precedent: EU PSD2 RTS Art. 5 "dynamic linking" requires the authentication code to be specific to the amount and payee, and the payer to be made aware of both. — [Delegated Reg. (EU) 2018/389](https://eur-lex.europa.eu/eli/reg_del/2018/389/oj) (from prior knowledge; not fetched this session)

### Inferences (implementable)
- **Approval = WebAuthn assertion** whose `challenge = SHA256(canonical_json(proposal) ‖ nonce)`. The gateway verifies the signature, that the challenge matches the stored proposal, that the nonce is unused, and a TTL of about 10 min. This is "what you see is what you sign" and defeats UI tampering or replay. In Python, `webauthn` (py_webauthn) can do this in an hour. Fallback if time is short: TOTP plus a typed-back last-4 digits of the amount (number matching analogue).
- **The diff panel goes first, the agent rationale last.** Show: payee name versus master; bank account last-4 versus last paid; "bank details changed N days ago"; amount versus bound quote (±%); YTD paid to payee versus policy-period cap; sender domain age and DMARC result; and whether the carrier is licensed in the risk state.
- **Four-eyes:** amount ≥ X *or* any master-data change requires two distinct WebAuthn credentials belonging to distinct users. The proposer or uploader cannot approve.
- **Fatigue control:** cap pending approvals per approver per hour. Require a typed reason code for any approval that overrides a red flag. Never batch-approve. Log time-to-approve, since approvals under about 3 s are a rubber-stamp signal the watcher can flag.

### Gaps
- No primary empirical study on approval-fatigue rates in payment workflows was retrieved. The CISA material concerns MFA push fatigue, an adjacent phenomenon.

---

## 4. Lookup poisoning (You.com and web search)

### Takeaway
Web search is an attacker-influenceable channel. Regulators document clone and fake insurer or broker sites, and both NAIC and the FCA tell consumers to verify only through the official register, using contact details from that register. Use You.com for *discovery and red flags*, never as the verification of record.

### Cited Findings
- The NAIC describes fake insurers or agents taking premiums for bogus policies. Its advice ("Stop. Call. Confirm.") is to call the state insurance department to confirm the company or agent is licensed in your state before paying. Red flags include hard-to-reach contacts, urgency, and below-market prices. — [NAIC Consumer Insight: Insurance Fraud](https://content.naic.org/article/consumer-insight-insurance-fraud); [NAIC: Protecting small businesses from fraudulent health plans](https://content.naic.org/article/consumer-insight-protecting-small-businesses-fraudulent-health-plans)
- FCA "clone firm" warnings: fraudsters pose as authorised insurers or brokers, reuse genuine firm reference numbers and some correct details, and run lookalike websites and social accounts. The FCA advice is to use only the contact details on the FCA Register. Examples include "Honest Insurance Brokers (clone)", "Cheap Insurance Broker (clone)" and "Tempcarsinsure / tempcarsinsured.com (clone)". — [FCA warning: Honest Insurance Brokers](https://www.fca.org.uk/news/warnings/honest-insurance-brokers-clone-fca-authorised-firm); [FCA: Cheap Insurance Broker](https://www.fca.org.uk/news/warnings/cheap-insurance-broker); [FCA: Tempcarsinsure](https://fca.org.uk/news/warnings/tempcarsinsure-tempcarsinsuredcom-clone-fca-authorised-firm)
- Proofpoint (2019, dated) found that 76% of its DRP customers had lookalike domains posing as their brand, 94% had at least one fraudulent domain seen sending email, and low email volume pointed to targeted BEC. — [Proofpoint Domain Fraud](https://www.proofpoint.com/us/products/digital-risk-protection/domain-fraud-monitoring)
- Abnormal (vendor research): a March 2026 VEC campaign led victims to a portal on an unaffiliated Cloudflare Pages subdomain with no historical association with the vendor. — [Abnormal: weaponized trust / vendor impersonation](https://abnormal.ai/blog/weaponized-trust-vendor-impersonation)

### Inferences
- Authoritative sources to prefer: **NAIC** (company lookup, CIS), the **state DOI** (e.g. NY DFS licensee search; admitted versus excess-lines eligibility lists), and **NIPR** (producer/agency licence lookup for brokers). Cache results in master data with `source`, `retrieved_at` and `license_number`. A You.com result can *raise* risk ("domain differs from NAIC-listed domain") but can never *lower* it.
- Rule: if the domain or phone number in an invoice is not equal to the master-data contact (which came from the registry or onboarding), set Reach to at least 2 and add flag `contact_mismatch`.
- Rule: never let a URL or phone number from a search result populate master data automatically; doing so requires a human with dual control.

### Gaps
- I did not retrieve a US state DOI alert specifically about *fake insurer websites* (only general NAIC fraud material and UK FCA clone warnings). NAIC/NIPR API terms and whether a programmatic lookup is permitted in a hackathon were not checked.
- No source quantifies SEO poisoning specifically for insurer or broker queries.

---

## 5. Email authentication signals

### Takeaway
SPF, DKIM and DMARC catch *exact-domain spoofing* only. They pass on lookalike domains the attacker owns and on compromised real broker mailboxes (vendor email compromise, VEC), which are the dominant premium-diversion paths. Use them as risk features alongside lookalike distance, domain age and "first time this sender sent bank details".

### Cited Findings
- In VEC, email comes from the vendor's legitimate domain and "pass[es] all the traditional sender authentication methods like SPF, DKIM, and DMARC". A March 2026 campaign had all three passing. Detection has to be behavioural, such as a new IP or device for the vendor, or an unusual billing request or urgency. Abnormal reports 44% of employees engage with VEC attacks (vendor-reported). — [Abnormal: Use case VEC](https://abnormalsecurity.com/resources/use-case-vendor-email-compromise); [Abnormal CISO Guide to VEC (PDF)](https://files.abnormalsecurity.com/production/images/blog/CISO-Guide-to-VEC.pdf); [Abnormal blog](https://abnormal.ai/blog/weaponized-trust-vendor-impersonation)
- Lookalike domains are widespread and are used for low-volume targeted BEC, per Proofpoint 2019 (dated). — [Proofpoint](https://www.proofpoint.com/us/products/digital-risk-protection/domain-fraud-monitoring)
- FBI: enable MFA on email accounts, and verify changes out of band regardless of how authentic the email looks. — [IC3 PSA 2020](https://www.ic3.gov/media/2020/200406.aspx)

### Inferences (Python-implementable signals)
- Parse `Authentication-Results` (RFC 8601) for `spf=`, `dkim=` and `dmarc=`. **Rule:** `dmarc != pass` → block auto and require human review. `dmarc=pass` gives **no** reduction in score.
- Lookalike: normalise the domain (lowercase, IDNA/punycode decode, a confusables skeleton per Unicode TR39 using e.g. the `confusable_homoglyphs` package, and `rn`→`m`, `0`→`o`). Then compute Damerau-Levenshtein distance against known payee domains. A distance of 1–2 *and* not an exact match → block, flag `lookalike_domain`. Any `xn--` label → flag.
- Domain age: WHOIS/RDAP `creation_date`. Under 30 days → block auto; this cutoff is a team choice and is not sourced.
- VEC heuristics: the sender has never before sent an email containing bank details; a reply-to that differs from from; urgency keywords; or bank details differ from master. Any one of these → no auto.

### Gaps
- No current (2025–26) independent statistic was found on the share of BEC that uses newly registered or lookalike domains versus compromised accounts. The M3AAWG/DMARC.org guidance pages were not fetched.

---

## 6. Concrete deterministic rules for premium payments

### Takeaway
Sources support out-of-band call-back, dual control, verification of first-time payees, and checking that the carrier or producer is licensed. The specific numbers (X dollars, N days, tolerance %) are the team's risk appetite and should be shown as configurable policy, not as industry standards.

### Cited Findings
- Verify payment changes via a known number; second sign-off on vendor payment changes. — [IC3 PSA 2023](https://www.ic3.gov/PSA/2023/PSA230609)
- Validate first-use account numbers, including ownership where commercially reasonable. — [Nacha Account Validation FAQs](https://www.nacha.org/system/files/2023-04/Account-Validation-FAQs-Oct-19-2020.pdf)
- Confirm the company or agent is licensed in your state before paying premium. — [NAIC](https://content.naic.org/article/consumer-insight-insurance-fraud)
- A name or payee check before every first-time or credit transfer is now mandated in the UK (CoP) and EU (VoP). — [Pay.UK](https://www.wearepay.uk/confirmation-of-payee-fraud/); [ECB](https://www.ecb.europa.eu/paym/integration/retail/instant_payments/html/instant_payments_regulation.en.html)
- The 2026 Nacha rules expect risk-based monitoring for "false pretenses" (BEC or vendor impersonation) payments. — [Nacha Phase 1](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-1)

### Inferences: rule set (hard vetoes evaluated before S×R×I; all thresholds are config)
```
R1  schema_invalid or payee_id not in master            -> BLOCK
R2  payee.bank_changed_at within HOLD_DAYS (e.g. 5 bd)
    or callback_verified_at < bank_changed_at           -> BLOCK (until verified)
R3  first payment ever to payee AND amount > FIRST_PAY_MAX (e.g. $50k)
                                                        -> BLOCK; else HUMAN (4-eyes)
R4  invoice bank details != master bank details         -> BLOCK + alert "possible BEC"
R5  |invoice_amount - bound_quote.premium_total| / quote > TOL (e.g. 2%,
    or allow taxes/fees/surplus-lines tax line items)    -> HUMAN; > 10% -> BLOCK
R6  sum(paid to payee for policy_id in policy period) + amount
    > bound_quote.total * (1+TOL)                        -> BLOCK (duplicate/overpay)
R7  same (payee, amount, invoice_no) seen in 90 days      -> BLOCK (duplicate)
R8  carrier not licensed/admitted in risk_state AND not on that
    state's excess-lines eligible list (cached from DOI/NAIC) -> BLOCK
R9  broker/producer NIPR licence not active in risk_state -> HUMAN
R10 email dmarc!=pass OR lookalike_domain OR domain_age<30d
    OR reply_to!=from                                     -> no AUTO (min HUMAN); lookalike -> BLOCK
R11 rail == wire AND amount >= FOUR_EYES_MIN (e.g. $250k) -> HUMAN with 2 approvers
R12 kill_switch OR watcher_paused                          -> BLOCK (queue)
R13 any exception/timeout in gateway                       -> BLOCK (fail closed)
final_band = max(sxri_band(S*R*I), max(rule_bands))
```
- Suggested S×R×I mapping for premiums. **Sensitivity**: 1 = < $25k, 2 = < $500k, 3 = ≥ $500k. **Reach**: 1 = known payee with unchanged bank details and matching contact, 2 = known payee with some new attribute, 3 = new payee. **Irreversibility**: 1 = ACH with return window or card, 2 = ACH credit, 3 = wire/RTP/FedNow. Under this mapping, a recurring $40k ACH renewal to a known MGA scores 2×1×2 = 4, which is auto. A $1.2M first-time wire scores 3×3×3 = 27, which is blocked.
- Reality check: at $300K–$5M per year, almost every premium payment falls into HUMAN or BLOCK. That is an honest pitch point: the agent saves *preparation* time, and only small installments or fees auto-execute.

### Gaps
- I found no industry source prescribing a specific invoice-to-quote tolerance for commercial premiums. Taxes, fees, surplus-lines tax and stamping fees legitimately cause deltas, so model them as line items.
- I did not verify a machine-readable source of state excess/surplus-lines eligibility lists (these vary by state). For the demo, seed a fixture.

---

## 7. Securing the local model host and the gateway

### Takeaway
Separate trust domains. The agent process (Ollama plus orchestration) can read mail and POST proposals only. The gateway process holds the MongoDB insert credential, the approval verifier and any payment-rail sandbox keys. Egress is allowlisted per process. Request signing between agent and gateway proves *channel origin*, not *intent*, so it complements gateway rules and cannot replace them.

### Cited Findings
- Coder **Agent Firewall** (formerly "Agent Boundaries", launched Dec 2025) is a process-level firewall. A `config.yaml` allowlist uses rules such as `domain=api.example.com`, `method=GET,HEAD domain=...` and `path=/api/v1/*`. It runs under the `nsjail` jail type (Linux namespaces, needs CAP_NET_ADMIN) or `landjail` (Landlock V4, Linux 6.7+, weaker bypass resistance and no UDP control). Audit logs stream to the Coder control plane (Coder v2.30+). It requires a **Premium** (AI Governance) licence. Caveats: `use_real_dns` permits DNS exfiltration, and the docs say the firewall is being **phased out in favour of broader workspace sandboxing**. — [Coder docs: Agent Firewall](https://coder.com/docs/ai-coder/agent-firewall.md); [Coder launch blog](https://coder.com/blog/launch-dec-2025-agent-boundaries.md)
- Ollama has no auth by default and binds to localhost. Exposure happens through `OLLAMA_HOST=0.0.0.0` or Docker port publishing, which can bypass UFW. — [UpGuard](https://www.upguard.com/blog/understanding-and-securing-exposed-ollama-instances.md); [Cisco](https://blogs.cisco.com/security/detecting-exposed-llm-servers-shodan-case-study-on-ollama)
- OWASP ASI03 Identity & Privilege Abuse: leaked credentials let agents act beyond scope. ASI04 covers supply-chain poisoning of runtime components. — [OWASP](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)
- MongoDB supports user-defined roles with action-level privileges (e.g. `insert` and `find` without `update` or `remove`) on a specific collection, and Atlas supports custom database roles. — [MongoDB privilege actions](https://www.mongodb.com/docs/manual/reference/privilege-actions/); [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/) (from prior knowledge; not fetched this session)

### Inferences (a few hours of Python and ops)
- **Processes:** `agent` (Ollama on 127.0.0.1:11434 and the reader) and `gateway` (FastAPI) run as different Unix users or containers on a private Docker network. Only the gateway has `MONGO_URI_GATEWAY` (insert+find role) and `RAIL_SANDBOX_KEY`. The watcher has a separate read-only role on a redacted view. Load secrets from env or `.env` that is not committed, or from 1Password/Doppler, and never put them in the agent's prompt or tools.
- **Egress:** agent container allows only the mail API (or no network, with mail mounted read-only) plus the gateway URL. Gateway allows Atlas, the rail sandbox and registry lookups. Watcher allows Gemini API and Atlas read. On Coder, encode this as an Agent Firewall allowlist with `use_real_dns: false`; otherwise use Docker `internal: true` networks with a tiny egress proxy.
- **Signed requests:** the agent signs a proposal with `HMAC-SHA256(key_agent, ts ‖ nonce ‖ sha256(body))`. The gateway rejects a skew greater than 60 s or a reused nonce, using a nonce set kept for 5 min. This defeats other local processes or SSRF injecting proposals. It does **not** defeat a hijacked agent, which is why R1–R13 exist.
- **Model integrity:** pin the Ollama model by digest (`ollama show --modelfile`, record the sha256 in the log at startup).
- **Gateway hardening:** run with no shell-outs, `pydantic` strict models, `Decimal` money, and an idempotency key per proposal. Every decision record includes `rules_version_hash`.

### Gaps
- The Coder workspace-sandboxing successor to Agent Firewall was not researched. Check current Coder docs before the demo.
- I did not verify that Atlas free or shared tier (M0) supports custom roles. Some Atlas features are tier-restricted, so check before relying on it.
