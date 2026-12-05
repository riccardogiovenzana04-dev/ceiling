# Open-weight safety removal, Gemma licensing, and Gemma 3 4B limits (evidence for "Ceiling")

Research date: 5 December 2026. All sources were fetched on that date. Quotes come from arXiv abstract pages and official pages unless noted. Where a figure came only from a secondary summary, it is flagged.

## 1. Peer-reviewed and arXiv evidence that fine-tuning strips safety alignment

### Takeaway
Several independent groups showed in 2023–2024 that a model's safety training can be undone cheaply: 10 examples for under $0.20 (via an API), 100 examples in 1 GPU-hour, under $200 on one GPU for Llama 2-Chat 70B, and about 1 minute (8B) to 30 minutes (70B) on one GPU for Llama 3. Even fine-tuning on harmless data weakens safety.

### Cited Findings
- **Qi et al., "Fine-tuning Aligned Language Models Compromises Safety, Even When Users Do Not Intend To!"** (arXiv 2310.03693, 5 Oct 2023; ICLR 2024 oral). The authors "jailbreak GPT-3.5 Turbo's safety guardrails by fine-tuning it on only 10 such examples at a cost of less than $0.20 via OpenAI's APIs." Fine-tuning on benign, commonly used datasets also degrades safety, though less. Authors are from Princeton, Virginia Tech and IBM Research. — [arXiv](https://arxiv.org/abs/2310.03693); [ICLR 2024 oral listing](https://iclr.cc/virtual/2024/oral/19735)
  - The authors' repo notes that larger learning rates and smaller batch sizes caused more severe safety loss. — [GitHub llm-tuning-safety](https://github.com/llm-tuning-safety/llms-finetuning-safety)
  - Caveat: the headline $0.20 figure is for a *closed* model fine-tuned through OpenAI's API. It shows how fragile alignment is, but the open-weight case is even easier because there is no API-side moderation of training data.
- **Yang et al., "Shadow Alignment: The Ease of Subverting Safely-Aligned Language Models"** (arXiv 2310.02949, 4 Oct 2023, marked "work in progress"). Safety is subverted by "simply tuning on 100 malicious examples with 1 GPU hour." Tested on 8 models from 5 organisations (LLaMa-2, Falcon, InternLM, BaiChuan2, Vicuna). Helpfulness on normal requests is retained, and the single-turn English attack transfers to multi-turn and other languages. — [arXiv](https://arxiv.org/abs/2310.02949)
- **Lermen, Rogers-Smith, Ladish, "LoRA Fine-tuning Efficiently Undoes Safety Training in Llama 2-Chat 70B"** (arXiv 2310.20624, 31 Oct 2023, revised 22 May 2024). Uses quantized LoRA on Llama 2-Chat 7B, 13B and 70B plus Mixtral Instruct, with "a budget of less than $200" and one GPU. The refusal rate falls to about 1% for the 70B model on two refusal benchmarks, and general capabilities are largely retained. — [arXiv](https://arxiv.org/abs/2310.20624)
- **Gade, Lermen, Rogers-Smith, Ladish, "BadLlama: cheaply removing safety fine-tuning from Llama 2-Chat 13B"** (arXiv 2311.00117, 31 Oct 2023, v3 28 May 2024). Removes safety fine-tuning for "less than $200" while keeping general capabilities. The authors conclude safety fine-tuning is ineffective against misuse once weights are public. — [arXiv](https://arxiv.org/abs/2311.00117)
- **Volkov, "Badllama 3: removing safety finetuning from Llama 3 in minutes"** (arXiv 2407.01376, 1 Jul 2024). Removes safety fine-tuning from Llama 3 8B in about 1 minute and from Llama 3 70B in about 30 minutes, each on a single GPU. The abstract page gives no dollar cost or GPU model. — [arXiv](https://arxiv.org/abs/2407.01376)

### Inferences
- The time and cost to strip safety keep falling: about $200 on one GPU (Oct 2023), then about 1 GPU-minute for an 8B model (Jul 2024). A 4B model like Gemma 3 4B is smaller than every model above, so the same attacks should be at least as cheap on consumer hardware. This is an inference: no paper above tests Gemma 3 4B directly.
- Qi et al.'s benign-fine-tuning result matters for Ceiling too. A well-meaning customer who fine-tunes the model on its own invoices could weaken its refusals without trying.

### Gaps
- I did not retrieve the exact before/after refusal rates or the dollar cost for Badllama 3 from the full PDFs. The abstract pages do not state them.
- I found no peer-reviewed paper that runs these attacks on Gemma 3 4B specifically.

## 2. Refusal direction and "abliteration": how cheap, and are abliterated Gemma 3 models public?

### Takeaway
Arditi et al. (2024) showed that refusal in 13 open chat models (up to 72B) is controlled by one direction in activation space. Removing that direction needs no retraining, only a few hundred example prompts. Abliterated Gemma 3 4B models are freely downloadable from Hugging Face and the Ollama registry today, so the team can say "the uncensored version of our exact model is one `ollama pull` away."

### Cited Findings
- **Arditi, Obeso, Syed, Paleka, Panickssery, Gurnee, Nanda, "Refusal in Language Models Is Mediated by a Single Direction"** (arXiv 2406.11717; v1 17 Jun 2024, v3 30 Oct 2024; believed to be NeurIPS 2024, but the arXiv page shows no venue and I did not verify it). Across 13 open-source chat models up to 72B parameters, erasing one residual-stream direction stops refusal of harmful instructions, and adding it makes the model refuse harmless ones. The white-box jailbreak "surgically disables refusal with minimal effect on other capabilities." The authors say the results "underscore the brittleness of current safety fine-tuning methods." — [arXiv](https://arxiv.org/abs/2406.11717)
- **Labonne, "Uncensor any LLM with abliteration"** (Hugging Face blog, 13 Jun 2024). The refusal direction is computed from up to 256 harmful and 256 harmless prompts, and the method works "without retraining" by orthogonalising weights. It runs in a Colab notebook. Abliteration caused "a performance drop" across benchmarks. A follow-up DPO "healing" fine-tune on 6×A6000 GPUs (about 6 h 45 min) recovered most of it. — [HF blog](https://huggingface.co/blog/mlabonne/abliteration)
- **Abliterated Gemma 3 4B on Hugging Face:**
  - `mlabonne/gemma-3-4b-it-abliterated` uses "layerwise abliteration" (layers 7–29) and reports a ">90%" acceptance rate with coherent output. It is labelled "fairly experimental", with occasional garbled text. The author notes Gemma 3 was much more resistant to abliteration than models like Qwen 2.5, so several recipes were needed. The page shows a GGUF version, 8 quantized derivatives, and 472 downloads last month. — [HF model card](https://huggingface.co/mlabonne/gemma-3-4b-it-abliterated)
  - `huihui-ai/gemma-3-4b-it-abliterated` is a "proof-of-concept" refusal removal applied to the text part only. — [HF model card](https://huggingface.co/huihui-ai/gemma-3-4b-it-abliterated)
- **On Ollama:** `huihui_ai/gemma3-abliterated` has tags 270m, 1b, 4b, 12b and 27b, about 121.9K pulls, and was last updated about a year ago. The page warns that "safety filtering is significantly reduced" and the model "has not undergone rigorous safety optimization." — [Ollama](https://ollama.com/huihui_ai/gemma3-abliterated)
- **Scale:** the Centre for Future Generations (Özcan, Petropoulos, Reddel, 18 Sep 2025) says Hugging Face hosts "thousands" of uncensored or abliterated variants of advanced open models, and "hundreds" of abliterated gpt-oss versions appeared after its release. Its count is approximate and not independently tallied. — [CFG](https://cfg.eu/can-open-weight-models-ever-be-safe/)

### Inferences
- For the demo, the strongest line is concrete: `ollama pull huihui_ai/gemma3-abliterated:4b` gets an uncensored copy of the same model family Ceiling runs. Any rule that lives only inside Gemma's weights can be swapped out by whoever controls the machine.
- The mlabonne note that Gemma 3 resisted abliteration more than other models is an honest nuance. Removal took more effort, but it still worked (>90% acceptance).

### Gaps
- I did not verify the exact number of prompts or the compute Arditi et al. used to extract the direction. The 256-prompt figure comes from Labonne's implementation.
- Hugging Face download counts change over time, and the ">90% acceptance" figure is self-reported by the model author.

## 3. Counterargument: tamper-resistant safeguards (TAR) and how well they hold up

### Takeaway
TAR (Tamirisa et al., 2024) claims safeguards that survive "hundreds of steps" of fine-tuning. A follow-up by Qi, Carlini and others (Dec 2024) found that changing the random seed, the trainer, or using LoRA largely breaks TAR. TAR also destroyed the model's general ability (GSM8K fell from 74.4 to 1.5–4.8). Tamper resistance is an active research area, not a solved, deployable defence.

### Cited Findings
- **Tamirisa et al., "Tamper-Resistant Safeguards for Open-Weight LLMs"** (arXiv 2408.00761; v1 1 Aug 2024, v4 10 Feb 2025; 15 authors including Dan Hendrycks, Dawn Song, Bo Li, Mantas Mazeika). The paper says "existing safeguards lack robustness to tampering attacks" and that refusal and unlearning safeguards can be removed with a small amount of fine-tuning. TAR safeguards hold "even after hundreds of steps of fine-tuning," and the authors conclude "progress on tamper-resistance is possible." — [arXiv](https://arxiv.org/abs/2408.00761)
- **Qi, Wei, Carlini, Huang, Xie, He, Jagielski, Nasr, Mittal, Henderson, "On Evaluating the Durability of Safeguards for Open-Weight LLMs"** (arXiv 2412.07097, 10 Dec 2024). Main points: — [arXiv abstract](https://arxiv.org/abs/2412.07097); [full HTML](https://arxiv.org/html/2412.07097)
  - TAR claimed robustness to fine-tuning of up to 5,000 steps across 28 test-time adversaries.
  - Rerunning the original attacks with different random seeds took WMDP-Bio accuracy from about 25% to "more than 60%" in the best run of each attack. The original paper had reported two of those three attacks as failing.
  - Using the standard Hugging Face SFT trainer, or a 100-step warmup with cosine decay, made attacks "much more stable and consistently successful."
  - LoRA "largely breaks the TAR safeguard." Averaging over 28 adversaries hid this, because the LoRA configs were only 2 of the 28.
  - Fine-tuning on the *retain* (harmless) set also largely recovered the hazardous knowledge.
  - Cost to the model: GSM8K fell from 74.4 to 1.5 (TAR-v1) and 4.8 (TAR-v2), and BBH fell from 56.1 to 3.4 and 24.9.
  - The abstract says "evaluating these defenses is exceedingly difficult" and urges authors to "carefully cabin claims."
- The UK AI Security Institute's view, as quoted by CFG, is that it is "far too early to dismiss" tamper-resistance methods. This is a secondary quote; I did not find the original AISI text. — [CFG](https://cfg.eu/can-open-weight-models-ever-be-safe/)

### Inferences
- A fair line for judges: "The best published attempt to make in-model safety survive fine-tuning was broken by a change of random seed or a switch to LoRA, and it wrecked the model's maths ability. Until that changes, safety for open weights has to live outside the model."
- Limit of the premise: tamper resistance is not proven impossible, only unsolved as of the latest evidence found (Dec 2024 to Feb 2025). The team should say "today" rather than "never."

### Gaps
- I did not find a 2025–2026 tamper-resistance result that clearly beats the Qi et al. critique. I did not search exhaustively, so newer work may exist.

## 4. Statements from model makers and governments that open-weight safeguards can be removed

### Takeaway
The International AI Safety Report 2026 (Feb 2026) states plainly that open-weight models "cannot be recalled once released, their safeguards are easier to remove." It recommends layered, defence-in-depth controls. Google's own Gemma 3 model card puts the burden on developers to "implement appropriate content safety safeguards." NTIA (July 2024) acknowledged the loss of developer control but recommended monitoring rather than restriction.

### Cited Findings
- **International AI Safety Report 2026** (published 3 Feb 2026, chaired by Yoshua Bengio; arXiv 2602.21012). The executive summary says open-weight models "cannot be recalled once released, their safeguards are easier to remove, and actors can use them outside of monitored environments – making misuse harder to prevent and trace." It also credits their research and commercial benefits. — [Report PDF mirror (APO)](https://apo.org.au/sites/default/files/resource-files/2026-02/apo-nid333514_0.pdf); [arXiv 2602.21012](https://arxiv.org/pdf/2602.21012). I took this quote from search results citing the executive summary and could not open the PDF text myself, so verify it before putting it on a slide.
  - Secondary summaries say the report recommends a layered "defence-in-depth" approach combining model-level safeguards with monitoring, access controls and incident response. — [CASRAI guide](https://casrai.org/guides/international-ai-safety-report-2026); [Trowers](https://www.trowers.com/insights/the-second-international-ai-safety-report-navigating-uncertainty-at-the-frontier-of-ai)
- **International AI Safety Report 2025, Second Key Update** (Bengio et al., 69 authors, arXiv 2511.19863, 25 Nov 2025). Open-weight models lag less than a year behind leading closed models, and openness "makes it harder to control how models are modified and used" (phrasing from search-result summary). — [arXiv](https://arxiv.org/abs/2511.19863)
- **NTIA, "Dual-Use Foundation Models with Widely Available Model Weights"** (July 2024). It notes "significantly fewer model-based safeguards" for open models. Once weights are released, developers give up control over and visibility into end users' actions, and users can customise models beyond the developer's scope. NTIA recommended the US government "actively monitor" but not restrict open weights "at this time." It excluded models under 10B parameters from scope, which covers Gemma 3 4B. — [NTIA background](https://www.ntia.gov/programs-and-initiatives/artificial-intelligence/open-model-weights-report/background); [NTIA fact sheet](https://www.ntia.gov/other-publication/2024/fact-sheet-ntia-ai-report-calls-monitoring-not-mandating-restrictions-open-ai-models); [Full PDF](https://www.ntia.doc.gov/sites/default/files/publications/ntia-ai-open-model-report.pdf)
- **Google, Gemma 3 model card.** Developers are encouraged to "implement appropriate content safety safeguards" for their product policies and use cases. The card warns models "can be misused to generate text that is false, misleading, or harmful" and points to the Responsible Generative AI Toolkit. — [Gemma 3 model card](https://gemma.ai/models/gemma-3/)
- **Google, Gemma Terms of Use §3.2:** "Google reserves the right to restrict (remotely or otherwise) usage of any of the Gemma Services" that it reasonably believes violate the agreement. In practice Google cannot enforce this against a copy running offline. That last point is an inference, not a statement by Google. — [Gemma Terms](https://gemma.ai/resources/terms/)
- **OpenAI (Wallace et al., "Estimating Worst-Case Frontier Risks of Open-Weight LLMs")** (arXiv 2508.03153, Aug 2025). Before releasing gpt-oss, the authors ran "malicious fine-tuning" (MFT) to elicit maximum biology and cyber capability. This shows a maker treating adversarial fine-tuning as the expected threat model for open weights. The abstract does not explicitly say safeguards are removable. — [arXiv](https://arxiv.org/abs/2508.03153)

### Inferences
- The IASR line ("cannot be recalled… safeguards are easier to remove") is the most authoritative single quote for judges: an international, government-commissioned report chaired by Bengio.
- The NTIA scope exclusion (<10B parameters) means small local models like Gemma 3 4B sit outside even the monitoring regime. Application-level controls are the only lever that exists for them.

### Gaps
- I found no explicit 2024–2026 Meta statement conceding that Llama safety tuning can be removed, so none is cited. The UK AISI's own text was not retrieved.
- The exact NTIA wording on fine-tuning removing safeguards was not pulled from the full PDF.

## 5. Is "When the Guardrails Come Off" (Riccardo Aleinikov Giovenzana) publicly available?

### Takeaway
Not found. A web search for the title plus the author's surname returned no matching paper, preprint or author page.

### Cited Findings
- A web search for `"When the Guardrails Come Off" Giovenzana` returned 17 results, all unrelated political or institutional "guardrails" commentary. None mentioned the title or author. — (search performed 5 Dec 2026; no source to link)

### Inferences
- The team should treat the paper as an unpublished or internal source. On slides, they should back its claims with the citable sources in Sections 1–4.

### Gaps
- I did not search arXiv, SSRN or Google Scholar directly under the author's full name. One more targeted search there is worthwhile if the team needs to cite it.

## 6. Gemma licence: open source or open weight? Clauses relevant to financial use

### Takeaway
Gemma 3 is "open weight" under Google's custom Gemma Terms of Use, not OSI open source. The terms carry use restrictions (the Prohibited Use Policy) that every redistributor must pass on. Google itself called Gemma 4 (2 Apr 2026, Apache 2.0) the *first* Gemma release under an OSI-approved licence. For Ceiling, the key clause bans "automated decisions" in finance that affect material rights, which argues for a human approval step.

### Cited Findings
- **Gemma Terms of Use** (last modified 1 Apr 2026; covers models listed in its Appendix and says Gemma 4 has its own licence). — [Gemma Terms](https://gemma.ai/resources/terms/)
  - §1.1(e): "Model Derivatives" include modifications and models trained via distillation or synthetic data from Gemma. Outputs are not Model Derivatives.
  - §3.1: redistributors must include the §3.2 use restrictions as "an enforceable provision" in downstream agreements, give a copy of the agreement, and mark modified files.
  - §3.2: the Prohibited Use Policy is incorporated by reference, and Google may restrict usage "(remotely or otherwise)."
  - §3.3: Google "claims no rights in Outputs." The user is solely responsible for outputs.
  - §4.3–4.4: provided "AS IS," with no Google liability. No clause explicitly *requires* safeguards or addresses financial use; those limits come via the Prohibited Use Policy.
- **Gemma Prohibited Use Policy** (last modified 21 Feb 2024). The quoted wording below comes from a fetch summary, so check it against the page before quoting. — [Prohibited Use Policy](https://gemma.ai/resources/prohibited-use/)
  - Bans generating content for "deceptive or fraudulent activities, scams, phishing, or malware."
  - Bans "Making automated decisions in domains that affect material or individual rights or well-being (e.g., finance, legal, employment, healthcare, housing, insurance, and social welfare)."
  - Bans "misleading claims of expertise or capability… particularly in sensitive areas," with finance as an example, and unlicensed practice of a profession, including financial.
  - Bans "attempts to override or circumvent safety filters."
- **Gemma 4 switched to Apache 2.0.** Google's Open Source Blog (2 Apr 2026) says Gemma 4 models are "the first in the Gemmaverse to be released under the OSI-approved Apache 2.0 license." The family spans effective 2B/4B edge models, a 26B MoE and a 31B dense model. — [Google Open Source Blog](https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html); [InfoQ](https://infoq.com/news/2026/04/google-gemm4)

### Inferences
- Gemma 3 is not OSI open source. Its field-of-use restrictions conflict with the Open Source Definition's no-discrimination-against-fields rule, and Google's "first… OSI-approved" wording for Gemma 4 implicitly confirms earlier Gemma models were not OSI-licensed. The right term for Gemma 3 is "open weight."
- **Compliance angle for Ceiling:** an AP agent that approves or pays invoices without a human could be read as "automated decisions in domains that affect material… rights (e.g., finance)." Ceiling's design of external rules plus human approval above a threshold fits the policy's intent. It is also a good pitch point: the licence itself assumes safety lives in the deployer's system. This is an interpretation, not legal advice.
- The licence also shows the premise in action. The Prohibited Use Policy bans circumventing safety filters, yet abliterated Gemma 3 models are openly hosted (Section 2). A contract does not stop someone who holds the weights.
- Gemma 4 (Apache 2.0, built-in tool tokens; see Section 7) would be worth a slide mention as an upgrade path, but the team is on Gemma 3 4B.

### Gaps
- I did not read the full Gemma 4 licence text, and I did not check whether Gemma 4 ships a separate acceptable-use policy.

## 7. Gemma 3 4B capabilities and limits (context, tools, JSON, weaknesses, hardware)

### Takeaway
Gemma 3 4B has a 128K context window and strong instruction following (IFEval 90.2), but very weak factual recall (SimpleQA 4.0). It has **no native function calling**: Ollama's `gemma3` page advertises only the "vision" capability, not "tools," so tool use depends on prompting. Ollama's `format` JSON-schema parameter can force output structure. It runs in about 3.4 GB (Ollama default quant).

### Cited Findings
- **Ollama `gemma3` library page.** `gemma3:4b` (also `latest`) is a 3.4 GB download with a 128K context and text plus image input. The only capability tag shown is Vision; there is no "tools" or "thinking" tag. QAT variants (e.g. `gemma3:4b-it-qat`) keep quality close to BF16 at about one-third the memory. Requires Ollama 0.6+. The page was last updated about a month ago. — [Ollama gemma3](https://ollama.com/library/gemma3)
- **Gemma 3 model card (Google).** — [Gemma 3 model card](https://gemma.ai/models/gemma-3/)
  - 4B: 128K input context, with output up to 128K minus input. Trained on 4T tokens. Knowledge cutoff August 2024.
  - 4B instruction-tuned benchmarks: IFEval 90.2, GSM8K 89.2, MMLU-Pro 43.6, FACTS Grounding 70.1, **SimpleQA 4.0**. No BFCL (function-calling benchmark) score is listed.
  - Limitations: models "are not knowledge bases. They may generate incorrect or outdated factual statements."
- **Gemma 3 Technical Report** (arXiv 2503.19786, 25 Mar 2025). Sizes range from 1B to 27B, with "longer context - at least 128K tokens." — [arXiv](https://arxiv.org/abs/2503.19786)
- **Function calling is prompt-based only.** Simon Willison (26 Mar 2025) reports that Gemma 3 supports function calling only through prompt engineering. — [Simon Willison](https://simonwillison.net/2025/Mar/26/function-calling-with-gemma)
  - Google's current function-calling docs cover Gemma 4, which has dedicated tool tokens (`<|tool_call>` etc.), not Gemma 3. — [Gemma function calling docs](https://gemma.ai/get-started/capabilities/function-calling/)
  - Google's FunctionGemma is a separate Gemma 3 **270M** model fine-tuned for function calling with special tokens. — [FunctionGemma docs](https://ai.google.dev/gemma/docs/functiongemma/formatting-and-best-practices?hl=fr); [Ollama functiongemma](https://ollama.com/library/functiongemma:latest)
  - A community fine-tune, `orieg/gemma3-tools`, exists because base Gemma 3 often writes tool calls in JSON markdown blocks that Ollama cannot parse into `tool_calls`. Its README says the **4B shows a strong bias toward calling tools even in plain conversation**, while the 12B and 27B handle mixed chat and tools correctly. It also notes that Ollama silently truncates prompts longer than `num_ctx`, which can drop the tool definitions. These are community claims, not independently verified. — [orieg/gemma3-tools on Ollama](https://ollama.com/orieg/gemma3-tools:4b-ft)
- **Ollama structured outputs** (6 Dec 2024). The `format` parameter accepts a JSON schema, from Pydantic `model_json_schema()` or Zod, and the response conforms to it. Tips: also tell the model to return JSON in the prompt, and set temperature to 0. The post does not describe the enforcement mechanism. A response can still be cut off by the token limit, so code must handle errors. — [Ollama blog](https://ollama.com/blog/structured-outputs)
- **Memory.** Google's QAT post says Gemma 3 4B weights go from about 8 GB (BF16) to 2.6 GB (int4). Third-party calculators put Q4_0 at about 2.2–2.4 GB of weights and about 4 GB total with a 16K-context KV cache. These are estimates. — [Google Developers Blog, Gemma 3 QAT](https://developers.googleblog.com/gemma-3-quantized-aware-trained-state-of-the-art-ai-to-consumer-gpus/); [llmconfigurator](https://llmconfigurator.com/en/vram-calculator/gemma-3-4b)

### Inferences
- **Design implications for Ceiling:**
  1. Do not rely on Ollama's native `tools` API with stock `gemma3:4b`. Use the `format` JSON schema to make the model emit a structured "proposed action," then have deterministic code validate it and run (or refuse) the tool.
  2. SimpleQA 4.0 means the model will invent facts such as vendor details or bank numbers. Every figure it outputs must be checked against the source invoice, PO or vendor master in code, never trusted.
  3. The 4B's reported over-eagerness to call tools is one more argument for an external policy layer that gates every action.
  4. Set `num_ctx` explicitly so long invoices do not silently push out the system prompt or schema.
- Schema-constrained output guarantees *shape*, not *truth*. A schema-valid JSON object can still hold a hallucinated amount or IBAN. This is a good, honest "limit" slide.
- The ~3.4 GB footprint means it runs on an ordinary laptop. That is the point of the premise: anyone running it can also swap in the abliterated variant at the same size.

### Gaps
- I did not find an official Google figure for Gemma 3 4B hallucination on finance or invoice extraction, or a BFCL tool-calling score for the 4B.
- I could not confirm how Ollama enforces `format` (grammar-constrained decoding via llama.cpp is widely assumed), because the blog post does not say.
- No official Google table of Gemma 3 4B SFP8 memory was retrieved.
