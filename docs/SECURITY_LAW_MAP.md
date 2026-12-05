# Security law map: which law applies to each part of Ceiling

A working document for the pitch and Q&A. Go down the table one row at a time: each row is one piece of Ceiling's security layer, the law or standard it answers to, and what that rule actually asks for. Written 5 Dec 2026 against the merged backend v2 ([BACKEND_SPEC.md](BACKEND_SPEC.md)). **Not legal advice.** The demo uses a fictional NY program.

**See it live:** the app's **Security page** (`/security`, data at `GET /api/security`) tests 16 of these controls against the running system and shows each one with its law. Deployment hardening is in [deploy/](../deploy/).

**Status key**
- ✓ = checked against the source text in our research.
- ⚠ = plausible but not yet checked. Confirm before saying it out loud.
- **B** = binding law. **G** = regulator guidance (expected, not law). **S** = voluntary standard or framework that a buyer will ask about.

## 1. Who the rules bind

| Party in the demo | What it is legally | Main rules on it |
|---|---|---|
| **Harbor Insurance** (our user) | A NY-licensed insurer | NY Ins. Law and DFS regs, **23 NYCRR Part 500** (cyber), NY's MGA rule **11 NYCRR Part 33 (Reg 120)**, NAIC #668 where enacted (28 jurisdictions; **NY isn't one**: Part 500 covers it), the NAIC AI bulletin where adopted (30 jurisdictions) |
| **Coastline MGA** (being watched) | A licensed producer acting as MGA | **11 NYCRR Part 33**, which points to **NY Ins. Law §2120** and **Reg 29** (premium is held as a fiduciary, in trust), and Part 500 (every NY licensee) |
| **Ceiling** (us) | Harbor's **third-party service provider** (TPSP) | Not regulated directly. Harbor's Part 500.11 vendor policy and its contract pass the duties down to us (MFA, encryption, breach notice, audit rights) |
| **Google (Gemini), MongoDB, Archil, the VPS host** | Ceiling's sub-processors | Same chain: whatever Harbor's contract requires of us, we require of them. When Harbor brings **its own** Gemini key, Google is Harbor's vendor directly, under a contract Harbor already vetted. |

**Ceiling never moves money.** It is a camera, not a gate: no payment authority, no access to the rails. That keeps it out of payment and money-transmission rules altogether, and is the simplest security claim in the pitch.

**Why the insurer can't shrug it off:** "The acts of the MGA are considered to be the acts of the insurer" (NAIC MGA Act #225 §6; Florida §626.7452 says the same). Coastline's skim is Harbor's problem.

**The one-line version:** the trust-account law is why Ceiling exists. Part 500 is how Ceiling has to be built. The AI guidance is how the agent has to behave.

## 2. The map: each layer → the law

### Why the insurer must watch at all (the reason Ceiling exists)

| Ceiling piece | Law / standard | What it requires | How Ceiling meets it | Binds | Status |
|---|---|---|---|---|---|
| **Trust vs owed check** (the headline number) | **B** NY Ins. Law §2120(a); **11 NYCRR 20.3 (Reg 29)** | Premium collected is held as a fiduciary, not mixed with the MGA's own money. Withdrawals only for premium to insurers, return premium, other fiduciary payments, or earned commission. **No withdrawal may leave the balance below the net premiums received but not yet remitted.** | The daily ledger compares trust balance with what is owed. `trust < owed` is a hard block and a red finding. The $300 skims break exactly this rule. | MGA (duty); insurer (exposed) | ✓ |
| **Unauthorized trust debit, commission above earned** | **B** Reg 29 (allowed withdrawals); California Ins. Code §1733 (diverting premium is theft) | Only listed withdrawal types are allowed. Commission only once it is earned. | Rule R5 flags any trust debit with no matching remittance, refund or commission. The gateway blocks commission above earned. | MGA | ✓ |
| **Continuous oversight of the MGA** | **B** NY **11 NYCRR Part 33 (Reg 120)**, from NAIC MGA Act #225 (some version in every state; CA Ins. Code §769.83–.84; FL §626.7451; TX ch. 4053 is weaker) | A written contract (§33.4). The MGA renders accounts and remits **at least monthly** (§33.5(b)). Funds held as a fiduciary under Reg 29 (§33.5(c)). **"The insurer shall at least semi-annually conduct an on-site review"** of the MGA (§33.6(c); model §5C). | The law sets a floor of a monthly report and a twice-yearly visit. Ceiling checks the same money every day against the bank. The binding-authority tab shows the contract terms and the review calendar. | Insurer and MGA | ✓ |
| **Quarterly reporting, CPA reports** | **G/B** state exam guidance (Indiana DOI exam handbook; Louisiana quarterly MGA account report) | Examiners check quarterly accounts, separate fiduciary accounts, timely payment and the insurer's monitoring procedures | The audit-pack export gives an examiner the monitoring record in one file | Insurer | ✓ (IN, LA) |

### Getting the data in

| Ceiling piece | Law / standard | What it requires | How Ceiling meets it | Binds | Status |
|---|---|---|---|---|---|
| **Signed daily bank feed** | **B** Part 500.15 (encryption of nonpublic information in transit and at rest); **S** NIST CSF 2.0 PR.DS (data integrity) | Encrypt NPI in transit. Make sure the data is what it claims to be. | Each month's feed carries an **HMAC-SHA256 signature with a key the MGA doesn't hold**. An unsigned or altered file isn't used and raises `FEED_GAP`. `/api/verify-evidence` re-checks every signature. **The feed is simulated: in production it comes straight from the bank. Say so.** | Insurer → Ceiling | ✓ 500.15 |
| **Evidence on Archil + SHA-256 fingerprints** | **B** Part 500.6 (audit trail) | Keep records that can **rebuild material financial transactions** for **5 years**, plus audit trails to detect cyber events for 3 years | Every file is hashed on arrival and the hash goes into the log. A later swap shows ✗ on Verify. | Insurer | ✓ |
| **Bordereau data (names, policy numbers, premiums)** | **B** GLBA privacy and safeguards, enforced for insurance by **state** regulators (NAIC #672 privacy, #673 / #668 safeguards), not the FTC; Part 500's broad "nonpublic information" | Protect consumers' nonpublic personal information, limit sharing, contract with service providers | Least data needed. Account numbers shown as last 4 digits only. The demo uses synthetic people. | Insurer, MGA, Ceiling (by contract) | ✓ GLBA split; ⚠ #672 sharing details |

### The locked room and the agent

| Ceiling piece | Law / standard | What it requires | How Ceiling meets it | Binds | Status |
|---|---|---|---|---|---|
| **Sandbox: only this program's folder, read-only, no network** | **B** Part 500.7 (access privileges, least privilege); **G** NYDFS AI letter (16 Oct 2024): data minimisation; **S** NIST CSF 2.0 PR.AA / PR.IR | Users and systems get only the access they need. Limit what data AI systems can reach. | The inspector (standard library only) reads evidence and can't change it or call out. The model is called from outside the room, so a booby-trapped file never sits next to a key. Tested live on Archil. The UI shows where the inspector ran. | Insurer → Ceiling | ✓ |
| **Notebook written by fixed rules, never by a model** | **G** NAIC AI Model Bulletin (governance and documentation of AI systems); **S** OWASP LLM Top 10 (data and memory poisoning) | Know what each AI system does and keep it from corrupting records | Detection and running totals are plain code, so a booby-trapped file can't rewrite memory | Insurer | ✓ bulletin; S |
| **Agent (Gemini Flash-Lite): proposes only, never acts** | **G** NAIC AI Model Bulletin (**30 adopters**: 28 states, DC and PR, per NAIC's map of 3 Dec 2026); **G** FSB consultation on agentic AI (June 2026); **G** MAS SAFR paper (2026); **S** Singapore Model AI Governance Framework for Agentic AI (Jan 2026); **S** OWASP LLM06 "excessive agency"; **S** NIST AI RMF | A written AI program: governance, risk controls, human oversight. Limit agent autonomy and tool access. Restrict agents' direct access to payment rails. | The agent has no database, bank or Archil credentials, no email, no Approve button. MGA-written text goes only in a block marked `UNTRUSTED`. Its output is a proposal the gateway judges. Offline, saved proposals are used and labelled. | Insurer | ✓ |
| **Insurer's own model key, stored encrypted** | **B** Part 500.15 (encryption); **B** Part 500.7 (access); **S** NIST CSF 2.0 PR.DS | Protect secrets and NPI at rest. Limit who can see them. | AES-256-GCM, bound to the tenant (a record copied to another tenant fails), **write-only**: no endpoint ever returns it. The master key lives only in the server's `.env`. | Ceiling | ✓ |
| **Data sent to the model** | **B** Part 500.11 (Google is a TPSP); **B** GLBA / #672 (sharing NPI with a service provider needs a contract); **G** NYDFS Oct 2024 letter (third-party AI, data minimisation) | Vet the vendor, contract for security, send the least data possible. The NYDFS letter specifically says to stop NPI going to public AI tools and to get extra warranties from vendors that use AI. | Findings, IDs and amounts, with accounts as last 4 digits. Never raw files. A paid API under the insurer's own key, not a public chatbot. Option for later: run an open-weight model (Gemma) on the insurer's own hardware, so no AI vendor sees the data at all. | Insurer → Ceiling → Google | ✓ 500.11, NYDFS letter; ⚠ #672 service-provider wording |
| **Model text shown as "AI summary (unverified)"** | **G** NAIC AI Model Bulletin (human oversight, explainability) | People must know what came from AI | Findings come from fixed rules. Model text can't set or clear a finding, and it is labelled. | Insurer | ✓ |
| **Not applicable (say so if asked)** | EU AI Act high-risk rules; NY Circular Letter 7 (2024); Colorado SB21-169; NAIC's draft framework for third-party data and model vendors (open for comment until 31 Dec 2026) | EU high-risk is about credit scoring of people and life/health pricing. CL7, Colorado and the NAIC vendor framework are about underwriting and pricing. | Ceiling doesn't price or underwrite anyone. EU AI Act Articles 9, 12 and 14 are still a good **reference** for risk management, logging and human oversight. | n/a | ✓ |

### Deciding and approving

| Ceiling piece | Law / standard | What it requires | How Ceiling meets it | Binds | Status |
|---|---|---|---|---|---|
| **Deterministic gateway, S×R×I bands** | **G** FSB June 2026 (human checkpoints for high-risk actions, dual authorisation above a value threshold); **G** MAS SAFR ("disposition engine": deny / escalate / auto); **S** COSO segregation of duties | Controls sit outside the AI. Higher-risk actions need a person. | Scores come from code, never the model. 1–4 auto, 5–11 human, 12–27 blocked. Also blocked: kill switch on, unknown action, no matching finding, anything that looks like an account number. | Insurer | ✓ |
| **Hard block: payee or bank change never by email (the …9999 email, 27 → blocked)** | **G** NYDFS Oct 2024 letter (deepfakes and social engineering: verify through a separate channel); **G** crime-policy conditions and carrier loss-control advice (callback on a known number, dual authorisation) | No change to payment instructions on the strength of a message alone | `update_payee` is always blocked for the agent. Bank details come only from the gateway's own records. A change needs a human and an out-of-band callback. | Insurer | ✓ |
| **Human approval is a button, never a chat message** | **B** Part 500.12 (MFA for every user, in force since 1 Nov 2025); **G** NYDFS Oct 2024 letter (MFA that resists deepfakes: avoid authentication by SMS, voice or video); **B** Part 500.7 (privileged access) | Strong login for anyone who can approve. Approvals tied to a person. | Each approval is bound to one exact proposal, **re-runs the gateway first**, and is logged with Maya's name. Text in a document can't approve anything. **Gap:** the demo login is a password (HTTP Basic). Production needs MFA, ideally phishing-resistant, to meet 500.12. | Insurer → Ceiling | ✓ |

### The record

| Ceiling piece | Law / standard | What it requires | How Ceiling meets it | Binds | Status |
|---|---|---|---|---|---|
| **Hash-chained audit log in MongoDB (`audit_events`)** | **B** Part 500.6 (5-year financial audit trail); **S** NIST CSF 2.0 DE.CM; EU AI Act Art. 12 as a reference | Records that let you rebuild what happened and spot tampering | Every proposal, decision, approval and file hash is chained. Verify shows ✗ at the exact edited event. | Insurer | ✓ |
| **App's database login can insert, never edit or delete** | **B** Part 500.7 (limit privileged accounts, review access at least yearly) | Nobody gets more access than the job needs | The app can't edit or delete log entries, so even a reset starts a new `program_id`. The agent has no DB access at all. | Insurer → Ceiling | ✓ |
| **Head hash anchored outside MongoDB** | **S** good practice; SEC Rule 17a-4 WORM as an **analogy only** (it binds broker-dealers, not insurers) | An admin who can rewrite the database shouldn't be able to rewrite history unnoticed | Planned: each month's root hash anchored on Archil, so even a full rewrite of Atlas fails Verify. Until then, say so. Call it **tamper-evident**, never immutable. | Ceiling | ✓ (anchor is next on the build list) |
| **Record retention** | **B** **11 NYCRR 243.2(b) (Reg 152)**: **6 calendar years**, or until the exam report is filed if later, covering policy records, claim files and financial records (ledgers, journals, trial balances), in readable form; MGA records follow it (§33.5(d)); **B** Part 500.6 (5 years) | Keep records for the longer period and produce them readably to examiners | Keep the log and evidence **6 years**: Reg 152 is longer than Part 500's 5. Export on demand. | Insurer, MGA | ✓ |
| **Audit pack export** | **B** MGA Act #225 §4D / NY Part 33: the insurer may access and copy the MGA's records "in a form usable by the insurer", and the regulator gets "all books, bank accounts and records"; state exam guidance | Give examiners and auditors the oversight record | One JSON file: findings, decisions, approvals, hashes, Verify result | Insurer | ✓ |

### When something goes wrong

| Ceiling piece | Law / standard | What it requires | How Ceiling meets it | Binds | Status |
|---|---|---|---|---|---|
| **Kill switch** | **B** Part 500.16 (incident response and business continuity plans); **G** FSB June 2026 (kill switches); **S** Singapore agentic framework | Be able to contain an incident fast | One switch blocks every new agent proposal. Monitoring and logging carry on. | Insurer | ✓ |
| **Breach / cyber event notice** | **B** Part 500.17(a): notify DFS **within 72 hours** of an incident at the insurer **or at a third-party service provider**, so an incident at Ceiling starts Harbor's clock; **24 hours** for an extortion payment; **B** NAIC #668 §6 (72 hours to the commissioner; §6D: a vendor's incident counts as the insurer's own); **B** NY SHIELD Act: a business that complies with Part 500 is **deemed compliant** with SHIELD's safeguards (GBL §899-bb(2)(b)(i)) | Notify fast. The vendor must tell the insurer in time for the insurer to meet its 72 hours. | Ceiling's contract commits it to tell Harbor **within 24 hours**. The log shows what happened and when. | Insurer; Ceiling by contract | ✓ |
| **Yearly sign-off** | **B** Part 500.17(b) (annual compliance certification to DFS, by 15 April ⚠ date); **B** #668 (domestic insurers certify by 15 Feb) | Board/CISO-level attestation | The Rules & thresholds page and the log give the evidence for oversight of the MGA program | Insurer | ✓ |

### Ceiling as a vendor

| Ceiling piece | Law / standard | What it requires | How Ceiling meets it | Binds | Status |
|---|---|---|---|---|---|
| **Harbor's due diligence on us** | **B** Part 500.11(a)–(b): a written, risk-based vendor policy (vetting, minimum practices, due diligence, periodic reassessment). The contract must cover **(1) MFA and access controls, (2) encryption of NPI in transit and at rest, (3) notice of cybersecurity events, (4) the vendor's security representations and warranties**; **B** NAIC #668 §4F (due diligence; vendor keeps "appropriate administrative, technical, and physical measures"); **G** NAIC AI bulletin §3, item 4.2 (contracts give the insurer **audit rights or audit reports** and require cooperation with regulators) | The insurer must vet and keep reviewing every vendor that touches its systems or NPI | Our contract terms map one to one: MFA, AES-256-GCM and TLS, 24-hour notice, written security warranties, audit rights. We list our sub-processors (Google, MongoDB, Archil, the VPS host). | Harbor → Ceiling | ✓ |
| **What a buyer will ask for** | **S** SOC 2 Type II, ISO/IEC 27001; for the AI side ISO/IEC 42001 and NIST AI RMF. No regulator requires them by name: they are how a vendor satisfies the audit-report clause above. | Independent proof that our controls work | Not yet. Roadmap item: SOC 2 Type II first, because US insurers ask for it. | Ceiling | ✓ (industry practice) |
| **VPS hardening** | **B** Part 500.7, 500.12, 500.15 via Harbor's contract; **S** NIST CSF 2.0 | Least access, MFA, encryption | [deploy/](../deploy/): HTTPS and HSTS via Caddy, ufw 22/80/443 only, SSH keys only, a sandboxed systemd unit, `.env` at mode 600, Atlas insert-only roles and an IP allowlist. In the app: CSP, cross-site POSTs refused, login lockout | Ceiling | ✓ |

## 3. Gaps to own in Q&A (don't hide them)

1. **The MGA uploads its own bank statements in the demo.** A fingerprint proves the file didn't change after upload, not that it's real (Vesttoo used forged letters of credit). The production fix is the signed feed straight from the bank.
2. **An Atlas admin can rewrite the log.** That's why it's "tamper-evident" and why the head hash lives outside MongoDB.
3. **The model is a third-party AI service.** That's why it gets IDs, amounts and last-4 digits only, why MGA text is marked untrusted, and why no decision depends on its words. The insurer can bring its own key, so Google is a vendor it has already vetted.
4. **The demo login is a password, not MFA.** Part 500.12 requires MFA. It's a production item, not a design gap.
5. **Ceiling on a VPS is itself a vendor** to Harbor. Everything in "Ceiling as a vendor" applies to us.
6. **Small MGAs may sit outside #668.** Licensees with fewer than 10 employees are exempt from its security-program section (§9A(1)). That's one more reason the *insurer* has to watch: the delegate may have the thinnest controls.
7. **No AI rule yet names agents that touch money.** We follow the closest guidance (FSB 2026, MAS SAFR, Singapore's agentic framework, NYDFS 2024) and keep the deciding step in plain code.

## 4. Why now (for the opening)

- Affiliated MGA programs were the **third-leading cause of insurer impairment** from 2000 to 2022 (AM Best, Dec 2024) ⚠ secondary.
- Delegated-authority premium was **$108.7bn in 2025, up 17.8%**. The US fronting market is about **$30bn** (AM Best, Sept 2026) ⚠ secondary.
- **Vesttoo (2023):** more than 60 fake letters of credit, over $4bn. Paper the delegate supplies can be forged. That's why the bank feed must come from the bank.
- The NAIC has just adopted market-conduct recommendations focused on overseeing MGAs and TPAs (reported 3 Dec 2026) ⚠ secondary.

## 5. Pitch lines

- "New York law already says the MGA must never let the trust account fall below what it owes the insurer, and that the MGA's acts are the insurer's acts. The law asks for a monthly report and a visit twice a year. Ceiling checks it every day, against a bank feed the MGA can't sign."
- "The model can be fooled. That's allowed. It can't move money, change a bank account or approve anything. A rule-checker in plain code decides, and every step goes in a log that shows any edit."
- "We built it the way Part 500.11 expects a vendor to work: access controls and MFA, encryption, breach notice inside Harbor's 72-hour clock, written security warranties, plus an audit trail that shows any edit and a kill switch."

## Sources

- Trust-account law and Reg 29 quotes: [research/safety/notes/insured_premiums/payment_flow_and_verification.md](../research/safety/notes/insured_premiums/payment_flow_and_verification.md)
- MGA oversight and exam guidance: [research/go-to-market/mga_delegated.md](../research/go-to-market/mga_delegated.md)
- Part 500, #668, AI rules, GLBA: [research/safety/notes/insured_premiums/insurance_cyber_regulation.md](../research/safety/notes/insured_premiums/insurance_cyber_regulation.md)
- EU AI Act, NIST, FSB, MAS, Singapore, OWASP: [research/safety/notes/agent_safety/regulation_and_standards.md](../research/safety/notes/agent_safety/regulation_and_standards.md)
- New for this map: [research/safety/notes/law_map/](../research/safety/notes/law_map/)
