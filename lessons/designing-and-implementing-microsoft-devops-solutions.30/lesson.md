# Final review: processes, source control and pipelines

A few days before the exam, more detail won't help much. What helps is knowing the decisions: given a scenario, which feature is the expected answer, and which words in the question point to it. This review covers the first three AZ-401 domains: processes and communications (15–20%), source control (10–15%) and build and release pipelines (35–40%, the largest).

## Processes and communications

| Scenario | Choose |
|---|---|
| Custom fields or states in Azure Boards | An **inherited process**; system processes can't be edited |
| Work item types | Basic: Epic, Issue, Task. Agile: User Story, Bug. Scrum: Product Backlog Item, Impediment. CMMI adds Requirement, Change Request, Risk, Review |
| Link GitHub commits to Azure Boards | The Azure Boards app for GitHub, then `AB#123`; `Fixes AB#123` closes it when the pull request merges to the default branch |
| Tell people about an event | **Notifications** (subscriptions) |
| Send an event to another system | **Service hooks** in Azure DevOps, **webhooks** in GitHub |
| Measure delivery | **DORA**: deployment frequency, lead time for changes, change failure rate, failed deployment recovery time |
| Measure flow | Lead time and cycle time widgets, cumulative flow diagram |
| Diagrams in docs | **Mermaid**: `::: mermaid` in Azure DevOps wikis, a mermaid code block on GitHub |
| Rules for agents | `.github/copilot-instructions.md`, path-specific `.instructions.md` with `applyTo`; the nearest `AGENTS.md` wins |
| Custom agents and skills | `.github/agents/NAME.agent.md`; `.github/skills/<skill>/SKILL.md` |
| Give an agent Azure DevOps or GitHub tools | The Azure DevOps or GitHub **MCP server**, narrowed with toolsets and read-only mode |

## Source control

| Scenario | Choose |
|---|---|
| Small team, frequent releases | GitHub flow or trunk-based development with short-lived branches and feature flags |
| Several supported versions | Release branches such as `release/1.4`, with fixes cherry-picked |
| A second branch, or an agent, working in parallel | `git worktree add`; one branch per worktree, and a worktree isn't a security boundary |
| Protect `main` in Azure Repos | **Branch policies**: reviewers, linked work items, build validation, comment resolution, merge types |
| Protect branches in GitHub | **Rulesets** (layered, evaluate mode, bypass lists) or branch protection rules |
| Copilot cloud agent's pull requests | It pushes only to `copilot/` branches and opens drafts; the requester can't approve; workflows wait for **Approve and run workflows** |
| Checks before commit | Client hooks can be skipped with `--no-verify`, so enforce the same checks on the server |
| Undo a pushed commit | `git revert`, not a reset of shared history |
| A secret was pushed | Revoke and rotate first; clean history with `git filter-repo` only if needed |
| Move repositories to GitHub | GitHub Enterprise Importer with `gh ado2gh`; work items, pipelines and wikis don't move |

## Build and release pipelines

| Scenario | Choose |
|---|---|
| Platform | Azure Pipelines for existing Azure DevOps investment, environments and checks; GitHub Actions when code and teams live on GitHub |
| Agents and runners | Hosted for no maintenance; self-hosted for private networks or special tools; **Managed DevOps Pools** for new auto-scaling pools |
| Triggers | `trigger` (CI), `pr` (GitHub; Azure Repos uses build validation), `schedules` (cron in UTC), pipeline resources |
| Variables | `$(var)` at runtime, `${{ }}` at compile time, `$[ ]` for conditions |
| Reuse and control | Templates; `extends` with a **required template** check |
| Production gate | **Environments** with approvals and checks; GitHub environments with required reviewers |
| AI agents in CI | **GitHub Agentic Workflows**: Markdown compiled to `.lock.yml`, read-only by default, writes through safe outputs |
| Packages | Azure Artifacts upstream sources; views `@Local`, `@Prerelease`, `@Release` |
| Strategy | **Canary** for a traffic share, **blue-green** for a fast switch back, **rings** for user groups, **feature flags** to separate deploy from release |
| Order and hotfixes | Database, then API, then front end; hotfix upstream first (fix `main` by pull request, then cherry-pick into the release branch) and ship through a short but gated pipeline |
| IaC and configuration | Bicep or Terraform with what-if or plan; App Configuration and Key Vault references |
| Pipeline health | Analytics for pass rate and flaky tests; retention policies and leases |

## Clue words

| Clue in the question | Likely answer |
|---|---|
| "without storing secrets" | Workload identity federation |
| "only tested packages" | Promote to the `@Release` view |
| "a share of traffic" | Canary |
| "enforce a template" | Required template check |
| "turn off without redeploying" | Feature flag |
| "require a linked work item" | Azure Repos branch policy |
| "work on two branches at once" | Git worktree |

## Worked example

*"Your pipelines deploy to Azure. Security requires that no client secrets are stored in Azure DevOps. Production deployments must use the approved deployment template."*

- "no client secrets are stored" points to a service connection with **workload identity federation**.
- "must use the approved template" points to `extends` plus a **required template** check on the production environment.
- Wrong options to eliminate: a secret variable (still a stored secret), a variable group linked to Key Vault (it moves the app's secrets into a vault, but doesn't change how the service connection signs in), or an approval check alone (a person can't verify the template).

## Try it

1. Cover the right-hand column of each table and say the answer out loud.
2. Mark every row you hesitated on; that is your gap list.
3. Revisit the topics on your gap list by name, such as environments and checks.
4. Clean up: nothing to clean up.

## Exam tips

- Pipelines are the largest domain at 35–40%; expect many YAML and deployment scenarios.
- Prefer built-in features and least effort: a check or policy over a custom script.
- Find the clue words first, then eliminate options that break a stated constraint.
- Notifications are for people; service hooks and webhooks are for systems.
- An agent's pull request still goes through people and branch rules.

## Key terms

- **Clue word**: a phrase in a question that points to one feature.
- **Inherited process**: an editable copy of a system process.
- **Required template check**: a check that only allows pipelines extending an approved template.
