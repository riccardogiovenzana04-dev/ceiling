> **AI agent draft (Codex GPT-6-Luna, 2026-12-05).** Not every claim was re-checked. Before you quote a number, look for it in [research/README.md](../README.md), which marks each fact as verified or not.

# Archil research brief

Research checked December 5, 2026. Product details and plan terms can change; pricing and hackathon terms below reflect the official pages available on that date. Product claims are from Archil primary sources unless otherwise marked.

## What it is

Archil provides durable disks that appear to programs as POSIX-compatible filesystems and can also be accessed through SDKs and an S3-compatible API. The disks are backed by Archil-managed storage by default, or can work with a customer-owned S3, GCS, or R2 bucket under plan-dependent terms. Archil also provides short-lived serverless command execution and persistent sandboxes that can use those disks, so an agent can run shell tools against files that survive the execution. It is a storage and compute platform, not a payments processor, ledger, or policy engine. [Product overview](https://archil.com/), [filesystem](https://archil.com/product/filesystem), [sandboxes](https://archil.com/product/sandboxes)

## Core capabilities

- **POSIX filesystem with object-storage backing:** mount on Linux, macOS, containers, or Kubernetes CSI; use normal filesystem tools and APIs. Archil describes support for atomic rename, mmap, fsync, hard links, symlinks, sparse files. [Filesystem product](https://archil.com/product/filesystem), [storage semantics](https://archil.com/article/serverless-bash-execution-on-a-persistent-cloud-filesystem-for-ai-agents)
- **Multiple access paths:** mount with the `archil` client, use TypeScript/Python SDKs, access through S3-compatible API, or run commands against a disk. [Filesystem](https://archil.com/product/filesystem), [agent tool calls](https://archil.com/guides/building-agents/serverless-tool-calls)
- **Shared mounts and write modes:** exclusive, shared with path checkouts, and conditional concurrent writes are documented; conditional writes to the same path are last-write-wins. Up to 5,000 connected clients per disk is stated on the product page. [Filesystem](https://archil.com/product/filesystem), [file-create semantics](https://archil.com/guides/how-file-systems-work/anatomy-of-a-file-create)
- **Durability boundary:** `fsync()` returns after data is replicated across availability zones in Archil's storage layer. A customer-bucket sync may happen later; `sync` is not the same guarantee. [Storage for agents](https://archil.com/guides/storage-for-agents/what-archil-does), [serverless execution article](https://archil.com/article/serverless-bash-execution-on-a-persistent-cloud-filesystem-for-ai-agents)
- **Checkpoints and branches:** point-in-time checkpoints and copy-on-write branches support rollback or parallel attempts. Available on Archil-managed disks; customer-bucket branching has plan restrictions (see risks). [Forking guide](https://archil.com/article/fork-a-large-dataset-copy-on-write-for-parallel-agent-attempts), [limits/benchmark](https://archil.com/guides/evaluating-storage/can-you-fork-it)
- **Serverless execution:** `disk.exec()` / `archil.exec()` run shell commands in fresh Firecracker microVMs with disk mounts; command execution has a five-minute cap. [Serverless tool calls](https://archil.com/guides/building-agents/serverless-tool-calls)
- **Persistent sandbox:** create, stop, restart, and fork sandboxes; their root filesystem is an Archil disk. [Sandboxes](https://archil.com/product/sandboxes)
- **Storage regions and deployment:** public disk regions are AWS `us-east-1`, `us-west-2`, `eu-west-1` and GCP `us-central1`; execution/sandboxes are AWS-only per the current agent storage guide. Enterprise BYOC is also described. [Filesystem](https://archil.com/product/filesystem), [storage limits](https://archil.com/guides/storage-for-agents/what-archil-does)

## Agent-relevant features

- `@archildata/ai-sdk` provides `createDiskTools` for read, write, list, grep, and bash tools on a disk; Archil's examples integrate it with Vercel AI SDK `generateText`. [Official homepage quickstart](https://archil.com/), [agent filesystem guide](https://archil.com/article/filesystem-for-ai-agents-with-persistent-shared-storage)
- Serverless bash can serve as a general-purpose agent tool, with each call running in a fresh microVM and selected disks mounted read-only, conditional, shared, or at a restricted subdirectory. That gives the caller a way to limit what a command can see or modify. [Serverless tool calls](https://archil.com/guides/building-agents/serverless-tool-calls)
- Sandbox egress policies support domain/CIDR rules on Developer and above. The guide says Free has a managed allowlist and denies other outbound traffic; Developer+ sandbox created without a policy has unrestricted egress. Forwarded requests include original host/scheme/port/path and sandbox ID headers for per-request audit trails. [Agent execution/security article](https://archil.com/article/serverless-bash-execution-on-a-persistent-cloud-filesystem-for-ai-agents)
- Per-disk mount tokens are documented with read-only, one-time, and TTL options; Archil says it stores a hash of the token. One disk per tenant is recommended because the token can reach every branch and checkpoint of that disk. [Agent platforms](https://archil.com/solutions/agent-platforms)
- Persistent agent workspaces, durable intermediate files, and parallel agent branches are explicitly promoted. The official pages reviewed do **not** document an Archil-hosted MCP server; do not claim MCP support based on this research. [Agent filesystem](https://archil.com/article/filesystem-for-ai-agents-with-persistent-shared-storage), [agent platforms](https://archil.com/solutions/agent-platforms)

## Known use cases / customers / examples

- **Agent workspaces:** durable notes, shared files, and handoff across agent runs; the docs provide a Vercel AI SDK example that summarizes notes to disk and reads the result from application code. [Example](https://archil.com/article/filesystem-for-ai-agents-with-persistent-shared-storage)
- **Inspect bucket data using shell/Python:** mount a bucket-backed disk read-only and use `grep`, `cat`, or Python over CSV files. [Example](https://archil.com/article/give-an-agent-access-to-an-s3-bucket-with-grep-cat-and-python)
- **Parallel attempts/evaluation:** checkpoint a workspace and branch it for multiple independent agent attempts. [Example](https://archil.com/article/fork-a-large-dataset-copy-on-write-for-parallel-agent-attempts)
- **CI/build workflows:** clone and build in one serverless call, then test the same persistent checkout in a later call. [Homepage example](https://archil.com/)
- **Jupyter/data analytics:** an older tutorial describes mounting data and using standard Python/Unix readers. [Jupyter tutorial](https://archil.com/article/jupyter-notebooks-on-archil)
- Archil's homepage says it powers “millions of agents each week” and is trusted by teams, but the fetched page did not expose named customer case studies; no named customer is asserted here. [Homepage](https://archil.com/)

## Agentic-payments use cases

These are proposed app designs, not Archil features or verified payment integrations. Keep actual authorization and settlement in a payment provider / deterministic service.

1. **Evidence-backed payment proposal:** agent stores invoices, merchant quotes, and its decision memo in a per-session disk; deterministic backend reads proposal and validates amount/payee before asking a human to approve. Uses persistent disk + SDK/S3 access. **Easy.** (inferred)
2. **Append-only decision trail:** write one structured decision record per proposed action, including policy version, model rationale, tool result, and approval ID; `fsync()` before presenting or executing a proposal. Durable storage is useful, but Archil does not itself enforce append-only immutability. **Easy.** (inferred)
3. **Spending-limit policy bundle:** store a versioned policy file and relevant account limits on a read-only disk; agent tool call reads it, while a deterministic authorization service enforces the limit immediately before payment. Archil supplies durable/read-only file access, not policy enforcement. **Easy.** (inferred)
4. **Isolated transaction review:** give a reviewer agent a read-only mount of evidence and a restricted writable subdirectory for its assessment, hiding unrelated tenant data. Uses `archil.exec` mount modes and `subdirectory`. **Medium.** (inferred)
5. **What-if / fraud-review branches:** checkpoint a synthetic transaction set and branch for multiple policy or fraud-agent strategies; compare decisions without mutating the common baseline. Uses checkpoints/branches, on Archil-managed disks. **Medium.** (inferred)
6. **Reproducible incident replay:** preserve the exact input files, ruleset version, and tool outputs for a suspicious decision, then rerun deterministic analysis in a sandbox or serverless call. Archil preserves files and offers isolated compute; replay orchestration is app code. **Medium.** (inferred)
7. **Merchant document workspace:** let an agent search receipts, invoices, and remittance files with grep/Python while exposing only that tenant's disk or subfolder. Avoid giving shell execution access to payment credentials. Uses file tools, read-only mounts, per-disk scoping. **Easy.** (inferred)
8. **Outbound network containment for research agent:** run a payment-research agent in a sandbox with deny-by-default egress plus explicitly allowed data sources; retain request metadata and decision logs. Egress controls require Developer+ policy configuration; design is more complex, and policy must be verified before use. **Hard.** (inferred)

## Fastest path to working code

1. Create an Archil account at [archil.com](https://archil.com/). The Developer plan is listed at $0/month, no credit card, with 10 GB performance storage, 30 sandbox minutes monthly, and up to five filesystems. [Pricing](https://archil.com/pricing)
2. For the Archil Holiday Hackathon running Dec 3–14, 2026, the official page says joining gives $100 in credits lasting one month; it requires an Archil-based project, public GitHub repo, demo video, and X post for entry. Confirm you are eligible and joined in the console. [Hackathon terms](https://archil.com/holiday-hackathon)
3. Create a disk in an AWS region if using `exec`/sandboxes; the storage guide says GCP disks cannot currently use Archil execution. Create disk in the console or SDK and copy its ID. [Filesystem](https://archil.com/product/filesystem), [storage guide](https://archil.com/guides/storage-for-agents/what-archil-does)
4. In a Node/TypeScript project install the official packages:

   ```sh
   npm install ai@7 disk @archildata/ai-sdk
   ```

5. Set `ARCHIL_API_KEY`, `ARCHIL_REGION` (for example `aws-us-east-1`), and `AI_GATEWAY_API_KEY` as shown in Archil's quickstart. Never put the API key or payment-provider credentials in agent-visible files. [Quickstart](https://archil.com/)
6. Minimal disk command example, based on the official SDK examples:

   ```ts
   import * as archil from "disk";

   const disk = await archil.getDisk(process.env.ARCHIL_DISK_ID!);
   const result = await disk.exec("mkdir -p proposals && printf '%s\\n' '{\\"status\\":\\"draft\\"}' > proposals/payment.json");
   if (result.exitCode !== 0) throw new Error(result.stderr);
   console.log(result.stdout);
   ```

   Official agent integration: `createDiskTools(disk)` supplies disk tools to `generateText`; see the full example at [agent filesystem guide](https://archil.com/article/filesystem-for-ai-agents-with-persistent-shared-storage).
7. For a local mount instead, install client with `curl -s https://archil.com/install | sh`, set a disk-scoped `ARCHIL_MOUNT_TOKEN`, then `sudo --preserve-env=ARCHIL_MOUNT_TOKEN archil mount <disk-id-or-name> /mnt/archil --region aws-us-east-1`. S3 CLI users also need `AWS_REQUEST_CHECKSUM_CALCULATION=when_required` per the product page. [Filesystem setup](https://archil.com/product/filesystem)

**Auth gotchas:** SDK calls use an Archil API key; mounts use a disk mount token. Don't assume those are interchangeable. Mount command examples preserve the token through `sudo`. The basic quickstart also needs an AI Gateway key if using its Vercel AI SDK model example. [Filesystem](https://archil.com/product/filesystem), [homepage](https://archil.com/)

## How it combines with the other two sponsors (MongoDB / Coder / Archil)

- **MongoDB as authoritative payment state; Archil as durable evidence/workspace:** MongoDB stores accounts, policy counters, idempotency keys, approvals, and transaction state; Archil stores source documents, agent scratch files, decision artifacts, and replay inputs. Backend validates from MongoDB before sending a payment. (inferred)
- **Coder as team development environment; Archil as shared agent data:** develop/run the app in Coder workspaces and mount or access the same Archil disk for common fixtures, agent-generated files, and demo artifacts. Verify Coder environment supports the Archil mount client or use the SDK/API path. (inferred)
- **End-to-end demo:** agent reads a mock invoice from Archil, MongoDB-backed policy service checks amount and remaining allowance, a human approves in the app, and the approved state/result is written to MongoDB with the evidence bundle retained on Archil. (inferred)

## Risks and gotchas

- Serverless command calls time out at five minutes; default compute is 2 vCPU/4 GiB, with higher sizes configurable up to 32 vCPU/64 GiB on paid plans. Stdout/stderr responses cap at trailing 128 KiB; long scripts can be stored on disk and invoked. [Limits](https://archil.com/guides/building-agents/serverless-tool-calls)
- Pricing page lists Developer $0/month, 10 GB performance storage and 30 sandbox minutes, then $0.30/GB-month and $0.27/hour for sandboxes; Team is $500/month. Rates vary by region. The hackathon credit offer is separate from standard free-tier terms. [Pricing](https://archil.com/pricing), [hackathon](https://archil.com/holiday-hackathon)
- Customer-bucket sync is described as paid-plan functionality; the source bucket can lag the Archil-safe copy by tens of seconds to minutes. On Developer/Team, customer-bucket disks do not support checkpoint/branch; Enterprise does. [Filesystem](https://archil.com/product/filesystem), [branch restriction](https://archil.com/article/serverless-bash-execution-on-a-persistent-cloud-filesystem-for-ai-agents)
- Writes from multiple clients need coordination. Conditional mode is last-write-wins and runs relevant mutations server-side; shared mode uses checkouts. A crashed checkout may require `--force`, which discards writes not yet synced. [Sharing semantics](https://archil.com/guides/how-file-systems-work/anatomy-of-a-file-create)
- Checkpoints/branches cannot currently be deleted individually, according to the storage limits guide; many ephemeral branches can accumulate billed data. [Storage limits](https://archil.com/guides/storage-for-agents/what-archil-does)
- Public serverless execution is AWS-only today; use an AWS region for the hackathon demo if relying on `disk.exec` or sandboxes. [Storage limits](https://archil.com/guides/storage-for-agents/what-archil-does)
- A disk token reaches all branches/checkpoints for that disk. Use separate disks for tenant isolation and avoid mixing secrets or tenants on one disk. [Agent platforms](https://archil.com/solutions/agent-platforms)
- Archil provides storage and execution boundaries, not payment authorization, ledger correctness, immutable audit retention, or a guarantee that agent behavior is safe. Those need app-level deterministic controls. (inferred)

## Sources

All sources below are official Archil pages or Archil's GitHub organization, accessed December 5, 2026. Article publication dates are included where the page exposed them.

- https://archil.com/ — product overview and quickstart (accessed Dec 5, 2026)
- https://archil.com/product/filesystem — filesystem product and mount/S3 example (accessed Dec 5, 2026)
- https://archil.com/product/sandboxes — sandbox product (accessed Dec 5, 2026)
- https://archil.com/pricing — plan/pricing page (accessed Dec 5, 2026)
- https://archil.com/holiday-hackathon — Holiday Hackathon terms (Dec 3–14, 2026; accessed Dec 5)
- https://archil.com/article/filesystem-for-ai-agents-with-persistent-shared-storage — agent filesystem article (Oct 30, 2026)
- https://archil.com/article/serverless-bash-execution-on-a-persistent-cloud-filesystem-for-ai-agents — serverless execution and egress article (published Nov 2026 per page; accessed Dec 5)
- https://archil.com/guides/building-agents/serverless-tool-calls — tool-call guide and limits (accessed Dec 5, 2026)
- https://archil.com/guides/building-agents — agent architecture guide (checked Nov 2026)
- https://archil.com/guides/storage-for-agents/what-archil-does — capabilities, cost behavior, and limits (checked Nov 2026)
- https://archil.com/guides/how-file-systems-work/anatomy-of-a-file-create — write modes and checkout behavior (accessed Dec 5, 2026)
- https://archil.com/solutions/agent-platforms — token scoping and tenant guidance (accessed Dec 5, 2026)
- https://archil.com/article/give-an-agent-access-to-an-s3-bucket-with-grep-cat-and-python — bucket/file tools example (published Nov 2026 per page)
- https://archil.com/article/fork-a-large-dataset-copy-on-write-for-parallel-agent-attempts — branch example (Oct 30, 2026)
- https://archil.com/guides/evaluating-storage/can-you-fork-it — checkpoint and branch timings (accessed Dec 5, 2026)
- https://archil.com/article/jupyter-notebooks-on-archil — Jupyter tutorial (page says published 1.2 years ago; accessed Dec 5, 2026)
- https://github.com/archil-data — public repositories, including `archil-sdk` (accessed Dec 5, 2026)
