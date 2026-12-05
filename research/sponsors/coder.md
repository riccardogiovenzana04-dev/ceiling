> **AI agent draft (Codex GPT-6-Luna, 2026-12-05).** Not every claim was re-checked. Before you quote a number, look for it in [research/README.md](../README.md), which marks each fact as verified or not.

# Coder: hackathon research

**Research date: 2026-12-05.** Dynamic product/docs checked on this date; source publication dates are noted where available. Coder's product/docs pages may change.

## What it is

Coder is an open-source, self-hosted platform for creating remote development workspaces on infrastructure a team controls. Teams define workspace environments with Terraform templates, then developers or coding agents use those repeatable environments through IDEs, terminals, SSH, or APIs. Its newer Coder Agents product runs the agent loop in Coder's control plane and uses workspaces for code access and command execution; model credentials stay in the control plane. Coder is infrastructure for building and governing coding-agent workflows, not a payment processor or turnkey payments agent.

## Core capabilities

- Terraform templates define workspace infrastructure and configuration; templates can be versioned and used to create consistent workspaces. [Templates](https://coder.com/docs/templates/managing-templates) · [template tutorial](https://github.com/coder/coder/blob/main/docs/tutorials/template-from-scratch.md)
- Provision workspaces on Docker, Kubernetes, cloud VMs, or other supported infrastructure; users manage lifecycle through UI or CLI. [Coder overview](https://coder.com/docs/) · [workspace management](https://coder.com/docs/workspaces/workspace-management)
- Connect with VS Code, JetBrains, browser IDEs, web terminal, or SSH; workspace connectivity uses Coder's secure tunnel. [Overview](https://coder.com/docs/) · [CLI](https://coder.com/docs/reference/cli)
- Expose a REST API for workspaces, templates, audit events, chats, and other deployment operations. [API reference](https://coder.com/docs/reference/api) · [workspace endpoints](https://coder.com/docs/reference/api/workspaces)
- Schedule workspace start/stop and stop inactive workspaces to control compute use. [Scheduling](https://coder.com/docs/workspaces/workspace-scheduling)
- Collect control-plane, workspace, and audit logs; Coder documents audit events as captured in control-plane logs. [Logging](https://coder.com/docs/admin/monitoring/logs)

## Agent-relevant features

- **Coder Agents:** self-hosted coding-agent chat/API; it selects templates and provisions workspaces when tasks need files, shell commands, skills, or integrations. LLM calls go to configured providers; the workspace does not receive LLM keys. [Docs](https://coder.com/docs/coder-agents) · [getting started](https://coder.com/docs/coder-agents/getting-started). Coder announced the beta May 6, 2026; changelog says GA in v2.37 (published about three months before research date). [Launch post](https://coder.com/blog/introducing-coder-agents) · [v2.37 changelog](https://coder.com/changelog/coder-2-37)
- **Coder MCP server:** built-in MCP integration exposes workspace/template management, file and command operations, and agent-chat operations. Local mode uses CLI stdio; remote HTTP mode is experimental and requires OAuth2 provider plus `mcp-server-http` experiment. [MCP docs](https://coder.com/docs/mcp-server)
- **External/workspace MCP:** workspace templates can give Coder Agents MCP tools; admins can register shared MCP servers and set availability/ACLs. [Workspace MCP](https://coder.com/docs/coder-agents/bring-your-own-mcp-servers) · [Admin MCP controls](https://coder.com/docs/coder-agents/platform-controls/mcp-servers)
- **Skills, project instructions, memory, and subagents:** Coder Agents supports skills, MCP tools, ACP subagents, and project instructions/memory. [Extending agents](https://coder.com/docs/coder-agents/extending-agents) · [Projects](https://coder.com/docs/coder-agents/projects)
- **Isolation and governance:** Coder says agent workspaces can be network-isolated, with model credentials kept out of them. However, default agent workspaces inherit the user's workspace network access unless templates restrict it. [Architecture/security](https://coder.com/docs/v2.40/coder-agents/architecture) · [template security](https://coder.com/docs/coder-agents/platform-controls/template-optimization)
- **Auditability:** audit API and logs exist; Coder Agents documents actions as associated with the submitting user's identity. This helps trace agent activity, but should not be confused with a tamper-proof financial transaction ledger. [Audit API](https://coder.com/docs/reference/api) · [Agents security model](https://coder.com/docs/coder-agents/getting-started)
- **AgentAPI:** HTTP wrapper for controlling multiple coding agents, but the official GitHub repository marks it deprecated and unmaintained; Coder recommends Coder Agents or newer Coder Registry modules. Avoid making it the hackathon integration. [Repo/deprecation notice](https://github.com/coder/agentapi)
- **Coder Tasks are removed:** old Tasks API and `coder task` CLI are removed; use Coder Agents Chats API. This matters because older blog posts and tutorials still describe Tasks/AgentAPI. [Migration guide](https://coder.com/docs/coder-agents/tasks-to-chats-migration) · [v2.40 upgrade](https://coder.com/docs/v2.40/install/operate/upgrade/esr-2-34-2-40-upgrade)

## Known use cases / customers / examples

- **Dropbox:** Coder reports use across 1,000 developers; its story describes moving developer environments to Coder and mixing cloud/on-prem compute. [Story](https://coder.com/success-stories/dropbox) (page accessed 2026-12-05; no publication date shown in search result).
- **DekaBank:** Coder reports 60% less technically caused developer waiting time. [Coder customer index](https://coder.com/index.action) (accessed 2026-12-05; date not shown).
- **U.S. Defense Intelligence Organization:** Coder describes secure environments for 2,500+ developers. [Coder customer index](https://coder.com/index.action) (accessed 2026-12-05; date not shown).
- **Global financial services company:** Coder's 2024 blog describes combining Coder with Kubernetes to move development environments to cloud infrastructure. [Blog](https://coder.com/blog/a-global-financial-services-company-brings-value-with-coder) (published about 2.3 years before research date).
- **Community template example:** official repo tutorial provisions an Ubuntu workspace in Docker using a Terraform template. [Tutorial](https://github.com/coder/coder/blob/main/docs/tutorials/template-from-scratch.md) (repo page accessed 2026-12-05).

## Agentic-payments use cases

These are project patterns inferred from Coder's documented capabilities, not built-in payment features.

1. **Isolated payment decision runner:** run the decision/policy code in a dedicated workspace template with no unnecessary egress; expose only a narrow payment-provider service. Uses Terraform templates and configurable network boundaries. **Medium** (inferred; sandboxing is useful, but egress policy and payment service must be implemented/configured). [Template security](https://coder.com/docs/coder-agents/platform-controls/template-optimization)
2. **Human approval gate before money moves:** use a Coder Agent to inspect an intended transfer and prepare a proposal or review artifact, while the app's own approval endpoint requires a person to authorize execution. Coder supplies agent workspace and API/MCP integration; approval semantics are app code. **Medium** (inferred). [Chats API](https://coder.com/docs/reference/api/chats/create-chat/) · [MCP docs](https://coder.com/docs/mcp-server)
3. **Policy-as-code review:** store spending limits/merchant rules in the project repo and use a workspace agent to propose changes or explain why a transaction violates them; require code review before activating policy. Coder templates/workspaces and agent chat support the workflow, but Coder does not itself enforce payment limits. **Medium** (inferred). [Templates](https://coder.com/docs/templates/managing-templates) · [Coder Agents](https://coder.com/docs/coder-agents)
4. **Reproducible payment simulation:** create a workspace from a pinned template with mock provider credentials/data to replay synthetic transactions and test guardrails. Coder provides repeatable environments; replay/synthetic data are app responsibilities. **Medium** (inferred). [Template versioning](https://coder.com/docs/templates/managing-templates)
5. **Auditable exception investigation:** an agent can examine logs/code and draft an explanation for a flagged transfer; retain the Coder chat/audit trail alongside the app's own immutable ledger record. Coder has chat history and audit facilities; a durable financial ledger must live in the app/database. **Medium** (inferred). [Audit API](https://coder.com/docs/reference/api) · [Coder Agents](https://coder.com/docs/coder-agents)
6. **Bounded transaction-monitoring tools via MCP:** expose read-only account/transaction lookup and a separate proposal tool to an agent; keep actual execute/transfer operation behind an independent policy/approval service. Coder supports MCP integrations and ACLs; tool permissions and limits are ours to implement. **Medium** (inferred). [MCP server controls](https://coder.com/docs/coder-agents/platform-controls/mcp-servers) · [Bring your own MCP](https://coder.com/docs/coder-agents/bring-your-own-mcp-servers)
7. **Short-lived investigation workspaces:** create an isolated workspace per fraud/chargeback case with the right code and sanitized case data, then stop it after use. Workspace lifecycle and templates support this; automate provisioning/cleanup and scrub data in app logic. **Hard** (inferred; integration and lifecycle automation in one day add risk). [Workspaces](https://coder.com/docs/workspaces/workspace-management) · [API](https://coder.com/docs/reference/api/workspaces)

## Fastest path to working code

**Practical recommendation:** if the hackathon provides a working Coder deployment, use its API or MCP server. If not, self-hosting Coder plus provisioning a cloud/Kubernetes/Docker workspace and configuring an LLM provider may consume too much of a one-day build; use one prepared local Docker template if already available. Coder is self-hosted, so the Community edition being free does not mean hosted compute or model usage is free. [Plans](https://coder.com/pricing) · [Getting started](https://coder.com/docs/coder-agents/getting-started)

1. Get the deployment URL, user access, organization ID, at least one configured model, and a usable workspace template from the event/Coder sponsor.
2. Install CLI: `curl -fsSL https://coder.com/install.sh | sh` (official download page). [Downloads](https://coder.com/downloads)
3. Authenticate: `coder login https://<your-coder-host>`; then `coder organizations list`, `coder templates list`, and `coder list` to confirm access. [CLI](https://coder.com/docs/reference/cli)
4. For API calls, use a narrowly scoped API token for automation. `coder login token` gives the current session token; docs say sessions default to 24 hours. Keep it in an environment variable/secret store, never source control. [API auth](https://coder.com/docs/reference/api) · [Tokens/scopes](https://coder.com/docs/admin/users/sessions-tokens)
5. Official Go SDK package: `go get github.com/coder/coder/v2/codersdk`. There is no separate first-party Python or TypeScript SDK install command found in the current docs; REST is simplest for Python/JS. SDK/package version should match the deployment API. [Go SDK source](https://github.com/coder/coder/tree/main/codersdk) (repo accessed 2026-12-05).

Minimal Python API call to create a Coder Agent chat (requires Coder Agents enabled, organization membership, configured model, and token):

```python
import os, requests

url = os.environ["CODER_URL"].rstrip("/")
token = os.environ["CODER_SESSION_TOKEN"]
org_id = os.environ["CODER_ORG_ID"]
r = requests.post(
    f"{url}/api/v2/chats",
    headers={"Coder-Session-Token": token},
    json={"organization_id": org_id,
          "content": [{"type": "text", "text": "Review this payment policy for unsafe edge cases."}]},
    timeout=30,
)
r.raise_for_status()
print(r.json()["id"])
```

Endpoint and required `organization_id`/message shape are documented here: [Create chat API](https://coder.com/docs/reference/api/chats/create-chat/) and [Agents quickstart](https://coder.com/docs/coder-agents/getting-started). API tokens authenticate with `Coder-Session-Token`; do not assume the old `/api/v2/tasks` endpoint or `coder task` CLI still exists.

## How it combines with the other two sponsors (MongoDB / Archil)

- **Coder + MongoDB:** Coder workspace runs agent and backend; MongoDB stores accounts, policy versions, idempotency keys, proposed transfers, and a durable transaction/audit record. Keep execution authorization in application logic, not in Coder's workspace alone. (inferred)
- **Coder + Archil:** use a Coder-isolated workspace for agent decisioning and connect to Archil only through a narrow MCP/API adapter that permits read/check/propose operations; require an explicit app-side authorization step for transfer execution. Exact Archil integration depends on its documented API/tools. (inferred)
- **All three:** Coder provisions the reproducible agent environment; MongoDB holds policy/state/ledger; Archil provides the payments action rail. The demo can show policy check → bounded proposal → approval → execute → audit record. (inferred; confirm Archil's available interfaces before committing).

## Risks and gotchas

- Self-hosted means you need compute/infrastructure and ops; free Community software does not provide free hosted workspaces, and LLM provider costs are separate. Current pricing page lists Community as free and Premium as annual per-user pricing, with no universal hackathon credits listed. [Pricing](https://coder.com/pricing)
- Workspace provisioning depends on a correctly configured infrastructure provider/template, available capacity, network access, and Coder agent connectivity; provisioning can be a meaningful setup task. [Template tutorial](https://github.com/coder/coder/blob/main/docs/tutorials/template-from-scratch.md) · [Logs](https://coder.com/docs/admin/monitoring/logs)
- Network isolation is not automatic: agent workspaces inherit normal user workspace permissions and may have full internet egress unless templates restrict it. [Security guidance](https://coder.com/docs/coder-agents/platform-controls/template-optimization)
- The built-in remote MCP endpoint is experimental and needs OAuth2/experiment flags; local MCP via CLI is simpler if the team has Coder CLI credentials. [MCP docs](https://coder.com/docs/mcp-server)
- Legacy materials can mislead: Coder Tasks and its API/CLI were removed; AgentAPI is deprecated/unmaintained. Prefer current Coder Agents Chats API and verify endpoint versions against the live deployment. [Migration guide](https://coder.com/docs/coder-agents/tasks-to-chats-migration) · [AgentAPI repo](https://github.com/coder/agentapi)
- Coder provides coding-agent infrastructure and audit logs, not automatic financial controls, spending-limit enforcement, transaction replay, or a tamper-proof ledger. Those need application/database implementation. (inferred from documented product scope)
- Workspace activity can keep compute running; close IDE/SSH/terminal sessions and configure shutdown schedules to avoid idle costs. [Scheduling](https://coder.com/docs/workspaces/workspace-scheduling)

## Sources

All URLs below are primary Coder docs, official Coder blog/pages, or Coder GitHub. Access date for undated/current pages: 2026-12-05.

- https://coder.com/docs/
- https://coder.com/docs/templates/managing-templates
- https://coder.com/docs/workspaces/workspace-management
- https://coder.com/docs/workspaces/workspace-scheduling
- https://coder.com/docs/reference/cli
- https://coder.com/docs/reference/api
- https://coder.com/docs/reference/api/workspaces
- https://coder.com/docs/reference/api/chats/create-chat/
- https://coder.com/docs/admin/monitoring/logs
- https://coder.com/docs/coder-agents
- https://coder.com/docs/coder-agents/getting-started
- https://coder.com/docs/coder-agents/extending-agents
- https://coder.com/docs/coder-agents/projects
- https://coder.com/docs/coder-agents/platform-controls/mcp-servers
- https://coder.com/docs/coder-agents/bring-your-own-mcp-servers
- https://coder.com/docs/coder-agents/platform-controls/template-optimization
- https://coder.com/docs/v2.40/coder-agents/architecture
- https://coder.com/docs/coder-agents/tasks-to-chats-migration
- https://coder.com/docs/v2.40/install/operate/upgrade/esr-2-34-2-40-upgrade
- https://coder.com/docs/mcp-server
- https://coder.com/docs/admin/users/sessions-tokens
- https://coder.com/downloads
- https://coder.com/pricing
- https://coder.com/blog/introducing-coder-agents
- https://coder.com/changelog/coder-2-37
- https://coder.com/success-stories/dropbox
- https://coder.com/index.action
- https://coder.com/blog/a-global-financial-services-company-brings-value-with-coder
- https://github.com/coder/coder/blob/main/docs/tutorials/template-from-scratch.md
- https://github.com/coder/coder/tree/main/codersdk
- https://github.com/coder/agentapi
