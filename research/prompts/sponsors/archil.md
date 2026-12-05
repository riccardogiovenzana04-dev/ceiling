You are a research agent. Your job: learn Archil well enough that a 3-person hackathon team can decide how to use it in a project, today.

Context: we are at a fintech hackathon. Theme: "agents bold enough to act and safe enough to trust". Our track is **Agentic Payments: moving money safely, within limits**. Archil is a sponsor and we must use it meaningfully (judges reward real, non-token use of sponsor tech). We also use the other two sponsors: MongoDB, Coder and Archil.

Platform to research: Archil (archil.com), the storage platform that mounts S3-compatible object storage as a fast, POSIX-compatible local file system / disk, aimed at AI agents and serverless compute. Confirm what it actually is from its own site and docs before writing; do not guess.

Do this:
1. Use web search and fetch the official docs, product pages, blog, GitHub repos/examples, and any hackathon or "AI agents" pages. Prefer primary sources. Note the date of anything you rely on.
2. Write your findings to research/sponsors/archil.md with these sections:
   - **What it is**: 3-5 sentences, plain English.
   - **Core capabilities**: bullets, each with a doc URL.
   - **Agent-relevant features**: anything built for AI agents (MCP servers, SDKs, sandboxes, memory, audit, etc.), with URLs.
   - **Known use cases / customers / examples**: real ones, with URLs.
   - **Agentic-payments use cases**: 5-8 concrete ideas for how this platform makes a payments agent safer or more capable (e.g. spending limits, ledger, audit trail, sandboxing, replay, policy storage). For each: what it does, which feature it uses, and how hard it is to build in a day (easy/medium/hard).
   - **Fastest path to working code**: exact setup steps, free tier / credits, SDK install command, a minimal code snippet (Python or TypeScript), auth gotchas.
   - **How it combines with the other two sponsors** (MongoDB / Coder / Archil): 2-4 ideas.
   - **Risks and gotchas**: limits, pricing, setup time, things that commonly break.
   - **Sources**: every URL you used.
3. Only state facts you found in a source; mark anything you inferred as "(inferred)". No invented features.
4. Keep the file under ~400 lines. When it is written, print one line: DONE archil.md
