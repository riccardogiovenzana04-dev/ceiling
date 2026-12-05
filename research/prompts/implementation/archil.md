You are an implementation-design agent on a 3-person hackathon team. The demo is in ~2 hours. Your job is to work out the ACTUAL implementation for one part, concretely enough that a teammate (or a coding agent) can build it right away. Do not worry about business, market or pitch — only how to build it.

Read these files first (repo root is your working directory):
- README.md — the existing "Ceiling" concept: AI agent only proposes; a plain-code gateway scores each action (Agent Exposure Limit = Sensitivity × Reach × Irreversibility, 1-3 each; 1-4 auto + log, 6-9 human approval, 12-27 blocked); uneditable log in MongoDB Atlas; Gemini watcher; kill switch; local Gemma via Ollama. .env.example lists GEMINI_API_KEY, MONGODB_URI, YOU_API_KEY, OLLAMA_MODEL=gemma3:4b.
- research/README.md — the chosen direction (section 2 "insurers watching their MGAs" and section 3 "How this maps onto Ceiling").
- research/sponsors/mongodb.md and research/sponsors/archil.md — sponsor platform notes (drafts; verify anything you rely on against official docs).

THE PRODUCT WE ARE BUILDING (decided): Continuous oversight of the premium money an insurer (fronting/program carrier) delegates to an MGA. The MGA collects premiums into a premium trust account. The insurer needs to know, continuously instead of at the annual audit: is every premium collected being remitted on time, is the trust balance ever below what is owed, is the MGA taking more than its earned commission, are payments going to the right payee. An AI agent works through the MGA's files (premium bordereaux, trust-account bank statements, remittance advices), proposes actions (remittance instructions, chase notices, escalations, freezes), and a deterministic gateway approves, escalates to a human, or blocks. Every event goes to a tamper-evident log. A separate watcher model flags suspicious patterns. Demo attacks: a diverted premium, a fake "insurer changed bank details" request, a small skim from trust each month.

We MUST use MongoDB Atlas and Archil meaningfully (not token usage). Stack bias: Python (FastAPI or plain scripts) unless you find a strong reason otherwise; a simple web UI. Everything must be buildable by 3 people in ~90 minutes, demo-able locally.

Rules:
- Verify sponsor APIs against official docs via web search before you write code that uses them (package names, method names, auth). Mark anything unverified as "(unverified)".
- Give real, copy-pasteable code where it matters (schemas, key functions, commands). Keep code minimal.
- Be decisive: one recommended approach, not a menu. Put rejected options in one short list at the end.
- Include a "cut list": what to fake or skip if time runs short.
- Keep under ~300 lines. Write markdown to the OUTPUT path below. Do not modify any other file.

YOUR PART:
ARCHIL IMPLEMENTATION. First verify from archil.com docs exactly what Archil offers today (filesystem disks, SDKs — is there a Python SDK or only TypeScript?, CLI mount on macOS, S3 API, serverless exec, sandboxes, checkpoints/branches, read-only mount tokens) and the free/hackathon tier. Then design its role here. Candidate design to evaluate (adopt, improve or replace): an Archil disk is the shared 'evidence drop' between MGA and insurer: the MGA writes monthly premium bordereaux CSVs, trust bank statements and remittance advices; the insurer's oversight agent gets a READ-ONLY mount/token and works over the files with grep/Python in isolated serverless exec; month-end checkpoints freeze the evidence the auditor will see; each file's hash is recorded in the MongoDB audit log so tampering with the files is detectable; branches let the agent run 'what-if' reconciliations without touching the original. Give exact setup steps and code (Python if supported, otherwise a small TS/Node sidecar or CLI calls from Python), the folder layout on the disk, and a fallback if Archil setup fails during the demo. OUTPUT: research/implementation/archil.md
