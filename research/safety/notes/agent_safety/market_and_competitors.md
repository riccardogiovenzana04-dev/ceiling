# Market and competitors: agentic payments and AI-agent safety (positioning "Ceiling")

Scope note: research done 5 Dec 2026, mostly through web search result summaries plus one full-page fetch. Vendor marketing figures are marked as such. Analyst market sizes are commercial **estimates**, and their scope definitions differ a lot.

Ceiling, for reference: an AP agent on a local open-weight model; a deterministic external gateway scores each proposed payment (Sensitivity x Reach x Irreversibility) and then auto-approves it, sends it to a human, or blocks it; an append-only log; a separate watcher model; a kill switch.

---

## Q1. Agentic commerce/payments rails: how does each limit what an agent can spend?

### Takeaway
Since April 2025 every major rail has shipped an "agent can pay" primitive: Visa, Mastercard, Google AP2, Stripe/OpenAI ACP, PayPal and Coinbase x402. Their controls are **credential-scoped**: a tokenised card or token per agent, a max amount, expiry, a merchant scope, and a signed user mandate. These are built for **consumer checkout** (B2C shopping). None of them scores an individual B2B supplier payment for risk, such as a new payee, a changed bank details request or an irreversible rail. Ceiling's gateway sits upstream of these rails, inside the company, so it is complementary rather than competing.

### Cited Findings
**Mastercard Agent Pay (announced 29 Apr 2025, one day before Visa)**
- Mastercard issues an "Agentic Token" that stands for the cardholder's card and is scoped to one agent and one commerce policy. Only registered, verified AI-agent providers may use agentic tokens. The program includes alerts, transaction limits and revocation. — [American Banker](https://www.americanbanker.com/payments/news/visa-mastercard-launch-payments-for-agentic-ai); [TechCrunch, 30 Apr 2025](https://techcrunch.com/2025/04/30/visa-and-mastercard-unveil-ai-powered-shopping)
- Reusable credentials operate within set spending limits and an approved-merchant list until the consumer revokes access. — [Digital Commerce 360, 6 May 2025](https://www.digitalcommerce360.com/2025/05/06/visa-mastercard-ai-agentic-commerce/)
- Mastercard published a "Trust for agentic commerce" white paper in 2026. — [Mastercard PDF](https://www.mastercard.com/content/dam/mccom/shared/news-and-trends/stories/2026/trust-for-agentic-commerce-white-paper/Trust%20for%20agentic%20commerce%20white%20paper.pdf)

**Visa Intelligent Commerce (announced 30 Apr 2025) and Trusted Agent Protocol (14 Oct 2025)**
- Visa uses tokenised credentials so a consumer's chosen agent can act for them. Consumers set spending limits and conditions on where, when and how agents spend, enforced with real-time transaction data. Visa's developer page says the product is still being developed and deployed and may not be available in all markets. — [Visa Developer](https://developer.visa.com/use-cases/visa-intelligent-commerce-for-agents); [TechCrunch](https://techcrunch.com/2025/04/30/visa-and-mastercard-unveil-ai-powered-shopping)
- The Trusted Agent Protocol (14 Oct 2025) lets merchants cryptographically recognise legitimate agents and tell them apart from malicious bots. Visa cited a 4,700% surge in AI-driven traffic to US retail sites. Visa said it would align TAP with OpenAI/Stripe's ACP and Coinbase's x402. — [Visa press release](https://usa.visa.com/about-visa/newsroom/press-releases.releaseId.21716.html); [Help Net Security, 14 Oct 2025](https://www.helpnetsecurity.com/2025/10/14/visa-trusted-agent-protocol/)
- Visa and OpenAI announced a partnership in June 2026 at Visa's Payments Forum. Users can set guardrails on the OpenAI agent (a spending limit, permitted merchant types, and when a human must approve a payment), and payments use tokenised Visa credentials plus real-time authorisation and fraud monitoring. No launch date was given. — [Digital Commerce 360, 12 Jun 2026](https://www.digitalcommerce360.com/2026/06/12/visa-openai-agent-led-payments/)
- A critic quoted in coverage: an agent can be trusted and still misunderstand an instruction or spend more than it was allowed to. — [American Banker (risk tools)](https://www.americanbanker.com/payments/news/mastercard-visa-launch-agentic-ai-risk-tools)

**Google Agent Payments Protocol, AP2 (launched 16 Sep 2025)**
- An open protocol that extends Google's Agent2Agent (A2A) protocol and works with MCP. More than 60 launch partners, including Adyen, American Express, Mastercard, PayPal and Worldpay. — [Google Cloud blog](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol/?hl=en); [TechCrunch, 16 Sep 2025](https://techcrunch.com/2025/09/16/google-launches-new-protocol-for-agent-driven-purchases)
- **Mandates** are cryptographically signed records of user authorisation. An **Intent Mandate** records the user's request and its constraints (such as price caps and timing) and can be pre-signed so the agent can act while the user is absent. A **Cart Mandate** locks the exact items, prices and terms, and the user's signature on it is non-repudiable proof of approval. A **Payment Mandate** is a minimal credential derived from these that tells networks and issuers an agent was involved. — [Google Cloud blog](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol/?hl=en); [Descope explainer](https://www.descope.com/learn/post/ap2); [Worldline docs](https://docs.connect.worldline-solutions.com/documentation/ConnectAI/agent-payments-protocol-ap2)

**Stripe + OpenAI Agentic Commerce Protocol (ACP) and Instant Checkout (Sep 2025)**
- OpenAI launched Instant Checkout in ChatGPT, starting with Etsy sellers, through ACP, which it co-developed with Stripe. — [Visa/OpenAI coverage, Digital Commerce 360](https://www.digitalcommerce360.com/2026/06/12/visa-openai-agent-led-payments/)
- Stripe's **Shared Payment Token (SPT)** is a limited reference to a payment method held in the agent's Stripe account. It carries usage limits and an expiry window and never exposes PANs. `usage_limits` sets the max amount and expiry, and the agent sets the max amount to the transaction total. Each token is scoped to one seller and can be revoked or monitored through webhooks. SPT is a private preview, available in the US, Canada and some EU countries. — [Stripe docs: SPT](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens); [Stripe blog](https://stripe.com/ae/blog/introducing-our-agentic-commerce-solutions)
- In OpenAI's Delegated Payment Spec, the token is single-use and bounded by a max amount and expiry, and the credentials cannot be used outside the user-approved purchase. — [OpenAI Delegated Payment Spec](https://developers.openai.com/commerce/specs/payment)
- By March 2026 OpenAI said it was moving Instant Checkout into individual apps, which the trade press describes as scaling back agentic checkout inside ChatGPT. — [Digital Commerce 360](https://www.digitalcommerce360.com/2026/06/12/visa-openai-agent-led-payments/)

**PayPal Agent Toolkit and MCP server (Apr 2025)**
- MCP server announced 2 Apr 2025, in local and hosted remote versions. — [PayPal dev blog](https://developer.paypal.com/community/blog/paypal-model-context-protocol/)
- Agent Toolkit released 14 Apr 2025. It is a library that exposes PayPal APIs through function calling to the OpenAI Agents SDK, LangChain, Vercel AI SDK and MCP. Refund and subscription tools were added on 16 Jun 2025. — [PayPal dev blog](https://developer.paypal.com/community/blog/paypal-agentic-ai-toolkit/); [GitHub](https://github.com/paypal/agent-toolkit/); [InfoQ](https://www.infoq.com/news/2025/04/paypal-mcp-ai-toolkit)
- PayPal is also an AP2 launch partner. — [TechCrunch](https://techcrunch.com/2025/09/16/google-launches-new-protocol-for-agent-driven-purchases)

**Coinbase x402 (launched 6 May 2025)**
- An HTTP-402-based protocol for instant stablecoin payments over HTTP. Launch collaborators were AWS, Anthropic, Circle and NEAR. The x402 Foundation was co-founded by Coinbase and Cloudflare. — [Coinbase launch post](https://www.coinbase.com/developer-platform/discover/launches/x402); [Cloudflare blog](https://blog.cloudflare.com/x402)
- Payments MCP (23 Oct 2025) gives LLMs a wallet and an onramp and works with Claude Desktop/Code, Codex and Gemini. — [Coinbase](https://www.coinbase.com/developer-platform/discover/launches/payments-mcp)

### Inferences
- All of these rails put the limit on the **credential**: a token per agent, with an amount cap, expiry and merchant scope. None evaluates a payment's **context**, for example whether the payee is new, whether the bank details changed yesterday, or whether the rail is reversible. Ceiling's Sensitivity x Reach x Irreversibility score is a **policy layer above the rail**. It could sit in front of any of them, or in front of ACH or wire, where no agent token exists.
- The rails are **consumer-checkout-shaped**: cart, merchant, shopper. B2B accounts payable runs mostly on ACH, wire and virtual card to suppliers, and none of these protocols addresses supplier master-data risk. This is Ceiling's clearest opening.
- AP2's "human-present vs. human-absent" mandate split corresponds to Ceiling's auto-approve vs. human-approval outcomes. A good pitch line: "Ceiling decides which mandate tier a payment needs."
- The OpenAI Instant Checkout retreat (Mar 2026) shows that agent payments are hard to get right in production. Judges may find that resonant.

### Gaps
- Exact date of ACP / Instant Checkout launch: the results confirm September 2025, but I did not verify "29 Sep 2025" against a primary source.
- Default or maximum spend-limit values for Visa or Mastercard agent tokens were not published in anything I found.
- I did not find whether any of these rails expose an issuer-side "require human approval above $X" for B2B (commercial card) use.

---

## Q2. AP automation vendors adding AI agents: autonomy and controls

### Takeaway
Incumbent AP platforms shipped named "agents" in 2025–2026, but in the public descriptions the agents mostly **recommend** approvals, while payment release stays behind configurable human approval workflows. The controls are workflow rules inside each vendor's SaaS. They are not an independent, deterministic gateway that sits outside the model, and the vendors do not publish a risk-scoring rationale for them.

### Cited Findings
- **Ramp, "Agents for AP" (launched 7 Oct 2025):** agents for invoice coding, invoice approval and payment processing. — [CPA Practice Advisor, 7 Oct 2025](https://www.cpapracticeadvisor.com/2025/10/07/ramp-launches-accounts-payable-agents/170422/); [PYMNTS](https://www.pymnts.com/news/artificial-intelligence/2025/ramp-adds-ai-agents-invoice-coding-approval-payment-processing/)
  - Ramp's announcement calls them "fully autonomous" and says they code line items, check for fraud, recommend approvals and complete card payments. — [Ramp blog](https://ramp.com/blog/ramp-ap-agents-announcement)
  - The release notes describe a more modest approval role: approvers get the full context of each bill plus a recommendation to approve or reject. Ramp's regional pages mention configurable approval workflows and payment-release approvals, and say capabilities depend on plan and configuration. — [Ramp 2025 release notes](https://ramp.com/blog/2025-release-notes); [Ramp Intelligence (CA)](https://ramp.com/en-ca/intelligence); [Ramp Intelligence (UK)](https://ramp.com/en-gb/intelligence)
  - Ramp had earlier released agents for expense approvals. — [Accounting Today](https://www.accountingtoday.com/news/ramp-releases-ai-agents-for-expense-approvals-analytics)
- **BILL:** its agents include an Invoice Coding agent and a W-9 agent that collects and checks vendor tax forms, plus 2- and 3-way PO matching. Third-party pricing figures disagree ($45–$89 per user per month). — [ToolJunction roundup 2026](https://www.tooljunction.io/blog/top-10-ai-accounts-payable-automation-2026); [Rework 2026](https://resources.rework.com/tools/ai-agents/best-ai-agents-for-accounts-payable-2026) (secondary roundups)
- **Tipalti:** AI Assistant/Reporting Agent, Tax Form Scan Agent, Purchase Request Agent, and a Bill Approvers Agent that predicts the right approver. — [Concourse](https://www.concourse.ai/insights/tipalti-alternatives); [ChatFin](https://chatfin.ai/guide/best-10-ai-agents-for-accounts-payable/) (secondary)
- **Stampli, "Billy":** described as a copilot in which the user directs the AI. Stampli claims Billy does "89% of the work" (vendor claim). — [SpotSaaS 2026](https://www.spotsaas.com/blog/ai-accounts-payable-software) (secondary)
- **AvidXchange:** AI Approval Agent and AI PO Matching Agent. The Approval Agent scores the likelihood of approval, and a human makes the final decision. — [Rework 2026](https://resources.rework.com/tools/ai-agents/best-ai-agents-for-accounts-payable-2026) (secondary)
- **Coupa:** not covered by my searches. See Gaps.

### Inferences
- The industry is converging on "the agent prepares, the human releases." Ceiling's three-way outcome (auto-approve, human, block) is a more granular version of that, with the threshold made explicit and deterministic. Ceiling's differentiator is that the **decision layer is outside the LLM and vendor-neutral**. It is not a feature inside one AP suite.
- The vendors market "fraud checks" by their agents, but nothing public says these checks are deterministic or auditable separately from the model. Ceiling's append-only log plus separate watcher answers the "who watches the agent?" question that these vendors do not address publicly.
- The incumbents run cloud SaaS models. Ceiling's local open-weight model is a data-residency and privacy angle (invoice and bank data never leave the premises).

### Gaps
- Coupa (Navi agents) and Bill.com's own primary announcements were not retrieved. The BILL, Tipalti, Stampli and AvidXchange details come from 2026 third-party roundups, not vendor newsrooms.
- I found no independent evaluation of how autonomously any of these agents runs in practice.

---

## Q3. Agent guardrail / AI security products: what they filter vs. what they enforce

### Takeaway
The established guardrail products (Lakera Guard, NeMo Guardrails, Guardrails AI, Azure Prompt Shields, Prisma AIRS) mainly **inspect text going into and out of the model**: prompt injection, jailbreaks, PII, toxicity. A newer 2025–2026 wave of "MCP gateways / agent firewalls" intercepts **tool calls** with allow / deny / require-approval rules. These are generic (file paths, domains, SQL, rate limits). None of them carries finance semantics such as payee novelty, bank detail changes or rail irreversibility. Ceiling is a **domain-specific tool-call gateway for money movement**.

### Cited Findings
**Text-level guardrails**
- **Lakera Guard:** a managed API for prompt injection and jailbreak detection that screens inputs and outputs in one call. Lakera reports a 95.22% score (2 May 2025) on its own PINT benchmark, which is vendor-built and therefore a vendor-run result. — [Beri.net comparison 2026](https://www.beri.net/article/nemo-guardrails-vs-guardrails-ai-vs-lakera-runtime-prompt-injection-2026); [Galileo](https://galileo.ai/blog/best-ai-guardrails-platforms)
- **NVIDIA NeMo Guardrails:** an open-source framework with input, output, dialog and **action** rails. It is described as "a framework that runs detectors you still pick, host and tune" rather than a detector. — [Beri.net](https://www.beri.net/article/nemo-guardrails-vs-guardrails-ai-vs-lakera-runtime-prompt-injection-2026)
- **Guardrails AI:** a Python validator library with an optional cloud control plane, which gets prompt injection detection through Hub validators. — [Beri.net](https://www.beri.net/article/nemo-guardrails-vs-guardrails-ai-vs-lakera-runtime-prompt-injection-2026); [Lyzr comparison](https://www.lyzr.ai/blog/ai-guardrail-platforms-comparison/)
- **Microsoft Prompt Shields** (Azure AI Content Safety): returns attack analysis on user prompts and documents (indirect injection). Microsoft documents region, language, input-length and rate constraints, and possible false positives and negatives. — [Lyzr](https://www.lyzr.ai/blog/ai-guardrail-platforms-comparison/); [Galileo](https://galileo.ai/blog/best-ai-guardrails-platforms)
- Common enterprise pattern: layer a specialist injection screen with NeMo for business logic. — [Galileo](https://galileo.ai/blog/best-ai-guardrails-platforms)

**Tool-call gateways / "agent firewalls" (2025–2026)**
- Microsoft's Agent Governance Toolkit "MCP Security Gateway 1.0" spec intercepts every tool call and response, applying allow/deny/sensitive-tool lists, approval workflows, per-agent rate limits and an audit trail. — [Microsoft spec](https://microsoft.github.io/agent-governance-toolkit/specs/MCP-SECURITY-GATEWAY-1.0/)
- AWS AgentCore Policy evaluates Cedar rules on each tool call and reportedly went GA on 3 Mar 2026. The same single comparison page lists Entra MCP Firewall and Google semantic governance policies as previews. — [QueryNow comparison](https://www.querynow.com/ai-agents/mcp/mcp-gateways-and-registries) (one secondary source, so verify)
- Tigera Lynx applies a default-deny Cedar policy per request. Caveat: a local MCP server launched as a subprocess bypasses the gateway. — [Tigera](https://www.tigera.io/learn/guides/ai-agent-security/mcp-security/)
- "AI agent control plane 2026" framing: MCP firewalls intercept every tool call and apply allow / deny / require-approval / require-justification rules. — [Preloop](https://preloop.ai/resources/ai-agent-control-plane-2026)
- Open-source examples converging on the same pattern: mcp-gate (allow / deny / require_approval / redact, with a tamper-evident audit log), agent-firewall (allow / ask / block plus an audit log), cMCP (a Cedar policy inside a hardware TEE so the governed agent cannot reach the policy engine), and AgentGate (deny-by-default plus an LLM risk classifier). — [mcp-gate](https://github.com/rsh1k/mcp-gate); [agent-firewall](https://github.com/beernathan87/agent-firewall); [cMCP](https://github.com/agentrust-io/cmcp); [AgentGate](https://github.com/gunjitdhakar15/AgentGate)
- **Invariant Labs (Snyk):** its "Guardrails" product is a security layer for agents, now folded into Snyk's AI Trust Platform. — [Snyk news](https://snyk.io/news/snyk-acquires-invariant-labs-to-accelerate-agentic-ai-security-innovation); [SiliconANGLE](https://siliconangle.com/2025/06/24/snyk-acquires-invariant-labs-expand-ai-agent-security-capabilities/)

### Inferences
- The allow / ask / block pattern is becoming standard for agent tool calls. Ceiling's auto / human / block outcomes match it, which **validates the design**. Judges may still ask "why not just use an MCP gateway?" The answer: generic gateways match on tool names, paths and domains. They have no notion of payment Sensitivity, Reach or Irreversibility, and no supplier-verification context.
- The cMCP idea (the policy engine is unreachable by the agent) is the same principle as Ceiling's "deterministic **external** gateway". Cite it as convergent thinking.
- Text filters such as Lakera and Prompt Shields catch injection attempts probabilistically. Ceiling's claim is stronger: even if the injection succeeds and the model proposes a bad payment, the deterministic gateway still stops it. This is defence in depth, and a text filter could still sit in front.

### Gaps
- I did not retrieve primary docs for Palo Alto Prisma AIRS's runtime agent features.
- Launch dates for most commercial MCP gateways are from one secondary page. I could not confirm whether the Entra and Google entries are GA.
- I found no commercial product that applies **financial-semantic** risk scoring at the tool-call layer. This is an absence in my searches, not proof that none exists.

---

## Q4. Vendor-verification / payment-fraud players

### Takeaway
Payee-verification vendors (Trustpair, Eftsure) and Nacha's account-validation rules attack the same threat Ceiling cares about: business email compromise (BEC) and changed bank details. They do it for human-run AP. They are natural **data inputs** to Ceiling's "Sensitivity/Reach" score, not competitors to the agent gateway.

### Cited Findings
- FBI IC3 2025: BEC losses were about **$3.05B** (second only to investment fraud at $8.65B), from nearly 25,000 complaints. These figures are relayed by vendors, so check the IC3 report directly. — [Eftsure Payment Fraud Index](https://www.eftsure.com/statistics/payment-fraud-index/); [Trustpair 2026 report PR](https://trustpair.com/blog/press-release-2026-fraud-report-is-out/)
- Trustpair 2026 survey: BEC affects 62% of organisations, only 32% validate vendor bank details continuously or in real time, and 13% have no validation at all (vendor survey). — [Trustpair](https://trustpair.com/blog/press-release-2026-fraud-report-is-out/)
- **Trustpair** checks that a supplier bank account belongs to the right company at onboarding, on every change and before each payment. Its claim to have blocked 100% of fraud attempts is unverified vendor marketing. — [Trustpair payment security](https://trustpair.com/platform/payment-security/)
- **Eftsure** verifies vendor data at the point of payment, independent of email or ERP entries. It claims to protect more than $270B in payments a year (vendor claim). — [Eftsure](https://www.eftsure.com/blog/products/top-6-bank-account-verification-software-in-2025/)
- **Nacha:** the WEB debit rule requires account validation on first use of an account number and after any change, using prenotes, micro-deposits or instant validation. Fraud-monitoring rule Phase 1 took effect 20 Mar 2026 (ODFIs and large originators) and Phase 2 on 22 Jun 2026 (other non-consumer originators). Monitoring must be reviewed at least annually. — [Nacha fraud monitoring Phase 1](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-1); [Phase 2](https://www.nacha.org/rules/risk-management-topics-fraud-monitoring-phase-2); [Nacha Account Validation Resource Center](https://www.nacha.org/resources/account-validation-resource-center); [Mastercard explainer](https://www.mastercard.com/global/en/news-and-trends/Insights/2025/How-the-nacha-web-debit-rule-affects-your-organization.html)

### Inferences
- The Nacha 2026 fraud-monitoring rules mean that business originators must now run **documented fraud monitoring** on outgoing ACH. Ceiling's append-only log and per-payment risk decision could be framed as evidence for that requirement. This is an inference, not legal advice.
- A "bank details changed in the last N days" signal should raise Sensitivity in Ceiling's score. Trustpair and Eftsure sell this signal. In the demo, You.com search can stand in as a lightweight supplier check (see Q7).
- An AI agent that reads emails and invoices is itself **more** exposed to BEC-style injection, for example a "please update our bank details" email. This is the strongest narrative link between payment fraud and agent safety.

### Gaps
- Early Warning (Verify / account owner authentication) and Bottomline (Paymode-X vendor verification, Confirmation of Payee) did not come up in my searches. I have no sourced detail on them.

---

## Q5. Market size (analyst estimates, flagged)

### Takeaway
Every category is fast-growing from a single-digit-billion base, but the published estimates vary by a factor of about 2 because publishers define the markets differently. Quote ranges and name the publisher.

### Cited Findings
**AP automation (estimates)**
- Research and Markets: $6.57B (2026) to $14.38B (2030), 21.6% CAGR. — [Research and Markets](https://www.researchandmarkets.com/reports/5939448/accounts-payable-automation-market-report)
- IndustryARC: $6.9B (2024) to $17.4B (2031). — [IndustryARC](https://www.industryarc.com/Research/Accounts-Payable-Automation-Market-800981)
- Custom Market Insights: $5.7B (2025), 14% CAGR to 2034. — [CMI](https://www.custommarketinsights.com/report/accounts-payable-automation-market/)
- Future Market Insights: $3.8B (2026) to $10.0B (2036). — [FMI](https://www.futuremarketinsights.com/reports/accounts-payable-automation-market)
- In short, 2025/26 estimates range from about $3.8B to $6.9B.

**Agentic AI in financial services (estimates)**
- Mordor Intelligence: $5.51B (2025), $7.78B (2026), $43.52B (2031), 41.1% CAGR. — [Mordor](https://mordorintelligence.com/industry-reports/agentic-artificial-intelligence-in-financial-services-market)
- Market Glass: $5.3B (2025) to $49.0B (2032), 37.4% CAGR. — [MarketResearch.com](https://www.marketresearch.com/Market-Glass-Inc-v1039/Agentic-AI-Financial-Services-44877136/)
- Infosys: $2.1B (2024) to $81B (2034). — [Infosys](https://www.infosys.com/iki/perspectives/agentic-ai-financial-services.html)
- Narrower "AI agents in FS" definition, Fortune Business Insights: $1.75B (2025) to $5.71B (2034). — [Fortune BI](https://www.fortunebusinessinsights.com/ai-agents-in-financial-services-market-113534)

**AI in cybersecurity (estimates)**
- Grand View Research: $31.5B (2025). — [Grand View](https://www.grandviewresearch.com/industry-analysis/artificial-intelligence-cybersecurity-market-report)
- Emergen Research: $26.84B (2025). — [Emergen](https://www.emergenresearch.com/industry-report/artificial-intelligence-in-cybersecurity-market)
- Fortune Business Insights: $213.17B by 2034. Precedence Research: $167.77B by 2035. — [Fortune BI](https://www.fortunebusinessinsights.com/artificial-intelligence-in-cybersecurity-market-113125); [Precedence](https://www.precedenceresearch.com/artificial-intelligence-in-cybersecurity-market)
- (Note: "AI in cybersecurity" means AI used for security. It is not the same as security for AI or agents, which is the narrower and more relevant category.)

**Gartner context**
- Gartner (25 Jun 2025): over 40% of agentic AI projects will be cancelled by end-2027 due to cost, unclear value or **inadequate risk controls**. Only about 130 of the thousands of "agentic" vendors are real ("agent washing"). By 2028, 15% of day-to-day work decisions will be made autonomously. — [Gartner press release](https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027)

### Inferences
- Pitch framing: "Gartner says inadequate risk controls are one of the three reasons that 40%+ of agentic projects will be cancelled. Ceiling is the risk control for the highest-stakes agent action, which is moving money."
- For a bottom-up angle: $3B+ in reported US BEC losses in 2025 (FBI IC3) is a more concrete and credible number than any TAM estimate.

### Gaps
- MarketsandMarkets' AI-in-financial-services-agents figures and a Gartner "AI TRiSM" or "guardian agents" market sizing were not retrieved.
- No credible standalone market size for "security for AI agents" was found. Funding totals (Q6) are a better proxy.

---

## Q6. Funding and M&A in AI-agent security (2025–2026)

### Takeaway
2025 brought a consolidation wave, with large security vendors buying AI-security startups. 2026 brought a crowded field of venture rounds aimed at "agent runtime security." Investor interest is clearly high, but almost all of it is horizontal (any agent). Little of it is aimed at financial actions specifically.

### Cited Findings
**M&A (2025)**
- **Palo Alto Networks to acquire Protect AI** to extend Prisma AIRS, expected to close by Q1 of Palo Alto's FY2026. Forrester puts the price at about **$650M** (not official). — [Yahoo Finance/Reuters](https://finance.yahoo.com/news/palo-alto-networks-buy-protect-121905792.html); [Forrester](https://www.forrester.com/blogs/securing-ais-ma-feeding-frenzy-is-on)
- **Check Point to acquire Lakera**, which will become the foundation of Check Point's Global Center of Excellence for AI Security. The price was undisclosed, reportedly about **$300M**. — [SecurityWeek](https://www.securityweek.com/check-point-to-acquire-ai-security-firm-lakera/); [CyberScoop](https://cyberscoop.com/check-point-lakera-acquistion-ai-security/)
- **Snyk acquired Invariant Labs** (Zurich) on 24 Jun 2025, price undisclosed. Its agent guardrails were folded into Snyk's AI Trust Platform. — [Snyk](https://snyk.io/news/snyk-acquires-invariant-labs-to-accelerate-agentic-ai-security-innovation); [Tech.eu](https://tech.eu/2025/06/24/snyk-acquires-ai-security-pioneer-invariant-labs-for-a-new-era-in-ai-safeguards/)
- Forrester describes a "feeding frenzy" of AI-security M&A. — [Forrester](https://www.forrester.com/blogs/securing-ais-ma-feeding-frenzy-is-on)

**Venture rounds (2026; verify each against the original announcement)**
- Reco raised **$55M** (Sep 2026). TechCrunch described AI agent security startups as "crowding the market." — [TechCrunch, 29 Sep 2026](https://techcrunch.com/2026/09/29/reco-raises-55m-as-ai-agent-security-startups-crowd-the-market/)
- Geordie AI (London) raised a **$30M** Series A led by Balderton, reportedly about $180M post-money. — [Fortune, 28 May 2026](https://fortune.com/2026/05/28/geordie-security-governance-ai-agents/)
- Mint Security raised **$35M** in a Series A led by Accel and came out of stealth on 1 Dec 2026. — [Unite.AI](https://www.unite.ai/mint-security-announces-35m-in-funding-and-series-a-for-ai-agent-security/)
- Aggregator-reported, lower confidence: HiddenLayer $100M Series B (Sep 2026), Zenity $125M Series C (Aug 2026), Alice $140M (Aug 2026), Island $400M at $6.4B. — [CybersecurityCrunch](https://cybersecuritycrunch.com/answers/largest-ai-model-agent-security-rounds-2026); [ValueAdd VC](https://valueaddvc.com/pulse/value-add-pulse-ai-security-funding-pace-2026)
- One aggregator claims about $3.6B across 10 "agent runtime security" startups (unverified). — [New Claw Times](https://newclawtimes.com/articles/agent-runtime-security-capsule-7m-seed-funding-category-2026/)

### Inferences
- The buyers (Palo Alto, Check Point, Snyk) acquired **prompt- and model-layer** defences. The 2026 rounds target agent identity, access and governance. A vertical "financial action firewall" is still unclaimed in what I found.

### Gaps
- Exact announcement dates for the Protect AI and Lakera deals were not in my results. My recollection is April 2025 and September 2025 respectively, but this is unverified here.
- The HiddenLayer, Zenity, Alice and Island figures come from aggregators and were not checked against primary releases.

---

## Q7. Sponsor context (Coder, You.com; others briefly)

### Takeaway
Coder already sells "default-deny egress plus audit logs for AI agents in workspaces." That fits naturally as the sandbox that hosts Ceiling's agent, so the agent can **only** reach the gateway. You.com's search APIs can supply a live supplier-verification signal for the Sensitivity score.

### Cited Findings
- **Coder:** third-party AI agents run as processes inside a Coder workspace and inherit its network, resource and filesystem limits. — [Coder: Third-party AI agents](https://coder.com/explore/how-coder-works/ai-agents)
- **Coder Agent Firewall** (Premium): default-deny network policy for agents per workspace. It can block domains and HTTP verbs, and blocked requests are logged and streamed to the control plane as audit logs. — [Coder Agent Firewall docs](https://coder.com/docs/ai-coder/agent-firewall); [Coder blog](https://coder.com/blog/inside-the-stack-secure-and-scale-ai-coding-agents-with-coder)
- Coder warns that Kubernetes may accept a NetworkPolicy without enforcing it, so enforcement must be tested. — [Coder network isolation docs](https://coder.com/docs/ai-coder/agents/platform-controls/agent-isolation)
- Coder announced a collaboration with SpaceXAI on agentic coding in regulated enterprises (3 Sep 2026). — [GlobeNewswire via Manila Times](https://www.manilatimes.net/2026/09/03/tmt-newswire/globenewswire/coder-and-spacexai-collaborate-to-bring-agentic-coding-inside-the-worlds-most-regulated-enterprises/2417354)
- **You.com:** the LLM web-search API launched in Nov 2023. The Web Search & News API was listed in AWS Marketplace's "AI Agents and Tools" category in Jul 2025. An MCP server for Web Search and an "Advanced Agent API" for research workflows were added in Oct 2025, and the Deep Search API entered early access in Nov 2025. You.com claims 93% on SimpleQA (vendor claim). — [TechCrunch, 14 Nov 2023](https://techcrunch.com/2023/11/14/you-com-launches-new-apis-to-connect-llms-to-the-web); [You.com Oct 2025 roundup](https://you.com/resources/october-2025-api-roundup); [You.com Nov 2025 roundup](https://you.com/resources/november-2025-api-roundup); [AWS Marketplace post](https://you.com/resources/web-search-news-api-available-on-aws-marketplace)

### Inferences
- Demo architecture story: the agent runs in a Coder workspace whose Agent Firewall allows egress **only** to the Ceiling gateway. The model physically cannot call a bank API directly, and Coder's own audit log becomes a second, independent record next to Ceiling's append-only log.
- You.com can feed the "Reach / Sensitivity" score: is the supplier real, does its domain match its bank-detail change, are there news reports of fraud. Present this as a lightweight proxy for what Trustpair or Eftsure do with bank data.
- MongoDB Atlas (append-only log store, supplier master data) and Cognee (supplier memory and history for the watcher) fit naturally, but I did not research them for this note.

### Gaps
- Archil and Oasis sponsor offerings were not researched.
- I did not verify Coder Agent Firewall's GA date or which licence tiers include it, beyond "Premium."

---

## Positioning summary (synthesis of the above)

| Layer | Players | What they control | What they miss that Ceiling covers |
|---|---|---|---|
| Payment rails | Visa IC/TAP, Mastercard Agent Pay, AP2, ACP/SPT, PayPal toolkit, x402 | Credential scope: per-agent token, max amount, expiry, merchant, signed mandate | Context of the payment (new payee, changed bank details, irreversible rail). Consumer-checkout focus, not B2B AP |
| AP suites with agents | Ramp, BILL, Tipalti, Stampli, AvidXchange (Coupa not researched) | Agent codes, matches and recommends; humans release via workflow rules | Independent, deterministic, model-external decision layer; vendor-neutral; local model |
| Text guardrails | Lakera (Check Point), NeMo, Guardrails AI, Prompt Shields, Prisma AIRS (Protect AI) | Probabilistic screening of prompts and outputs | No enforcement on the action itself; no financial semantics |
| Tool-call gateways | MS MCP Security Gateway spec, AWS AgentCore Policy, Tigera Lynx, OSS mcp-gate/cMCP | Allow / deny / approve by tool name, args, domain | No payment risk model (Sensitivity x Reach x Irreversibility), no supplier verification |
| Payee verification | Trustpair, Eftsure, Nacha validation | Bank account ownership checks | Not agent-aware; a signal Ceiling consumes |

Sources for each row are in the sections above.
