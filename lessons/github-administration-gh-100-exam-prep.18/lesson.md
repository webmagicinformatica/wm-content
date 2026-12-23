# Rapid review: GitHub Actions administration, monitoring and cost

A question says a team's jobs reach a database in a private Azure network, the security team refuses to run self-hosted machines, and the bill for Actions minutes keeps growing. Three answers mention runners and one mentions caching. To pick the right one, you need the fact that separates each look-alike. This review collects those facts for Actions policies, sharing, runners, secrets, monitoring and cost.

## Actions policies

- **Allowed actions**: allow all actions, only actions in the enterprise or organization, or those plus actions created by GitHub, actions by verified creators and patterns you list (for example `docker/*`).
- **SHA pinning**: a policy can require every action to be pinned to a full-length commit SHA. A workflow that uses a tag or branch then fails.
- **Default `GITHUB_TOKEN` permissions**: read-only is the safer default. Keep "Allow GitHub Actions to create and approve pull requests" off unless you need it.
- **Fork pull requests**: public repositories can require approval before workflows run for first-time or all outside contributors. For private repositories you also choose whether fork workflows run at all, and whether they get write tokens or secrets.
- **Retention**: artifacts and logs are kept for 90 days by default, and you can shorten that (check the current documentation for the maximums).
- **Levels**: settings exist at enterprise, organization and repository level, and a setting enforced above cannot be loosened below.

## Sharing workflows

| Need | Feature |
|---|---|
| Let other repositories call a private action or reusable workflow | The repository's **Actions > General > Access** setting: not accessible, accessible from repositories in the organization, or in the enterprise |
| Give teams an approved starting point | Workflow templates in the organization's `.github` repository (`workflow-templates/`) |
| Force a check to pass before merging everywhere | An organization ruleset with "Require workflows to pass before merging" (plan-dependent) |
| Use github.com actions on GHES | GitHub Connect, or copy chosen actions with the `actions-sync` tool |

A reusable workflow runs as a job inside the caller. A workflow template is only copied when someone starts a new workflow, so later changes do not reach existing copies.

## Runners

| Need | Choice |
|---|---|
| Nothing special | Standard GitHub-hosted runners |
| More CPU, memory, GPU or Arm | Larger runners (paid per minute) |
| Firewalls must allow a fixed address | Larger runners with static public IP addresses |
| Reach private Azure resources without running machines | Azure private networking: GitHub-hosted larger runners get a network interface in your Azure virtual network |
| Full control of hardware and network | Self-hosted runners |

- **Ephemeral** runners (`--ephemeral`) take one job and are then removed, so nothing leaks from one job to the next.
- **Actions Runner Controller** (ARC) autoscales runner pods on Kubernetes with runner scale sets, installed with Helm.
- **Runner groups** decide which organizations, repositories and workflows can use which runners.
- Do not run self-hosted runners for public repositories: a fork pull request could run code on your machine.

## Secrets

- Actions secrets live at three levels: **organization** (all, private or selected repositories), **repository**, and **environment** (protected by required reviewers and branch rules).
- There are **no enterprise-level Actions secrets**. To share across organizations, use a vault or automation.
- When names clash: **environment beats repository, and repository beats organization**.
- Dependabot secrets and Codespaces secrets are separate stores.
- With OIDC (`permissions: id-token: write`), a workflow gets short-lived cloud credentials or fetches secrets from a vault such as HashiCorp Vault or Azure Key Vault, with no stored keys.

## Monitoring

- **Actions performance metrics** show job run time, queue time and failure rate by workflow, job and runner type. **Usage metrics** show minutes.
- A job stuck in the queue usually means no runner has the requested labels, the repository cannot use the runner group, the runners are offline, or autoscaling has reached its maximum.
- Self-hosted runner logs are in the `_diag` folder. Set `ACTIONS_RUNNER_DEBUG` and `ACTIONS_STEP_DEBUG` to `true` for debug logs.
- The audit log answers "who changed this workflow setting"; the billing usage report answers "where did the minutes go".

## Cost

- Licenses: remove dormant users, stale outside collaborators and pending invitations.
- GitHub Advanced Security products: count active committers before enabling them on more repositories.
- Actions: cache dependencies, cancel superseded runs with `concurrency`, choose the smallest runner that works, use path filters and shorten retention.
- Codespaces: a short idle timeout, a retention period and allowed machine types.
- Budgets and alerts, and cost centers to charge usage back to teams.

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

## Worked example

Back to the opening question. The jobs must reach a private Azure database and nobody wants to run machines, so the answer is GitHub-hosted runners with Azure private networking, placed in a runner group for the repositories that need it. For the growing bill, read the usage report by repository and runner type, add caching and a concurrency group, and set a budget with an alert.

## Try it

1. Cover the right column of the runners table and say which choice fits each need.
2. In your practice organization, open **Settings > Actions > General** and name each policy you set earlier.
3. Write down the secret precedence order and one reason each level exists.

## Exam tips

- Reaching private Azure resources with no self-hosted machines points to Azure private networking.
- There are no enterprise-level Actions secrets; organization secrets with selected repositories are the closest fit.
- A required check across many repositories points to a ruleset that requires a workflow, not a template.
- Long queue times point to labels, runner groups, offline runners or scaling limits.
- Concurrency with `cancel-in-progress` and caching are the usual answers for cutting Actions minutes.

## Key terms

- **SHA pinning**: referring to an action by a full commit SHA.
- **Larger runner**: a GitHub-hosted runner with more resources, billed per minute.
- **Azure private networking**: GitHub-hosted runners attached to your Azure virtual network.
- **Ephemeral runner**: a self-hosted runner that runs one job and is removed.
- **Runner group**: a set of runners with access rules.
- **Queue time**: how long a job waits before a runner picks it up.
