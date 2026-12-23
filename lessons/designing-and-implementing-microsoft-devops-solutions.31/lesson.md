# Final review: security and instrumentation

Security and compliance (15–20%) and instrumentation (15–20%) together make up a large part of AZ-401, and the instrumentation domain is where most of the new AI agent content sits. Questions here are rarely about definitions. They describe a team, a constraint and a mistake waiting to happen, and ask which choice is safe. This review lists the key decisions, then the traps that catch people.

## Identity and access

| Scenario | Choose |
|---|---|
| An Azure-hosted app or agent needs Azure access | **Managed identity**: system-assigned (tied to one resource) or user-assigned (shared, survives the resource) |
| A pipeline deploys to Azure | Service connection with **workload identity federation**; in GitHub Actions, OIDC with `azure/login` and `id-token: write` |
| An integration needs GitHub access | A **GitHub App**: fine-grained permissions, short-lived installation tokens, no seat |
| A workflow calls the GitHub API in its own repository | `GITHUB_TOKEN`, scoped with a `permissions:` block; it expires when the job ends |
| A person scripts against Azure DevOps | A scoped, expiring **PAT**; prefer Microsoft Entra tokens for automation |
| Someone only needs boards and work items | **Stakeholder** access (free) |

Azure DevOps permissions are Allow, Deny or Not set. Not set is an implicit deny, and an explicit **Deny wins over Allow**. Use Microsoft Entra groups inside Azure DevOps groups rather than per-user grants.

## Secrets

| Scenario | Choose |
|---|---|
| Central store for secrets, keys and certificates | **Azure Key Vault**, with Azure RBAC (Key Vault Secrets User for readers) |
| Key Vault secrets in Azure Pipelines | A variable group linked to Key Vault, or the `AzureKeyVault@2` task |
| A certificate or keystore file in a pipeline | **Secure files** with `DownloadSecureFile@1` |
| Production-only secrets in GitHub Actions | **Environment secrets** on an environment with required reviewers |
| A secret in a script | Map it explicitly with `env:`; never echo it |

Leak prevention: secrets aren't passed to fork pull request builds by default; never check out untrusted code in `pull_request_target`; pass untrusted input such as issue titles through environment variables; keep `.env` files out of artifacts.

## Scanning

| Scenario | Choose |
|---|---|
| Block a secret before it reaches the repository | **Push protection** (GitHub Secret Protection, or its Azure DevOps version) |
| Vulnerable dependencies | **Dependabot** alerts and security updates on GitHub; the dependency scanning task in Azure DevOps |
| Find vulnerabilities in your code | **CodeQL** code scanning; on Azure DevOps, the CodeQL init and analyze tasks |
| One view across Azure DevOps and GitHub | **Microsoft Defender for Cloud DevOps security** connectors; foundational CSPM is free, Defender CSPM adds pull request annotations and code-to-cloud mapping |

## Monitoring

- **Azure DevOps audit streaming** to Log Analytics; **GitHub audit log streaming** to Azure Event Hubs or Azure Blob Storage.
- **Application Insights**, workspace-based, instrumented with the Azure Monitor OpenTelemetry Distro and a connection string.
- **Alerts**: metric and log alerts with action groups; the Azure Monitor alerts check on an environment.
- **Analysis**: percentiles (p95) rather than averages, `operation_Id` for distributed traces, KQL you can read, and natural-language queries you check before trusting.

## AI agents

| Topic | Remember |
|---|---|
| **Azure SRE Agent** roles | Reader, Standard User, Author, Administrator; only an Administrator approves; Azure Contributor doesn't replace them |
| Run modes | Review: it proposes, an Administrator approves Azure write actions. Autonomous: it acts, then reports |
| Billing | Azure Agent Units: always-on until the agent is deleted, plus token-based active flow with a monthly limit |
| **Azure Copilot Observability Agent** | Chat and deep investigations; saved as **Azure Monitor issues** in an Azure Monitor workspace; billed in Azure Agent Credits |
| Copilot agent logs | Session logs from the pull request or Agents tab; audit log `actor:Copilot` for 180 days; `agent_session_id` links the two |

People approve changes: agents investigate, propose and draft, but production changes and merges still need a person.

## The traps

| Wrong assumption | Correct |
|---|---|
| Allow on a group beats Deny on another group | Explicit **Deny** wins |
| Masked secrets are safe in logs | **Masking** misses transformed values; never print secrets |
| Copilot code review counts as an approval | It's a **comment review**; required approvals need a person |
| The requester can approve the cloud agent's pull request | The **requester can't approve** it; a second person must |
| The Observability Agent will restart the app | It **never remediates**; Azure SRE Agent acts |
| Stopping Azure SRE Agent stops its billing | Only **deleting** it stops the always-on charge |

## Worked example

*"An agent investigates production alerts and must not change resources until an on-call lead agrees. Its findings must be kept as a record the team can see."*

- "must not change resources until someone agrees" points to Azure SRE Agent in **Review** mode, with the lead as **SRE Agent Administrator**.
- "kept as a record" in Azure Monitor points to an **Azure Monitor issue**; in Azure SRE Agent, the incident thread and a linked GitHub issue or work item serve the same purpose.
- Eliminate: Autonomous mode (acts first), or the Observability Agent alone if the scenario also needs the change to be made.

## Try it

1. Cover the right-hand column of the traps table and explain each correction aloud.
2. For each AI agent row, write one scenario question of your own.
3. Add any row you got wrong to your gap list for the mock tests.
4. Clean up: nothing to clean up.

## Exam tips

- Look for "without storing secrets", "least privilege" and "short-lived": they point to federation, managed identities and GitHub Apps.
- Masking, code review comments and AI summaries are never the control; checks, approvals and policies are.
- Know which agent acts (Azure SRE Agent) and which only informs (Observability Agent).
- Know the billing units apart: Azure Agent Units versus Azure Agent Credits.
- `actor:Copilot` plus `agent_session_id` is the audit trail for agent work.

## Key terms

- **Explicit Deny**: a Deny permission that overrides Allow.
- **Push protection**: blocking a push that contains a known secret type.
- **Run mode**: Review or Autonomous for Azure SRE Agent.
- **Azure Monitor issue**: the saved record of an Observability Agent investigation.
