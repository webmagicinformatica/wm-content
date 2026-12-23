# Research notes for AZ-401 (read 23 Dec 2026)

Exam: AZ-401 "Designing and Implementing Microsoft Agentic DevOps Solutions" (beta, Dec 2026).
Method: official docs only (learn.microsoft.com, docs.github.com, github.blog, github.github.com, devblogs.microsoft.com, git-scm.com). "updated" = the Learn page's `updated_at` stamp. Where sources disagree, both are given and marked **CONFLICT**. Where something could not be confirmed it is marked **UNCONFIRMED**.

**Naming watch (2026 renames that matter for questions):**
- GitHub "Copilot coding agent" is now **"Copilot cloud agent"**. The changelog says "formerly known as Copilot coding agent" (31 Mar 2026). The org policy is now **"Copilot in the cloud"**. Exam items written earlier may still say "coding agent".
- Copilot billing moved from **premium requests** to **AI Credits (AIC)** on 1 Jun 2026 (1 AIC = $0.01).
- Copilot agent secrets moved from the **`copilot` Actions environment** to **Settings > Secrets and variables > Agents**. They were migrated automatically.
- Azure Monitor "investigations / issues" now sit under the **Azure Copilot Observability Agent**.

---

## 1. GitHub Agentic Workflows (gh-aw)

**Status.** Technical preview on 13 Feb 2026 (changelog). Public preview on 11 Jun 2026, which added support for the built-in `GITHUB_TOKEN`. **Generally available on 28 Oct 2026** (changelog; one URL variant is dated 10-27). GA covers github.com on GitHub Free, Team and Enterprise. Using the default Copilot engine needs a Copilot license. It is an open-source project from GitHub Next. GHES end-to-end support is not confirmed in the FAQ.

**What it is.** You write repository automation in Markdown: YAML frontmatter plus natural-language instructions. `gh aw compile` turns it into a standard GitHub Actions workflow, and a coding agent runs it inside Actions. The agent job is read-only. Any write must go through declared **safe outputs**, which separate, permission-scoped jobs carry out after threat detection.

**Files.**
- `.github/workflows/<name>.md` is the source.
- `.github/workflows/<name>.lock.yml` is the compiled workflow. It has SHA-pinned actions, resolved imports and permissions.
- Commit both files to the default branch.
- Frontmatter changes need a recompile. Edits to the Markdown body take effect on the next run without one (FAQ).

**CLI (`gh extension install github/gh-aw`).**
- Setup: `init` (adds `.gitattributes` and a dispatcher skill; `--engine`), `add` (install from the Agentics collection, another repo or a URL), `add-wizard` (interactive, prompts for secrets), `new`.
- Secrets and checks: `secrets set` / `secrets bootstrap`, `doctor`.
- Build: `compile` (`--watch`, `--strict`, `--validate`, `--zizmor`, `--purge`), `validate`, `lint`, `fix` (codemods).
- Run: `run` (dispatch now), `trial` (run in a host repo).
- Monitor: `status`, `list`, `logs`, `audit <run-id>`, `forecast` (cost forecast, no longer experimental at GA).
- Manage: `enable`, `disable`, `remove`, `update`, `upgrade`, `mcp`.

**Key frontmatter.**
- `on` is the trigger. It uses Actions syntax plus extras: schedules (for example `schedule: daily`), slash commands, labels, `workflow_dispatch`, `repository_dispatch`.
- `permissions` (read scopes), `engine`, `model` / `model-routing`, `tools` (for example `github`, bash, browser, MCP), `safe-outputs`, `network` (domain or ecosystem allowlist), `imports`, `secrets`, `environment` (protection rules can require human approval before safe-output jobs run).
- Strictness and limits: `strict` (default **true**), `timeout-minutes` (default **20**), `max-turns` (default 500), `max-ai-credits` (default **1000 AIC** per run), `max-daily-ai-credits`.
- Runners: `runs-on` (default `ubuntu-latest`), `user-rate-limit`.

**Engines.**
- The default is **GitHub Copilot** (Copilot CLI). Others: Claude Code (`ANTHROPIC_API_KEY`), OpenAI Codex (`CODEX_API_KEY` / `OPENAI_API_KEY`) and Google Gemini (`GEMINI_API_KEY`). The FAQ also lists "Pi".
- For Copilot in org-owned repos, docs recommend the built-in `GITHUB_TOKEN` with `permissions: copilot-requests: write`, which bills the org. The alternative is a `COPILOT_GITHUB_TOKEN` secret.
- The org admin must enable the "Copilot CLI" and "Allow use of Copilot CLI billed to the organization" policies.

**Safe outputs.**
- Issues: `create-issue` (default max 1), `add-comment` (1), `update-issue`, `close-issue`, `create-discussion`, `add-labels` (5), `assign-to-agent`.
- Pull requests: `create-pull-request` (1), `push-to-pull-request-branch`, `create-pull-request-review-comment` (10).
- Other: `dispatch-workflow` (3), `create-code-scanning-alert`, `upload-asset`, `noop`, `report-missing-tool`, and custom `jobs:`.
- **Staged mode** (`staged: true`) previews outputs without writing.
- PRs are never merged automatically. `merge-pull-request` exists only as experimental.

**Security.**
- Agent sandbox: the agent runs in a container in the Actions VM.
- Firewall: the **Agent Workflow Firewall (AWF)** blocks egress except to domains declared in `network:`.
- Threat detection job: runs between the agent and the safe-output jobs. It blocks prompt injection, secret leaks and malicious patches.
- Secrets: they are never passed to the agent automatically.
- Integrity filtering: `min-integrity: approved` is applied automatically on public repos.
- Strict mode: workflows compiled with `strict: false` cannot run in public repos.
- Micro-VM isolation: GA added micro-VM isolation (Cloud Hypervisor) and enclaves for cross-repo workflows.

**Cost.** gh-aw itself is free. You pay Actions minutes plus inference (AI Credits, or the provider's bill for non-Copilot engines). The tech-preview blog said a Copilot run typically used "two premium requests" (agent plus guardrail check). That figure predates AI Credits.

**Likely exam facts.**
1. Edit the `.md` and recompile to `.lock.yml` when the frontmatter changes. Actions runs the lock file.
2. Writes happen only through `safe-outputs`. The agent job is read-only.
3. The default engine is Copilot. Claude and Codex need their own API-key secrets.
4. The AWF firewall plus `network:` allowlist controls egress. Threat detection gates writes.
5. `max-ai-credits` and `timeout-minutes` bound cost and runtime.

**Sources.**
- https://github.blog/changelog/2026-02-13-github-agentic-workflows-are-now-in-technical-preview/
- https://github.blog/changelog/2026-06-11-github-agentic-workflows-is-now-in-public-preview
- https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available
- https://docs.github.com/en/copilot/concepts/agents/about-github-agentic-workflows
- https://github.github.com/gh-aw/reference/faq/
- https://github.github.com/gh-aw/reference/frontmatter/
- https://github.github.com/gh-aw/reference/safe-outputs/
- https://github.github.com/gh-aw/setup/cli/
- https://github.blog/ai-and-ml/automate-repository-tasks-with-github-agentic-workflows/

---

## 2. Azure SRE Agent

**Status.**
- **GA in March 2026**: Tech Community, 10 Mar 2026; Azure Updates AZ558321.
- A 30-day trial for new customers followed (Azure Updates AZ569760, Aug 2026).
- **CONFLICT:** the Learn FAQ (updated 4 Jun 2026) still lists regions Sweden Central, East US 2 and Australia East. The quickstart (updated 30 Oct 2026) says to "Select East US 2". The current region list is shown in the portal during agent creation.
- An agent can manage resources in any region.

**What it is.** An AI operations agent, with resource type `Microsoft.App/agents`. It connects to Azure resources, observability tools, incident platforms and source repos. For incidents it gathers signals, finds probable root cause, and proposes or executes mitigations. Behaviour is governed by RBAC, run modes, hooks and tool policies. It has three patterns:
- automate incidents
- scheduled workflows (health checks, compliance sweeps)
- investigate and advise (chat)

**Create.**
- Use the portal (https://aka.ms/sreagent/portal); the agent portal is **sre.azure.com**.
- Steps: Create > subscription, a new resource group for the agent, agent name, region > **Choose resource groups** to monitor (the "managed resource groups") > Create.
- You can change managed resource groups later under Settings > Managed resource groups. Removing one doesn't affect the RG itself.
- Prerequisites:
  - `Microsoft.Authorization/roleAssignments/write`, via **User Access Administrator** or **Role Based Access Control Administrator**. The FAQ says Owner or User Access Administrator on the subscription.
  - The **Microsoft.App** resource provider must be registered.
  - Allow `*.azuresre.ai` through firewalls.
- Bicep/CLI deployment is supported.

**Agent identity and permissions.**
- Each agent gets an automatically created **user-assigned managed identity (UAMI)**.
- At creation you choose a **permission level**:
  - **Reader**: monitoring roles plus resource-type reader roles. The agent asks for elevation via OBO when it must act.
  - **Privileged**: monitoring roles plus resource-type contributor roles, for example Container App Contributor.
- Always assigned: Reader, Log Analytics Reader and Monitoring Reader on each RG, plus **Monitoring Contributor at subscription scope**, so the agent can acknowledge and close alerts.
- With no RGs assigned, the agent has no permissions.
- You can only remove whole RGs, not individual permissions.
- When the UAMI lacks a permission, the agent uses the **Microsoft Entra on-behalf-of (OBO)** flow. Only an **SRE Agent Administrator** with a work or school account can authorize it, and the permission is not retained.

**User roles (Azure RBAC on the agent resource).**
- **SRE Agent Reader**: view only.
- **SRE Agent Standard User**: chat, diagnostics, request actions, scheduled tasks, upload knowledge, add code repo connectors.
- **SRE Agent Author**: create custom agents and response plans, configure incident management. It **cannot chat** or approve.
- **SRE Agent Administrator**: approve actions, manage connectors, delete. The creator gets this role automatically.
- Azure Owner/Contributor do **not** replace these roles (control plane vs data actions).

**Run modes.**
- **Review**: the agent proposes, an Administrator clicks Approve/Deny. Only Azure infrastructure write operations get Approve/Deny. Other actions, such as email or Teams, follow the plan.
- **Autonomous**: the agent executes and then reports.
- Set per **incident response plan** and per **scheduled task**, through "Agent autonomy level". The default for both is **Autonomous**.
- The agent-level default under Settings > Basics is **Review** and acts as the fallback.
- Microsoft recommends Review for prod and security alerts, and Autonomous for dev, health checks and reports. Start in Review for 2–4 weeks.
- Run mode is the approval workflow. Permissions are resource access. Both must allow an action.

**Extension points.**
- **Skills**: marketplace runbooks and Azure CLI.
- **Custom agents**, formerly "subagents". Built in the agent builder / Agent Canvas.
- **Python tools**.
- **MCP servers**: Datadog, Splunk, New Relic, Dynatrace, Elastic, custom.
- **Agent hooks**.
- **Tool access policies**: allow / ask / deny per tool.

Knowledge base: upload documents. The agent also keeps memory from past investigations. Network modes are Unrestricted (default), Limited and Azure VNet. A Private Plugins Marketplace distributes skills from a private GitHub repo.

**Incident integrations.**
- **Azure Monitor alerts** is the default.
- **PagerDuty** needs an API key and is set under Incidents > Connect an incident platform.
- **ServiceNow**.
- Only one incident platform connects at a time; disconnect first to switch.
- Notifications go through Teams and Outlook.
- Flow: receive alert > query App Insights / Log Analytics > root-cause hypothesis > create or update the ticket with summary, mitigations and an approval action.
- Response plans filter alerts by severity, service or keyword.

**Code integration.**
- **GitHub** connects in three ways: Code Access (code search and error-to-source), GitHub Connector (create issues, open/merge PRs, trigger Actions workflows) and GitHub MCP.
- Auth options are OAuth (auto-refresh, 10 tokens per agent), PAT, or BYO GitHub App with the private key in Key Vault. `*.ghe.com` requires the BYO App.
- **Azure DevOps** repos and work items are also supported.
- The usual code-fix pattern: the agent files a GitHub issue with investigation details, and the issue is assigned to Copilot cloud agent, which opens a PR. This is shown in Microsoft blog walkthroughs, not as a documented one-click flow (**UNCONFIRMED** as a built-in feature).

**Billing (Azure Agent Units, AAU).**
- **Always-on flow**: 4 AAU per agent-hour, from creation until **deletion**. Stopping the agent does not stop it.
- **Active flow**: token-metered per model. Example per 1M tokens: Claude Opus 4.6 is 100 in / 500 out; GPT-5.3 Codex is 35 / 280.
- Set a monthly active-flow limit (500–1,000,000 AAU) in Build + setup > Monitor > Agent consumption. When the limit is hit, chat and actions stop until next month.
- Waiting for approval isn't billed.
- The money price per AAU is on the Azure pricing page (not captured here).

**Likely exam facts.**
1. To create an agent you need roleAssignments/write (UAA or RBAC Admin) and the Microsoft.App provider.
2. Reader vs Privileged permission level, with OBO fallback that only an SRE Agent Administrator can authorize.
3. Run modes are set per response plan or task. Review requires Administrator approval for Azure write operations.
4. Four built-in roles. Author can't chat or approve.
5. AAU billing: always-on plus active flow. Only deleting an agent stops always-on billing.

**Sources.**
- https://learn.microsoft.com/en-us/azure/sre-agent/overview (updated 29 Oct 2026)
- https://learn.microsoft.com/en-us/azure/sre-agent/usage (30 Oct 2026)
- https://learn.microsoft.com/en-us/azure/sre-agent/permissions (17 Nov 2026)
- https://learn.microsoft.com/en-us/azure/sre-agent/user-roles (17 Nov 2026)
- https://learn.microsoft.com/en-us/azure/sre-agent/run-modes (11 Jun 2026)
- https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing (29 Oct 2026)
- https://learn.microsoft.com/en-us/azure/sre-agent/faq (4 Jun 2026)
- https://learn.microsoft.com/en-us/azure/sre-agent/github-connector (4 Jun 2026)
- https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-general-availability-for-the-azure-sre-agent/4500682

---

## 3. Azure Copilot Observability Agent (Azure Monitor issues and investigations)

**Name and status.**
- Official name: **"Azure Copilot Observability Agent"**. It appears in Azure Monitor; Learn docs sit under `azure-monitor/aiops/`.
- History: public preview (Azure Updates AZ528538; Tech Community "Public Preview Update", 14 May 2026), then **GA announced June 2026** (Microsoft blog, 23 Jun 2026).
- Billing has been live since **1 Jul 2026**.
- Still **preview**: **Autonomous operations**, the **Observability Agent resource**, and **Azure Monitor issues** (the issues link is labelled "(preview)").
- **CONFLICT:** the Learn overview (9 Oct 2026) doesn't label the core agent preview, but individual pages do label sub-features preview.

**What it does.**
- **Chat with your data**: natural language over logs and metrics. It is scoped to the resource where it is launched, for example from the "Observability Agent" button in the Application Insights / Logs toolbar.
- **Deep investigations**: correlate app, infra and platform signals into a report with root-cause candidates and next steps. Optimized for AKS, App Insights and VMs. Start one from an alert (**Investigate**), from agent chat, Logs, Activity log, or an alert email.
- **Azure Monitor issues**: the persistent record of an investigation. It holds title, severity, state, background, investigations, related alerts and resources. Chat context is temporary; you save it as an issue.
- **Autonomous operations (preview)**: background alert correlation into issues, plus automatic deep investigation on the issues the agent creates. Custom instructions can also promote a single alert to an issue.
- It **does not** restart resources, change configuration or resolve issues ("controlled autonomy").

**Where issues live.**
- Issues are stored in an **Azure Monitor Workspace (AMW)**. You can set a default AMW per subscription.
- View issues in Azure Monitor (across AMWs) or per AMW.
- **Issue actions** use action groups on the AMW. Targets: email, SMS, voice, Logic Apps, Event Hubs, Functions, Automation runbook, webhook, and secure webhook for ServiceNow. A Logic App can create Azure DevOps or Jira work items.

**Set up.**
- Chat and investigations need **no provisioning**. Users need **Azure Copilot access**, which tenant admins control.
- For autonomous operations, create an **Observability Agent resource** (`Microsoft.Monitor/observabilityAgents`) in the portal or with ARM/Bicep. CLI and Terraform are not supported in preview.
  - Choose a system- or user-assigned managed identity.
  - Target one App Insights resource in the portal (up to 10 via the API).
  - Write custom instructions (max 8,192 chars).
  - Operations tab: an "Investigation" checkbox toggles automatic deep investigations.
  - Limit: 5 resources per subscription.
- Regions: Australia East, Canada Central, Central US, East Asia, East US, South Central US, UK South, West Central US, West Europe.

**Permissions.** To create or save an issue you need **Contributor, Monitoring Contributor or Issue Contributor** on the AMW. Issues follow AMW RBAC.

**Billing.**
- Unit: **Azure Agent Credit (AAC)**. It is uniform across models and charged to the monitored resource's subscription.
- Chat and deep investigations are billable. One deep investigation is capped at 500 AAC.
- Alert correlation is not billed during preview. Automatic investigations are billed.
- Note: this unit differs from SRE Agent's **Azure Agent Units (AAU)**. Don't mix them up.

**Limits.** No conversation beyond 24 h. English only. No CMK for conversations.

**Likely exam facts.**
1. Investigations persist as Azure Monitor issues in an Azure Monitor Workspace.
2. Creating an issue needs Issue Contributor, Monitoring Contributor or Contributor on the AMW.
3. Autonomous ops need an Observability Agent resource with a managed identity. It correlates and investigates but never remediates.
4. Access is gated by Azure Copilot access controls.
5. Notifications and ServiceNow go through action groups on the AMW.

**Sources.**
- https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-overview (9 Oct 2026)
- https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/issues-overview (17 Aug 2026)
- https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-autonomous-operations (23 Jun 2026)
- https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing (13 Jul 2026)
- https://techcommunity.microsoft.com/blog/azureobservabilityblog/public-preview-update-azure-copilot-observability-agent/4517871
- https://blogs.microsoft.com/blog/2026/06/23/rethinking-cloud-operations-with-agentic-observability/

---

## 4. Azure DevOps MCP Server

**Status.**
- Local server: public preview in June 2025.
- **Remote (hosted) server**: public preview on 17 Mar 2026 (devblogs), added to Microsoft Foundry on 19 Mar 2026, and **GA on 5 Aug 2026** (devblogs "Azure DevOps Remote MCP Server GA").
- The Learn pages (updated 17 Dec 2026) call remote the **recommended** option. The repo says remote "will eventually replace the local server"; local remains supported.
- The server is free; standard Azure DevOps pricing applies.

**Remote server.**
- URL: **`https://mcp.dev.azure.com/{organization}`**. You can omit the org, but then you must pass it in each tool call.
- Streamable HTTP transport.
- **Microsoft Entra ID OAuth only**. The org must be Entra-backed; standalone MSA orgs are not supported.
- VS Code `.vscode/mcp.json`:
  ```json
  {"servers":{"ado-remote-mcp":{"url":"https://mcp.dev.azure.com/{organization}","type":"http"}},"inputs":[]}
  ```
  Then open Copilot Chat in agent mode and sign in with Entra.
- Headers:
  - `X-MCP-Toolsets`: values `repos`, `wit`, `pipelines`, `wiki`, `work`, `testplan`, `advsec`, `elm`, `all` (default).
  - `X-MCP-Readonly: true`.
  - `X-MCP-Tools`: individual tools. Don't combine it with Toolsets.
  - `X-MCP-Insiders`.
- Delegated OAuth scopes: `repos.read/write`, `wit.read/write`, `pipelines.read/write/manage`, `wiki.*`, `work.*`, `advsec.read`. Write includes read, and manage includes write.
- The legacy `Ado.Mcp.Tools` scope grants everything. Scopes never exceed the user's own ADO permissions.
- Supported clients: VS Code + Copilot, Visual Studio, Foundry, Copilot Studio, Copilot CLI and the GitHub Copilot app.
- Cursor and Claude Code need a custom Entra app registration. The Azure DevOps MCP enterprise app ID is `2a72489c-aab2-4b65-b93a-a91edccf33b8`.
- Claude Desktop and Codex are not supported, because Entra doesn't support dynamic client registration. Use the local server for them.
- **CONFLICT:** the Aug GA blog lists Claude Code and Cursor as "not yet supported", while the Dec Learn page shows them supported with a custom app registration.

**Local server.**
- npm `@azure-devops/mcp`. Run `npx -y @azure-devops/mcp {organization}`. Requires Node.js 20+.
- `stdio` transport.
- Domains via `-d`: `core`, `work`, `work-items`, `search`, `test-plans`, `repositories`, `wiki`, `pipelines`, `advanced-security`. Always include `core`; omit `-d` to load all domains.
- Auth via `--authentication`; the README example uses `azcli`. Learn says PAT or Entra. Other option names are **UNCONFIRMED**.
- Env vars `ado_mcp_project` and `ado_mcp_team` set defaults.

**Copilot cloud agent.** Add the server in repo Settings > Copilot > MCP servers (see §5). Entra interactive OAuth isn't available there, so the local server with a PAT in a `COPILOT_MCP_` secret is the practical route. This is inferred, not documented by Microsoft (**UNCONFIRMED**).

**Security.** Tool output (wikis, work items, PR comments, logs) is untrusted, so watch for prompt injection. Mitigations: read-only mode, least toolsets and scopes, manual approval of tool calls.

**Likely exam facts.**
1. Remote URL `https://mcp.dev.azure.com/{org}`, type `http`, Entra auth, Entra-backed org required.
2. Restrict with `X-MCP-Toolsets` and `X-MCP-Readonly`.
3. The local package is `@azure-devops/mcp` with `-d` domains and Node 20+.
4. Use local for clients without Entra support, such as Claude Desktop and Codex.
5. Read-only mode does not stop prompt injection through other tools.

**Sources.**
- https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server (17 Dec 2026)
- https://learn.microsoft.com/en-us/azure/devops/mcp-server/mcp-server-overview (17 Dec 2026)
- https://devblogs.microsoft.com/devops/azure-devops-remote-mcp-server-public-preview
- https://devblogs.microsoft.com/devops/azure-devops-remote-mcp-server-ga/
- https://github.com/microsoft/azure-devops-mcp

---

## 5. GitHub MCP Server

**Remote.**
- Base URL `https://api.githubcopilot.com/mcp/`.
- Path variants: `/readonly`, `/insiders`, `/x/all`, `/x/{toolset}`, `/x/{toolset}/readonly`. Only one toolset per path; use the header to combine toolsets.
- Headers:
  - `X-MCP-Toolsets` (comma list)
  - `X-MCP-Tools`
  - `X-MCP-Readonly`
  - **`X-MCP-Lockdown`**: hides public-repo issue/PR/comment content from users **without push access**. It is "a best-effort content filter, not a security boundary".
  - `X-MCP-Insiders`
- Auth: OAuth or PAT (`Authorization: Bearer`).
- GitHub Enterprise Cloud (ghe.com) can use the remote server; GHES cannot.

**Local.**
- Docker image `ghcr.io/github/github-mcp-server` with `GITHUB_PERSONAL_ACCESS_TOKEN`.
- `--toolsets` / `GITHUB_TOOLSETS` (the flag wins), `--read-only` (overrides toolsets), `--lockdown-mode` / `GITHUB_LOCKDOWN_MODE`, `--gh-host` / `GITHUB_HOST` for GHES or ghe.com.
- **Default toolsets**: `context`, `repos`, `issues`, `pull_requests`, `users`.
- Others: `actions`, `code_security`, `dependabot`, `discussions`, `gists`, `git`, `labels`, `notifications`, `orgs`, `projects`, `secret_protection`, `security_advisories`, `copilot`, and more. Remote-only: `copilot_spaces`, `github_support_docs_search`.

**For Copilot cloud agent.**
- Path: repo **Settings > Copilot > MCP servers** ("MCP configuration" JSON). It applies to cloud agent, automations and Copilot code review.
- Format: `{"mcpServers":{"name":{"type":"local|stdio|http|sse","command"/"args"/"env" or "url"/"headers","tools":[...]}}}`.
- Secrets must be **Agents** secrets/variables named with the **`COPILOT_MCP_`** prefix.
- Copilot uses the tools **autonomously, without asking**, so allowlist read-only tools.
- **GitHub MCP and Playwright MCP are on by default.** The GitHub one uses a read-only token scoped to the current repo. To widen it, supply a fine-grained PAT or GitHub App and toolsets via `X-MCP-Toolsets`.
- Azure MCP example: `@azure/mcp server start`, after running `azd cloud-agent config`.

**Policy.**
- **"MCP servers in Copilot"** (org and enterprise Copilot policies; enterprise under AI controls > MCP) is **disabled by default**. It applies to Copilot Business and Enterprise seats.
- Enterprise allowlists: `managed-settings.json` (GA) or a custom MCP registry (public preview; "Registry only" also blocks connectors).
- `allowedMcpServers` / `deniedMcpServers` don't apply to MCP servers defined in custom agent profiles.

**Likely exam facts.**
1. Remote URL plus `/readonly`, or the `X-MCP-Readonly` header.
2. Lockdown mode filters content from non-push users and is not a security boundary.
3. Cloud agent MCP secrets need the `COPILOT_MCP_` prefix.
4. The built-in GitHub MCP for the cloud agent is read-only and repo-scoped by default.
5. The org policy "MCP servers in Copilot" is off by default.

**Sources.**
- https://github.com/github/github-mcp-server
- https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md
- https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp
- https://docs.github.com/en/copilot/concepts/mcp-management
- https://docs.github.com/en/copilot/how-tos/administer-copilot/manage-mcp-usage/configure-enterprise-allowlist

---

## 6. Copilot cloud agent (formerly coding agent) and repository governance

**Status.** Coding agent was GA on 25 Sep 2025. Renamed **Copilot cloud agent** by Mar–Apr 2026. In Oct 2026 the "connected Copilot cloud experience" added **cloud sandboxes**: sessions that can span repos, alongside GitHub Actions-based sessions.

**Enable.**
- Org path: Settings > Copilot > **Cloud**. Policy **"Copilot in the cloud"**, plus Repository access (All / Selected).
- On by default for Copilot Business and Enterprise seat holders, subject to enterprise policy (which the org can't override).
- "Allow automations" is on by default.
- Anyone with Copilot access **and write permission** can delegate.

**Built-in protections (Risks and mitigations page).**
- Only users with **write access** can trigger it. Without write access, a session is read-only.
- It pushes only to a new **`copilot/` branch**, or to the existing PR branch when invoked on a PR. It cannot run `git push` directly. It opens **draft PRs**, and a human must review and merge.
- **The person who asked Copilot to create the PR can't approve it.** This keeps "Required approvals" and branch protection meaningful.
- **Actions workflows on its PRs don't run until a write-access user clicks "Approve and run workflows".** You can optionally let them run automatically.
- Commits are authored by Copilot, with the requester as co-author, and are signed. Each commit links to the session log.
- Hidden characters, such as HTML comments in issues, are filtered out.
- Security checks run by default (CodeQL, advisory-database dependency check, secret scanning), plus a Copilot code review second opinion.
- A ruleset or branch protection rule can block Copilot from creating or updating PRs. It works one branch and one PR per task.

**`copilot-setup-steps.yml`.**
- Path: `.github/workflows/copilot-setup-steps.yml`. It must be **on the default branch**.
- It needs a single job named **`copilot-setup-steps`**.
- Only `steps`, `permissions`, `runs-on`, `services`, `snapshot` and `timeout-minutes` (max **59**) take effect.
- Runners: Ubuntu x64 by default. Larger runners and ARC self-hosted runners work. Windows works only with self-hosted runners or larger runners with Azure private networking.
- It doesn't affect cloud-sandbox sessions.

**Firewall.**
- On by default, with a recommended allowlist (OS and language package registries, container registries, CAs, Playwright browser hosts).
- Org: Settings > Copilot > **Internet access**. Options are Enabled / Disabled / Let repositories decide, plus "Allow repository custom rules".
- Repo: Settings > Copilot > Internet access. You can add domains (subdomains included) or URL prefixes.
- It covers only processes started through the agent's Bash tool, and in sandboxes the built-in Playwright MCP. It does **not** cover other MCP servers or setup steps.
- It must be disabled for self-hosted runners.

**Automatic Copilot code review.**
- Ruleset branch rule **"Automatically request Copilot code review"** at repo, org (Settings > Repository > Rulesets) or enterprise level.
- Sub-options: **Review new pushes** and **Review draft pull requests**.
- There is also a personal setting. Copilot posts one review even if several sources apply.
- Reviews consume AI Credits plus Actions minutes.

**Customization files.**
- `.github/copilot-instructions.md`: repo-wide instructions.
- `.github/instructions/NAME.instructions.md`: path-specific. Frontmatter `applyTo: "glob"`, plus optional `excludeAgent: "code-review"` or `"cloud-agent"`. On github.com, path-specific instructions are supported only by the cloud agent and code review.
- `AGENTS.md`: anywhere; **the nearest one in the tree wins**. Alternatively a single root `CLAUDE.md` or `GEMINI.md`.
- Priority: personal > repository > organization. All relevant sets are still sent.
- **Custom agents**: `.github/agents/NAME.agent.md`. Frontmatter: `description` (required), `name`, `tools` (aliases `execute`, `read`, `edit`, `search`, `agent`, `web`), `model`, `target` (`vscode` / `github-copilot`), `mcp-servers`, `disable-model-invocation`, `user-invocable`. `infer` is retired. The prompt can be at most 30,000 chars. Org and enterprise agents can also exist; the lowest level wins (repo > org > enterprise).
- **Agent skills**: `.github/skills/<skill>/SKILL.md`. Frontmatter `name` and `description` are required. Other files in the folder are auto-included. Personal skills live in `~/.copilot/skills/`; the CLI also reads `.agents/skills/` and `.claude/skills/`. Avoid pre-approving shell in `allowed-tools`.

**Billing.** AI Credits since 1 Jun 2026: Business includes $19/month, Enterprise $39/month. Actions minutes are also consumed.

**Likely exam facts.**
1. It pushes only to `copilot/*` branches and opens draft PRs that need human merge.
2. The requester cannot approve the agent's PR. Workflows need "Approve and run workflows".
3. The setup job must be named `copilot-setup-steps`, live on the default branch, with timeout ≤ 59.
4. The firewall doesn't cover MCP servers. Disable it for self-hosted runners.
5. `applyTo` for path instructions. `.agent.md` for custom agents. `SKILL.md` for skills. Nearest `AGENTS.md` wins.

**Sources.**
- https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/risks-and-mitigations
- https://docs.github.com/en/copilot/how-tos/administer-copilot/manage-for-organization/add-copilot-cloud-agent
- https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-environment
- https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-firewall
- https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables
- https://docs.github.com/en/copilot/how-tos/use-copilot-agents/request-a-code-review/configure-automatic-review
- https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
- https://docs.github.com/en/copilot/reference/custom-agents-configuration
- https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills
- https://github.blog/changelog/2026-03-31-research-plan-and-code-with-copilot-cloud-agent
- https://github.blog/news-insights/company-news/github-copilot-is-moving-to-usage-based-billing/

---

## 7. Agent logs, audit and usage metrics

**Session logs.**
- Each session has a log and overview showing reasoning, tools used, tests and linters run, token usage and duration.
- Where to find them:
  - the **agents panel** (available on any GitHub page; "View all" opens the agents tab)
  - the repo's **Agents tab** ("All sessions")
  - the Copilot home page
  - Copilot CLI (Sessions tab or `/resume`)
- **Stop session** ends the Actions run but keeps pushed commits.
- Sharing: cloud-agent sessions are **shared by default** (visible to anyone with repo access). Local sessions (CLI, VS Code, JetBrains, Copilot app) are unshared by default. **CONFLICT:** an enterprise doc says cloud-sandbox sessions are unshared by default.
- Cloud sessions can be archived but not deleted. Session-log retention is **UNCONFIRMED** (not stated).
- The enterprise Agents page shows sessions from the last **24 hours**. The agent control plane (enterprise AI controls) was GA on 26 Feb 2026.

**Audit log.**
- Filter **`actor:Copilot`** to see agent activity for the last **180 days**. Stream to a SIEM for longer retention.
- Fields:
  - `actor_is_agent` (true)
  - `agent_session_id` (links the event to its session)
  - `user` (who started it)
  - `action`, for example `pull_request.create`
- Audit records are actions, not transcripts. The reasoning is in session logs.

**Usage metrics.**
- **Copilot usage metrics dashboards and APIs: GA on 27 Feb 2026.** They cover enterprise, org and user reports (1-day and 28-day) and NDJSON exports.
- Repo-level metrics for coding agent and code review: GA on 17 Jul 2026.
- Additions: cloud-agent fields such as `used_copilot_cloud_agent` (Apr 2026), `totals_by_3rd_party_agent` for Claude and Codex (Aug 2026), VS Code Agents metrics (Sep 2026), CLI customizations (Sep 2026).
- Access: enterprise owner, billing manager, org owner, or a custom role with "View Copilot metrics". The usage metrics policy must be enabled.

**VS Code logs.**
- **Agent Debug Logs** panel (chat "..." menu > Show Agent Debug Logs, or *Developer: Open Agent Debug Logs*). It has Logs, Summary (tokens, tool calls, errors) and Agent flow chart views.
- **Chat Debug view** shows the raw prompts and responses.
- Output channels "GitHub Copilot" / "GitHub Copilot Chat"; set the log level to Trace to diagnose.
- *GitHub Copilot: Chat Diagnostics* checks the network.
- `/troubleshoot` in chat.
- Capture isn't retroactive: enable `chat.agentHost.agentDebugLog.enabled` first.

**Likely exam facts.**
1. Use `actor:Copilot` with 180-day retention, then stream for longer.
2. `agent_session_id` ties audit events to session logs.
3. Metrics need the policy enabled plus the right role.
4. Session logs are on the repo's Agents tab. Stop session keeps commits.

**Sources.**
- https://docs.github.com/en/copilot/reference/agentic-audit-log-events
- https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents
- https://docs.github.com/en/copilot/concepts/enterprise/agent-management
- https://github.blog/changelog/2026-02-27-copilot-metrics-is-now-generally-available/
- https://github.blog/changelog/2026-07-17-repository-level-github-copilot-usage-metrics-generally-available/
- https://github.blog/changelog/2026-08-07-copilot-usage-metrics-api-adds-agent-app-activity/
- https://code.visualstudio.com/docs/copilot/chat/chat-debug-view
- https://code.visualstudio.com/docs/copilot/troubleshooting

---

## 8. Migrating Azure DevOps repos to GitHub (GitHub Enterprise Importer)

**Tool.**
- Install: `gh extension install github/gh-ado2gh`.
- Env vars: `GH_PAT` (destination) and `ADO_PAT` (source).
- Commands (from the gh-gei repo): `migrate-repo`, `generate-script`, `wait-for-migration`, `download-logs`, `abort-migration`, `grant-migrator-role` / `revoke-migrator-role`, `inventory-report`, `lock-ado-repo`, `disable-ado-repo`, `rewire-pipeline`, `integrate-boards`, `share-service-connection`, `test-pipelines`, `configure-autolink`, `create-team`, `add-team-to-repo`, `generate-mannequin-csv`, `reclaim-mannequin`. Exact CLI spellings of some commands are inferred from source folder names; check `gh ado2gh --help`.
- `gh ado2gh generate-script --ado-org SRC --github-org DEST --output FILE`. Add `--all` for pipeline rewiring, team creation and Boards integration. `--download-migration-logs` and `--target-api-url` (for GHE.com) are also available.
- `gh ado2gh migrate-repo --ado-org --ado-team-project --ado-repo --github-org --github-repo`. Visibility is set with `--target-repo-visibility`.
- Recommended sequence: trial migration into a `-sandbox` org first. There are no delta migrations, so freeze work during cutover.

**Migrated:**
- Git source and history
- pull requests (with user history, work-item links and attachments)
- branch policies, except user-scoped and cross-repo policies

**Not migrated:**
- pipelines (rewire them to the GitHub repo, or contact GitHub for an Actions migration)
- Boards / work items (integrate them instead)
- Git LFS objects (push them afterwards)
- wikis, packages and service hooks are not listed as migrated

**Limits:**
- 2 GiB per commit and per push
- refs ≤ 255 bytes
- 40 GiB repo source limit (preview)
- 400 MiB per file during migration, 100 MiB after
- org rulesets can make migrations fail

**Tokens.**
- ADO PAT: **Work Items (Read), Code (Read), Identity (Read)**. Add Build (Read) to rewire pipelines. **Full access** is needed for `inventory-report` and `integrate-boards`.
- GitHub PAT **(classic only; fine-grained not supported)**:
  - Org owner: `repo`, `workflow`, `admin:org`.
  - Migrator role: `repo`, `workflow`, `read:org`.
  - Granting the migrator role needs `admin:org`.
- GEI fails if the org restricts classic PATs.
- Mannequins (placeholder users) are reclaimed afterwards.

**New: Enterprise Live Migrations (ELM)** for Azure DevOps keeps repos usable during migration (near-zero downtime). It is in **public preview** and supports **GHE.com targets only, not GitHub.com**. ELM tools are also exposed in the remote Azure DevOps MCP server (`elm` toolset).

**Likely exam facts.**
1. ado2gh only takes a classic GitHub PAT. The ADO PAT needs Code, Work Items and Identity read scopes.
2. Pipelines and Boards are not migrated; you rewire and integrate them.
3. No delta migrations; LFS is not migrated.
4. `generate-script --all` adds rewire, teams and boards.

**Sources.**
- https://docs.github.com/en/migrations/using-github-enterprise-importer/migrating-from-azure-devops-to-github-enterprise-cloud/about-migrations-from-azure-devops-to-github-enterprise-cloud
- https://docs.github.com/en/migrations/using-github-enterprise-importer/migrating-from-azure-devops-to-github-enterprise-cloud/migrating-repositories-from-azure-devops-to-github-enterprise-cloud
- https://docs.github.com/en/migrations/using-github-enterprise-importer/migrating-from-azure-devops-to-github-enterprise-cloud/managing-access-for-a-migration-from-azure-devops
- https://docs.github.com/en/migrations/ado/overview-of-a-migration-from-azure-devops-to-github-enterprise-cloud
- https://github.com/github/gh-gei

---

## 9. Microsoft Defender for Cloud: DevOps security

**Status.** The DevOps connectors for Azure DevOps, GitHub and GitLab are **GA**. **Agentless code scanning is still Preview** (support page, 19 Sep 2026). The MSDO CLI is in maintenance mode, and the Defender for Cloud CLI is the forward path. No retirement date was found for the MSDO extension or action.

**What it shows.** The DevOps security console: DevOps inventory; scan findings (code, secrets, dependencies, IaC) by severity; DevOps environment posture recommendations; Advanced Security coverage; and PR-annotation status.
- Supported: Azure DevOps Services, **GitHub Enterprise Cloud** (not data-residency instances) and GitLab SaaS.
- Regions: East US, Central US, West Europe, North Europe, Sweden Central, UK South, Canada Central, Australia East, East Asia. Commercial cloud only.

**Connect Azure DevOps.**
- Steps: Defender for Cloud > **Environment settings > Add environment > Azure DevOps** > name, subscription, RG, region > Authorize (OAuth) > pick all existing, or all existing and future, orgs > Create.
- Required:
  - **Contributor** (or Security Admin) on the subscription
  - **Project Collection Administrator** plus a **Basic** access level in ADO (Stakeholder isn't enough)
  - **"Third-party application access via OAuth" = On** in the ADO org
- The connector is the resource type `Microsoft.Security/securityConnectors`.
- Resources can take up to **8 h** to appear.
- It auto-installs the Defender for DevOps Container Mapping extension.
- Use a dedicated service account, because actions are attributed to the authorizing identity.
- GitHub needs **Organization Owner** (GitHub App install). GitLab needs Group Owner.
- **Security Reader** is enough to view findings.

**Cost.**
- **Foundational CSPM (free)**: inventory, DevOps misconfiguration recommendations, and code/IaC/secret/dependency findings. These need agentless scanning, MSDO, or GHAS / GHAS for ADO.
- **Defender CSPM (paid)**: PR annotations, code-to-cloud mapping (containers and IaC), attack path analysis, cloud security explorer and SBOM query.
- ADO repos are onboarded at no extra cost.

**Likely exam facts.**
1. Required ADO prerequisites: PCA + Basic + OAuth third-party access On.
2. PR annotations and code-to-cloud mapping need Defender CSPM.
3. Exposed-secret findings come from GHAS (or GHAS for Azure DevOps).
4. Agentless code scanning (preview) scans the default branch daily and needs no pipeline change.

**Sources.**
- https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-devops-introduction (16 Sep 2026)
- https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops (17 Jun 2026)
- https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support (19 Sep 2026)
- https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-cli-overview

---

## 10. Azure DevOps Managed DevOps Pools

**Status.** **GA** (GA since Nov 2024 per earlier announcements; the Learn overview has a "What's new for GA" section, updated 1 Dec 2026). It "isn't retiring" despite the Dev Box and Azure Deployment Environments retirement. Resource provider: `Microsoft.DevOpsInfrastructure`.

**What it is.** A fully managed evolution of VMSS agent pools. Agent VMs run in a **Microsoft-owned subscription**, not yours. Features:
- Azure Pipelines images (the same as Microsoft-hosted), Marketplace images, or Azure Compute Gallery images
- multiple images per pool (aliases)
- stateless or stateful agents (state kept up to 7 days)
- standby agents on schedules or automatic
- VNet injection or isolated network
- Key Vault certificates via managed identity, and proxy support
- jobs up to **2 days**
- thousands of agents
- one pool usable across multiple ADO orgs
- data disks

**vs VMSS agents.**

| | Managed DevOps Pools | VMSS agents |
|---|---|---|
| Where VMs run | Microsoft subscription | Your subscription |
| Scale-out | In increments of 1 | In % of max size |
| Pool size | Thousands | Hundreds |
| Images | Multiple per pool | Single image |
| Quota | Dedicated | Shared compute quota |
| Orgs | Multiple orgs | Single org |
| VMSS extension scripts | Not supported | Supported |
| Availability zones | Not supported | Supported |
| Pricing | Parallel jobs + Azure resources | The same |

VM Reservations can't be used with Managed DevOps Pools. Microsoft recommends Managed DevOps Pools for new auto-scaling self-hosted pools.

**Likely exam facts.** Pick MDP for new scalable self-hosted pools. VMs run in a Microsoft subscription. You still need self-hosted parallel jobs. Standby schedules reduce queue time. Stateful pools speed builds through cache.

**Sources.**
- https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview (1 Dec 2026)
- https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/migrate-from-scale-set-agents (1 Dec 2026)

---

## 11. Git worktree and parallel agents

**Basics.**
- `git worktree add <path> [<commit-ish>]` with `-b <new-branch>` or `--detach`, plus `list`, `remove` (clean trees only, unless `--force`), `prune`, `lock` / `unlock`, `move` and `repair`.
- Linked worktrees **share the object store and `refs/`** but have their own `HEAD`, index and working files.
- The linked worktree's `.git` is a *file* pointing to `$GIT_DIR/worktrees/<name>`.
- **A branch can be checked out in only one worktree at a time.** `add` refuses unless you use `--force`.
- Example: `git worktree add -b emergency-fix ../temp main` … `git worktree remove ../temp`.

**Why it matters for agents.** Several agents can each work on their own branch and folder against one clone, with no clobbered edits and no duplicate clones. Each result merges back through a normal PR.
- VS Code background / Copilot CLI agents can run in a dedicated worktree (since 1.107, Nov 2025). In 1.109 they commit to the worktree each turn, and an option copies git-ignored files such as `.env` into new worktrees.
- The VS Code **Agents window** offers "New Worktree" per session. From 1.130, Claude and Codex sessions also run in worktrees.
- Caveats from VS Code docs: worktrees isolate files only. Ports, databases and external services are still shared, and **a worktree is not a security boundary**.
- Copilot cloud agent gets isolation differently, through its own ephemeral runner or sandbox and a `copilot/` branch.

**Likely exam facts.**
1. Worktrees give a separate working dir and branch per agent while sharing one repo.
2. A branch can't be checked out in two worktrees.
3. Clean up with `git worktree remove` or `prune`.
4. Worktrees isolate files, not runtime resources or permissions.

**Sources.**
- https://git-scm.com/docs/git-worktree
- https://code.visualstudio.com/docs/agents/guides/parallel-agent-tasks
- https://code.visualstudio.com/updates/v1_107
- https://code.visualstudio.com/updates/v1_109
- https://code.visualstudio.com/docs/agents/run/agents-window

---

## Open items / conflicts to watch
- SRE Agent regions: the FAQ (Jun 2026) list may be stale. Confirm in the portal.
- Azure DevOps remote MCP: GA blog (Aug) vs Learn (Dec) disagree on Claude Code and Cursor support. Learn is newer.
- Observability Agent: GA (Jun 2026) for the core, but issues, autonomous operations and the agent resource are still preview. Billing units AAC (Observability) vs AAU (SRE Agent).
- gh-aw GA changelog URL is dated 10-27 vs 10-28. The docs.github.com page carries no status label.
- Copilot session sharing defaults differ between the cloud agent and cloud-sandbox docs.
- Session-log retention for Copilot cloud agent is not documented.
- Exact `--authentication` values for the local Azure DevOps MCP beyond `azcli` were not confirmed.
