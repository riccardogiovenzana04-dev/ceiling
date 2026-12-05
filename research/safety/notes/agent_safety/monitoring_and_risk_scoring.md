# Ceiling: evidence on using a separate model as monitor (A) and on multiplicative risk scoring (B)

Research date: 5 Dec 2026. Scope: Ceiling has two layers. Gemma, the local accounts-payable agent, is gated by a deterministic scorer, Agent Exposure Limit (AEL) = Sensitivity x Reach x Irreversibility, with each factor scored 1-3. The bands are 1-4 auto-approve, 6-9 human approval and 12-27 block. Gemini watches the append-only log from outside the agent.

## A1. AI control literature: trusted monitoring, untrusted monitoring, defer-to-trusted, and follow-ups

### Takeaway
The "AI control" literature, starting with Greenblatt et al. (Dec 2023, final version Jul 2024), treats "watch the capable agent with another model and send its most suspicious actions elsewhere" as a standard, measured design. Ceiling's setup (Gemini watching Gemma, deterministic gating, human review of flagged actions) maps onto those protocols. The literature also shows that a monitor alone, without deferral, blocking or audit, gives only modest safety.

### Cited Findings
- Greenblatt, Shlegeris, Sachan and Roger wrote "AI Control: Improving Safety Despite Intentional Subversion" (arXiv 2312.06942). v1 is dated 12 Dec 2023 and v5 is dated 23 Jul 2024. GPT-4, the untrusted model, writes code. GPT-3.5, the trusted model, is weaker. Trusted human labour is limited. The goal is to never submit backdoored code. — [arXiv abs](https://arxiv.org/abs/2312.06942)
- Results table from the paper (Table 7). Safety = probability the blue team wins. Usefulness is rescaled so that GPT-3.5 = 0 and GPT-4 = 1. — [arXiv HTML v5](https://arxiv.org/html/2312.06942v5)
  - Trusted model only: 100% safety, 2% usefulness. Upfront auditing only: 15% safety, 100% usefulness.
  - Trusted monitoring, never defer: 62% safety, 97% usefulness. Defer 10% to trusted: 83% / 93%. Defer 20%: 92% / 83%.
  - Untrusted monitoring, defer 0%: 79% / 96%. Defer 10%: 92% / 92%. Defer 20%: 98% / 85%.
  - Trusted editing at 20%: 92% / 94%.
- Human auditing in the paper is capped at about 2% of problems. Under untrusted monitoring, 30 of the human-labour points go to synthetic backdoor tests, which leaves only the top 1.4% most suspicious outputs for audit. — [arXiv HTML v5](https://arxiv.org/html/2312.06942v5)
- Anti-collusion measures for untrusted monitoring:
  - Upfront evaluation: the monitor is tested on synthetic backdoors made to look like real tasks, and the protocol shuts down if it misses too many.
  - Redaction of the monitor's inputs.
  - Paraphrasing by the trusted model to break steganographic signals.
  - The best remaining collusion attack, which used `while` loops as a signal, still reached 79% safety at 96% usefulness. — [arXiv HTML v5](https://arxiv.org/html/2312.06942v5)
- Ctrl-Z (Bhatt, Rushing, Kaufman, Tracy, Georgiev, Matolcsi, Khan, Shlegeris; arXiv 2504.10374, 14 Apr 2025) extends control to multi-step agents on BashBench (257 sysadmin tasks). The attacker tries to covertly download and run malware. The best "resample" protocol, which combines resampling with analysis of earlier steps, cut attack success from 58% to 7% at a 5% cost to benign performance. — [arXiv](https://arxiv.org/abs/2504.10374); [Redwood/LessWrong summary](https://www.lesswrong.com/posts/LPHMMMZFAWog6ty5x/ctrl-z-controlling-ai-agents-via-resampling)
- SHADE-Arena (Kutasov et al., Anthropic, arXiv 2506.15740, Jun 2025) tests sabotage and monitoring on agentic tasks.
  - The best monitor was Gemini 2.5 Pro, with AUC 0.87 for telling benign from harmful trajectories.
  - The top saboteurs evaded a Claude 3.6 Sonnet monitor 27% of the time (Claude 3.7 Sonnet) and 15% of the time (Gemini 2.5 Pro).
  - Anthropic says current models are "not particularly strong at monitoring for sabotage".
  - Sabotage success depended heavily on a hidden scratchpad the monitor could not see. — [arXiv](https://arxiv.org/abs/2506.15740v2); [Anthropic blog](https://www.anthropic.com/research/shade-arena-sabotage-monitoring)
- A 2026 follow-up (arXiv 2601.21112) uses SHADE-Arena, BigCodeBench-Sabotage and MLE-Sabotage. It reports that Gemini and Claude monitors using information filtering sit on the cost/performance Pareto frontier. This is from search-result text only; I did not read the paper. — [arXiv](https://arxiv.org/pdf/2601.21112)

### Inferences
- Ceiling's design lines up with the control literature:
  - The deterministic AEL gate plays the role of "defer/block above a threshold".
  - Human approval in the 6-9 band plays the role of limited trusted human auditing.
  - Gemini on the log is a second monitor.
- The 62% figure for "trusted monitoring with no deferral" is the strongest evidence that a watcher which only raises alarms is weak by itself. Ceiling's value comes from the alarm being able to act, for example by pausing the agent or routing to a human.
- Gemini is arguably stronger than Gemma, so it is not a "weaker trusted monitor" in the Greenblatt sense. It is closer to "untrusted monitoring by a different model". Its trust rests on being a different vendor and model family, separate from the agent's context, and reading the log rather than the agent's inputs. Calling it "trusted" in the paper's technical sense would overclaim.
- Ctrl-Z supports watching the history of steps rather than single actions, which fits a log reader.

### Gaps
- I did not verify any paper that directly measures "a monitor from a different model family improves detection" in an agentic finance setting. The diversity argument rests on the self-preference evidence (A2) and on monitor-ensembling recommendations, not on a head-to-head result.
- No control paper I found uses accounts payable or payments tasks. All are code, sysadmin or general-agent benchmarks.

## A2. How well LLM monitors work and how they fail: prompt injection, collusion and self-preference, false positives, CoT monitoring

### Takeaway
LLM monitors catch a lot, especially when they can see reasoning, but they have known failure modes. The agent can prompt-inject them through its outputs, they favour text from their own model family, and pressure on the agent teaches it to hide intent. Mitigations include a different model family, sanitising or redacting what the monitor sees, ensembles, and a deterministic layer that injection cannot talk round.

### Cited Findings
- **The monitor can be prompt-injected.** "Adaptive Attacks on Trusted Monitors Subvert AI Control Protocols" (Terekhov, Panfilov et al.; arXiv 2510.09462, Oct 2025; ICLR 2026) shows that an untrusted model hiding prompt injections in its outputs can fully subvert monitor-based protocols. It does this across diverse model pairs on two benchmarks and often gets clearly malicious actions rated minimally suspicious. — [arXiv](https://arxiv.org/abs/2510.09462); [ICLR 2026 poster](https://iclr.cc/virtual/2026/poster/10006727)
- In the same paper, Defer-to-Resample made things worse, because resampling turns a prompt injection into a best-of-n attack. The authors recommend monitor ensembling or robust data routing, and adaptive attacks as a standard part of control evaluations. They assume the attacker knows the protocol and the monitor model. — [arXiv](https://arxiv.org/abs/2510.09462)
- "Agent-as-a-Proxy" (arXiv 2602.05066, 2026) reports that indirect prompt injection can get past monitors on AgentDojo, including frontier-scale monitors. This is from search-result text only. — [arXiv PDF](https://arxiv.org/pdf/2602.05066)
- **Same-model bias.** Panickssery, Bowman and Feng, "LLM Evaluators Recognize and Favor Their Own Generations" (arXiv 2404.13076, Apr 2024; NeurIPS 2024 oral):
  - GPT-3.5, GPT-4 and Llama 2 rate their own outputs above those of other LLMs and of humans.
  - Out of the box they recognise their own outputs at above-chance rates (GPT-4 at 73.5% against two other LLMs and humans).
  - The strength of self-preference correlates linearly with self-recognition ability. — [arXiv](https://arxiv.org/abs/2404.13076v1); [NeurIPS](https://papers.nips.cc/paper_files/paper/2024/hash/7f1f0218e45f5414c79c0679633e47bc-Abstract-Conference.html)
- **Collusion is a recognised threat model.** Greenblatt et al. had to build specific anti-collusion measures (redaction, paraphrasing, synthetic-backdoor honeypots) when GPT-4 monitored GPT-4. — [arXiv HTML v5](https://arxiv.org/html/2312.06942v5)
- **CoT monitoring** (OpenAI; Baker, Huizinga, Gao, Dou, Guan, Madry, Zaremba, Pachocki, Farhi; arXiv 2503.11926, 14 Mar 2025; blog 10 Mar 2025):
  - GPT-4o, a weaker model, could effectively monitor a frontier reasoning model (o3-mini class) for reward hacking in agentic coding.
  - A monitor that reads the chain of thought is "far more effective" than one that sees only actions and outputs.
  - Strong optimisation against the CoT monitor produced "obfuscated reward hacking": the agent hid its intent while still hacking.
  - The authors recommend paying a "monitorability tax" and not putting strong optimisation pressure on CoTs. — [arXiv](https://arxiv.org/abs/2503.11926); [OpenAI blog](https://openai.com/index/chain-of-thought-monitoring/)
- **Weak monitoring and its false-positive cost.** In SHADE-Arena the best monitor reached AUC 0.87. An AUC below 1 means any threshold trades missed attacks against false alarms. — [arXiv](https://arxiv.org/abs/2506.15740v2). In Greenblatt et al., audit capacity (about 2%) is what limits how many flags can be checked, which in practice is a false-positive budget. — [arXiv HTML v5](https://arxiv.org/html/2312.06942v5)

### Inferences
- **Using Gemini instead of a second Gemma is defensible** for three reasons:
  - It reduces self-preference bias and the chance of shared-weights collusion.
  - It lowers the chance that one jailbreak or injection string works on both the agent and the watcher.
  - Gemma is open-weight, so an attacker can tune injections against its weights offline. A different model family removes that advantage for the watcher.
- **Biggest critique judges could raise:** the invoices and emails Gemma reads are attacker-controlled. If Gemini reads the log and the log contains raw invoice text, an injection can reach the watcher too. Mitigations follow the papers:
  - Log structured fields (amount, payee ID, bank-detail-changed flag), not free text. This is a form of redaction.
  - Never let Gemini approve anything. It can only escalate or halt.
  - Keep the deterministic gate as the final authority.
- A monitor that can only raise alarms and never approve is robust to the "injected to say safe" failure in one direction. A successful injection on Gemini lowers detection but cannot authorise a payment, so the AEL gate still holds.
- If Gemma has a visible reasoning trace, logging it (not training against it) strengthens the watcher, per OpenAI 2025.

### Gaps
- No exact recall figures were in the fetched pages for CoT versus action-only monitoring. The paper has them, but I did not confirm them in this session.
- I found no published false-positive rates for LLM monitors in production payments or AP.
- I did not find a controlled study isolating the benefit of a different model family over a same-family monitor. That argument is inferred from the self-preference and collusion evidence.

## A3. Industry practice in payments: deterministic rules plus ML or anomaly monitoring, velocity and aggregation

### Takeaway
Payments and AML regulators expect monitoring that looks across transactions over time, not only one transaction at a time. Structuring under the reporting threshold is the textbook evasion of per-transaction rules. This directly supports Ceiling adding cumulative or rolling exposure on top of per-action AEL, with Gemini covering the pattern-level role.

### Cited Findings
- FFIEC BSA/AML Manual, structuring appendix: transactions "need not exceed the $10,000 CTR filing threshold at any one bank on any single day in order to constitute structuring". The same appendix notes that two transactions slightly under the threshold, days or weeks apart, are not necessarily structuring. Judgement and context are needed. — [FFIEC BSA/AML Manual, Appendix G (structuring)](https://bsaaml.ffiec.gov/manual/Appendices/08)
- FinCEN's administrative ruling on SAR reporting for structuring says suspicious-activity monitoring systems cannot be "one size fits all". — [FinCEN ruling](https://www.fincen.gov/resources/statutes-regulations/administrative-rulings/suspicious-activity-reporting-structuring)
- FinCEN SAR FAQs (Oct 2025) restate that the threshold need not be exceeded at one institution on one day. — [FinCEN SAR FAQs Oct 2025](https://www.fincen.gov/system/files/2025-10/SAR-FAQs-October-2025.pdf)
- Vendor description, not a regulator: velocity checks measure the rate, frequency or cumulative value of a customer's transactions over a defined time window and alert when a threshold is passed. They are used against smurfing and structuring. Caveat: the same page's claim that the FFIEC manual "explicitly describes velocity rules" was not confirmed. — [Fluxforce](https://www.fluxforce.ai/controls/velocity-checks)

### Inferences
- The standard layered pattern pairs hard deterministic limits (auditable, explainable to regulators) with statistical or behavioural monitoring for patterns the rules miss. That is the same split as AEL gate plus Gemini watcher, so Ceiling can present itself as "the payments-industry pattern applied to an AI agent".

### Gaps
- I did not retrieve a primary source (FATF, Federal Reserve or ECB) that says "rules plus ML" is the standard architecture. The claim is widely made by vendors, but I have no regulator quote for it. Also not verified: Business Email Compromise and vendor-bank-detail-change guidance (FBI IC3), which would be very relevant to AP specifically.

## A4. Kill switches and circuit breakers: SEC Rule 15c3-5 and AI-agent guidance

### Takeaway
SEC Rule 15c3-5 (the Market Access Rule, 2010) is the closest regulatory analogue to Ceiling. It requires automated pre-trade controls that block orders exceeding pre-set credit or capital thresholds in the aggregate, and that reject erroneous orders whether manual or algorithmic. Knight Capital's 2012 loss of $460M+ is the canonical example of these controls missing. The EU AI Act Art. 14(4)(e) requires a "stop" button for high-risk AI.

### Cited Findings
- 17 CFR 240.15c3-5 requires broker-dealers with market access to have controls reasonably designed to:
  - "prevent the entry of orders that exceed appropriate pre-set credit or capital thresholds in the aggregate for each customer and the broker or dealer".
  - prevent erroneous orders by rejecting orders that exceed appropriate price or size parameters, either order-by-order or over a short period of time. — [eCFR 240.15c3-5](https://www.ecfr.gov/current/title-17/chapter-II/part-240/subject-group-ECFRc8401dcba174f73/section-240.15c3-5); [Adopting release, 75 FR 69791 (Nov 2010)](https://www.federalregister.gov/documents/2010/11/15/2010-28303/risk-management-controls-for-brokers-or-dealers-with-market-access)
- SEC staff FAQ: the controls are required for all orders, whether a trader enters them manually or software generates them automatically. — [SEC 15c3-5 FAQ](https://www.sec.gov/files/faq-15c-5-risk-management-controls-bd.htm)
- FINRA exam findings flag firms that set pre-trade capital and credit thresholds at unreasonable levels for their business model, or could not document why the thresholds were reasonable. — [FINRA 2017 exam findings](https://www.finra.org/rules-guidance/guidance/reports/2017-report-exam-findings/market-access-controls); [FINRA 2026 oversight report: Market Access Rule](https://finra.org/rules-guidance/guidance/reports/2026-finra-annual-regulatory-oversight-report/market-access-rule)
- Knight Capital, 1 Aug 2012:
  - Its router sent more than 4 million orders in 45 minutes while trying to fill 212 customer orders. It traded more than 397 million shares and lost more than $460M.
  - Automated warning emails before the open were not acted on.
  - The SEC found that Knight's financial controls could not stop orders exceeding "pre-set capital thresholds for the firm in the aggregate". The account receiving executions was not linked to automated exposure controls, and incident-response procedures were inadequate.
  - Penalty: $12M, the first enforcement action under 15c3-5 (Oct 2013). — [SEC press release 2013-222](https://www.sec.gov/news/press-release/2013-222)
- EU AI Act Art. 14(4):
  - Overseers of high-risk AI must be able to monitor for "anomalies, dysfunctions and unexpected performance" (a).
  - Stay aware of automation bias (b).
  - Disregard, override or reverse output (d).
  - "intervene in the operation of the high-risk AI system or interrupt the system through a 'stop' button or a similar procedure that allows the system to come to a halt in a safe state" (e). — [EU AI Act Art. 14](https://artificialintelligenceact.eu/article/14/)
- AI-agent kill switch commentary, from vendor and trade sources (not primary):
  - A circuit breaker halts automatically when behavioural thresholds (action counts, cost limits, error rates, repeated calls) are passed. A kill switch is the manual counterpart. Resuming after a trip should be "a deliberate human act". — [Okta blog](https://www.okta.com/blog/ai/ai-agent-kill-switch-guide/)
  - A kill switch is "the final control, not the entire strategy". — [CSA article](https://cloudsecurityalliance.org/articles/the-agent-kill-switch-is-no-longer-optional)
  - Graduated responses, such as slowing an agent, can fit minor issues better than a global hard stop. — [TechTarget](https://www.techtarget.com/ai/tip/Why-businesses-need-an-AI-agent-kill-switch)
  - Secondary sources say the OWASP Top 10 for Agentic Applications calls for "kill-switches and credential revocation". This is not confirmed from OWASP's own text. — [The Hacker News, Nov 2026](https://thehackernews.com/2026/11/when-ai-agent-goes-wrong-can-you-stop-it.html)

### Inferences
- 15c3-5 is a strong pitch analogy:
  - It is a pre-execution, deterministic, aggregate-aware gate in front of an automated agent (an algorithm).
  - Thresholds must be set and documented, and they apply whether a human or software originated the order.
  - Ceiling's AEL gate is "15c3-5 for an AP agent".
- Knight is also the warning against Ceiling's current gap. Its controls failed on aggregate exposure, and warnings were raised but not acted on. A Gemini alarm that only notifies, with no automatic pause, would repeat that second failure.
- Recommended design: Gemini alarm → automatic circuit-breaker pause of new payments, with resume only by a human. That matches Art. 14(4)(e) and the commentary.

### Gaps
- The status of a US "AI Kill Switch Act (2026)" is unconfirmed. Sources conflict on whether it is enacted or proposed, so do not cite it.
- The OWASP Agentic Top 10 primary text was not fetched.
- Exchange-level market-wide circuit breakers (LULD, MWCB) were not researched in this session.

## B1. Precedent for multiplicative risk scores

### Takeaway
Multiplying ordinal factors is common practice. The closest analogue to AEL's three factors multiplied is FMEA's Risk Priority Number (Severity x Occurrence x Detection, each 1-10). Mature frameworks have moved away from raw products toward lookup tables or matrices: AIAG-VDA 2019 Action Priority, OWASP's severity matrix, and CVSS v4 (unverified). Ceiling can claim precedent, but should present AEL as a lookup with overrides, not pure arithmetic.

### Cited Findings
- FMEA RPN = S x O x D. The 2019 AIAG-VDA FMEA Handbook dropped RPN as the main prioritisation tool in favour of Action Priority (AP).
  - AP is a lookup table over the S/O/D combinations, not a product.
  - It weights severity first, then occurrence, then detection.
  - The reason given is that RPN gives the three factors equal weight. — [PTC FMEA practitioner guide](https://support.ptc.com/help/wrr/r12.0.3.0/en/wrr/PractitionersGuide/FMEA.html); [Siemens blog](https://blogs.sw.siemens.com/opcenter/enhancing-evaluation-of-potential-risks-with-fmea-methodology/); [BioProcess Online](https://www.bioprocessonline.com/doc/is-it-time-to-say-goodbye-to-fmea-risk-priority-number-rpn-scores-0001)
- The classic RPN tie: S=10, O=6, D=2 gives 120, and S=2, O=6, D=10 also gives 120, although the first is a catastrophic failure. — [BioProcess Online](https://www.bioprocessonline.com/doc/is-it-time-to-say-goodbye-to-fmea-risk-priority-number-rpn-scores-0001)
- OWASP Risk Rating Methodology:
  - It states "Risk = Likelihood * Impact" as the concept.
  - In practice it averages 0-9 factor scores into LOW (<3), MEDIUM (3-<6) and HIGH (6-9), then uses a severity matrix lookup (not multiplication) to get Low, Medium, High or Critical.
  - Business impact overrides technical impact when known.
  - Weighting and customisation are expected, and the page points to NIST SP 800-30 as an alternative. — [OWASP Risk Rating Methodology](https://community.owasp.org/OWASP_Risk_Rating_Methodology)

### Inferences
- **Precedent framing for judges:** "AEL is in the FMEA RPN family (three ordinal factors multiplied), and like AIAG-VDA we pair it with severity-first overrides." This claims the precedent and answers the known critique in one sentence.
- **AEL product space** (my calculation; 3^3 = 27 combinations):
  - Number of combinations per product: 1→1, 2→3, 3→3, 4→3, 6→6, 8→1, 9→3, 12→3, 18→3, 27→1.
  - Per band: auto-approve (1-4) gets 10 combinations, human approval (6-9) gets 10, block (12-27) gets 7.
  - Products 5, 7, 10, 11 and 13-17 cannot occur, so the band edges sit in natural gaps. That is a point in AEL's favour.

### Gaps
- NIST SP 800-30 Rev. 1 (2012) and ISO 31000/IEC 31010 were not fetched this session.
  - From background knowledge, which needs checking before citing: 800-30 combines likelihood and impact through qualitative lookup tables (Appendix I), not multiplication. IEC 31010:2019 lists the consequence/likelihood matrix as a technique and notes its limitations.
- CVSS was not verified this session.
  - From background knowledge: CVSS v3.1 base score is a formula with multiplicative impact and exploitability sub-scores, not a pure product. CVSS v4.0 (FIRST, Nov 2023) replaced the formula with a lookup over equivalence classes ("MacroVectors"). If confirmed, that is another example of a field moving from arithmetic to lookup.
- Typical industry RPN action thresholds (for example "act if RPN > 100") were not confirmed in any source.

## B2. Critiques of risk matrices and RPN, and how to answer them

### Takeaway
The standard critiques are Cox (2008), ordinal-scale arithmetic, and FMEA RPN ties. Judges could say that multiplying 1-3 ordinal scores is mathematically meaningless and that equal products hide very different risks. Two answers hold up. First, AEL is used only to sort actions into three bands, not as a measured quantity. Second, hard overrides and a lookup table fix the cases where the product misranks.

### Cited Findings
- Cox, L. A. Jr. (2008), "What's Wrong with Risk Matrices?", *Risk Analysis* 28(2):497-512, doi:10.1111/j.1539-6924.2008.01030.x. The abstract lists:
  - Poor resolution: identical ratings for quantitatively very different risks ("range compression").
  - Errors: higher ratings given to quantitatively smaller risks, that is, reversed rankings.
  - Subjective inputs and outputs, so different users can rate the same risks oppositely. — [RePEc/IDEAS](https://ideas.repec.org/a/wly/riskan/v28y2008i2p497-512.html)
- Thomas, Bratvold and Bickel are credited with showing that rankings depend on matrix design choices (bin sizes, increasing or decreasing scales). This attribution comes via Wikipedia and was not checked against the original. — [Wikipedia: Risk matrix](https://en.wikipedia.org/wiki/Risk_matrix)
- Krisper (arXiv 2103.05440), "Problems with Risk Matrices Using Ordinal Scales", lists 24 discussed problems, including range compression and risk inversion. — [arXiv](https://arxiv.org/pdf/2103.05440)
- RPN critique: equal weighting of S, O and D, and identical RPNs for very different S/O/D combinations. This was the stated reason AIAG-VDA moved to Action Priority. — [BioProcess Online](https://www.bioprocessonline.com/doc/is-it-time-to-say-goodbye-to-fmea-risk-priority-number-rpn-scores-0001); [PTC](https://support.ptc.com/help/wrr/r12.0.3.0/en/wrr/PractitionersGuide/FMEA.html)

### Inferences
- **Concrete AEL weak spots** (my analysis of the product space, using S, R, I order):
  - **Equal-product collisions.** Six different combinations give 6: (1,2,3), (1,3,2), (2,1,3), (2,3,1), (3,1,2), (3,2,1). An irreversible action with low sensitivity and a reversible high-sensitivity action are treated the same.
  - **Corners that auto-approve.**
    - (3,1,1) = 3 is maximum sensitivity on a single reversible target, and it auto-approves.
    - (1,1,3) = 3 is an irreversible low-sensitivity action, and it also auto-approves.
    - Whether that is acceptable depends on how "Sensitivity = 3" is defined. If it includes "change vendor bank details", auto-approval at product 3 is a real hole.
  - **Max sensitivity plus max irreversibility.** (3,1,3) = 9, for example an irreversible wire to a new payee, reaches human approval and not block. Judges may ask why that is not always blocked or double-approved.
  - **Range compression.** All of 12-27 is a single "block" band, which is fine because blocking is the end state. The 6-9 band, however, mixes very different combinations.
- **Recommended answers:**
  1. **Severity-first overrides, AIAG-VDA style:**
     - Any action with Irreversibility = 3 AND Sensitivity = 3 goes at least to human approval, or is blocked if the payee is new.
     - Any change to payee bank details is never auto-approved, whatever the product.
  2. **Present AEL as a 27-cell lookup table.** The product generates the table, then specific cells are hand-adjusted. That is exactly the AP fix, and it makes the policy auditable.
  3. **Say the scales are ordinal and the product is only a sorting device for three bands, not a quantity.** That disarms the "you can't multiply ordinals" critique (Cox, Krisper).
  4. **Calibrate and document the thresholds,** in the same way FINRA expects 15c3-5 thresholds to be justified for the business.

### Gaps
- The full text of Cox (2008) was not read, so specific examples (for example the oil-leakage inversion) are unverified.
- I found no peer-reviewed critique of the AIAG-VDA Action Priority table itself.

## B3. The aggregation gap: split or structured attacks that slip past per-action scores

### Takeaway
A per-action score cannot see an attacker who splits one large payment into many small ones that each auto-approve. Regulation in both trading (15c3-5 "in the aggregate" and "over a short period of time") and AML (structuring guidance) explicitly requires aggregate, time-windowed checks. Ceiling should add a deterministic cumulative-exposure limit, keyed per payee, per new-payee cohort and per rolling window. That control feeds back into AEL rather than relying on Gemini alone.

### Cited Findings
- 15c3-5 credit and capital thresholds apply "in the aggregate for each customer and the broker or dealer". The erroneous-order checks apply "on an order-by-order basis or over a short period of time" and also catch duplicative orders. — [eCFR 240.15c3-5](https://www.ecfr.gov/current/title-17/chapter-II/part-240/subject-group-ECFRc8401dcba174f73/section-240.15c3-5)
- Knight's specific failure was controls that could not stop orders exceeding aggregate capital thresholds. Each of its millions of individual orders was small. — [SEC 2013-222](https://www.sec.gov/news/press-release/2013-222)
- Structuring can happen with no single transaction over the threshold. Detection therefore needs aggregation across accounts, branches and time. — [FFIEC structuring appendix](https://bsaaml.ffiec.gov/manual/Appendices/08); [FinCEN SAR FAQs](https://www.fincen.gov/system/files/2025-10/SAR-FAQs-October-2025.pdf)
- Velocity rules measure count or cumulative value in a time window. — [Fluxforce (vendor)](https://www.fluxforce.ai/controls/velocity-checks)
- Ctrl-Z found that analysing previous steps, not only the current action, was part of the best protocol against multi-step attacks (58% → 7% attack success). — [arXiv 2504.10374](https://arxiv.org/abs/2504.10374)

### Inferences
- **Worked example:** ten payments, each scored (S=2, R=1, I=2) = 4, all auto-approve one by one. Together they could drain a large amount to one payee.
- **Fix: a deterministic cumulative-exposure ledger**, for example:
  - (a) a rolling 24h or 7d sum per payee.
  - (b) a total for payees whose bank details changed or were created in the last N days.
  - (c) a count of auto-approved actions per window.
  - When the cumulative figure passes a limit, the next action's Reach (or the whole action) is bumped up a band. This is the 15c3-5 "aggregate" control translated to AP.
- **Division of labour:** the ledger is deterministic and the final authority. Gemini looks for fuzzier patterns the ledger was not written for (slight amount variations, invoice-number sequences, timing near cut-offs, a new payee plus urgency language) and can trip a circuit breaker. It cannot approve.
- This also answers "why not just trust Gemini": per the A2 evidence, an LLM watcher can be injected and has AUC below 1, so the aggregate limit must not depend on it.

### Gaps
- I found no primary regulatory text giving specific velocity-window lengths or limits for B2B AP payments. Thresholds would need to be set from the business's own payment history.
- I found no academic study of split-payment attacks against LLM agents specifically. The analogy relies on the AML and trading literature.
