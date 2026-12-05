# Research: why Ceiling's safety design holds

> **Background evidence, not instructions.** The current direction is MGA premium oversight (see [CLAUDE.md](../../CLAUDE.md)). Build from [BUILD_PLAN.md](../implementation/BUILD_PLAN.md). These reports back up the *safety architecture*: the agent proposes, a fixed-rule gateway decides, a hash-chained log, a separate watcher, a kill switch. That architecture carries over unchanged.

Researched on 2026-12-05 by Claude research agents. Each report ends with a "check before quoting" list. Re-check any number before it goes on a slide.

| File | What's in it |
|---|---|
| [agent_safety_evidence.md](agent_safety_evidence.md) | Evidence for each design choice: safety training stripped from open-weight models, prompt injection against tool-using agents (AgentDojo, CaMeL, OWASP), business email compromise (BEC) fraud scale, finance controls Ceiling mirrors, payment-rail finality, tamper-evident logging, AI monitors, risk-scoring precedent, regulation. Also a 12-row table of judge objections with answers. |
| [insured_premium_security.md](insured_premium_security.md) | **Superseded framing (the insured's side).** Kept for its threat model and gateway rules. |
| [notes/](notes/) | The researchers' raw notes with sources, one file per topic. |

## What carries over to MGA premium oversight

- **The 27 → BLOCKED bank-change attack.** Payee bank-detail changes are the main route for BEC fraud. Fixed rules, not the model, must block them. Evidence: `agent_safety_evidence.md`, AP fraud section.
- **"The model gets fooled, the money doesn't move."** Indirect prompt injection succeeds against tool-using agents even when the model is strong. Published designs (CaMeL, "Design Patterns for Securing LLM Agents") put the security outside the model, as Ceiling does.
- **Tamper-evident, not immutable.** A hash chain plus a gateway database user with only INSERT and FIND matches what the build plan already says. Precedents: SEC 17a-4 (WORM storage), NYDFS Part 500.6 (audit trail).
- **A watcher that can only raise an alarm.** AI-control research supports a separate model as a monitor, with known limits. The build plan's choice holds: rules detect, Gemini only explains.
- **Running totals per window.** The $300 skims stay under the $500 single-item alert. Totals over a period catch them. Precedent: SEC Rule 15c3-5 credit and capital thresholds.
- **Trust-account law.** NY Ins. Law §2120 and Reg 29 require premium to be held as a fiduciary in a trust account. That is the legal hook for "trust balance below what is owed" as a hard block.
