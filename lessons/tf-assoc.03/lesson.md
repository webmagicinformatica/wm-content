# HCP Terraform for the exam: integrations, run triggers, health and dynamic credentials

A platform team runs dozens of HCP Terraform workspaces. The network workspace publishes subnet IDs, the application workspaces need them, nobody wants cloud keys stored anywhere, and the security team wants to know the moment someone changes a firewall by hand. Every one of those needs has an HCP Terraform feature behind it, and objective 8 of the exam expects you to know which is which. This page reviews the features beyond organizations, workspaces and the basic workflows.

## Connecting the CLI: login and the cloud block

`terraform login` opens a browser page where you create an API token, then stores it in `~/.terraform.d/credentials.tfrc.json`. With that token, the CLI can talk to HCP Terraform. (`terraform logout` removes it.)

A configuration connects to HCP Terraform with the **`cloud` block** inside the `terraform` block:

```hcl
terraform {
  cloud {
    organization = "my-org"

    workspaces {
      name = "network-prod"
    }
  }
}
```

Instead of `name`, `workspaces` can select several workspaces by `tags`, and an optional `project` sets the project for new workspaces. When you run `terraform init` in a directory that already has local state, Terraform offers to **migrate** that state into the workspace. The older `remote` backend still exists, but the `cloud` block is the recommended way.

## Execution modes

Each workspace has an execution mode:

| Mode | Where plan and apply run | What HCP Terraform stores |
|---|---|---|
| **Remote** (default) | on HCP Terraform's infrastructure; variables come from the workspace | state, runs, logs |
| **Local** | on your machine; workspace variables are not used | state only |
| **Agent** | on HCP Terraform agents you run in your own network | state, runs, logs |

In remote mode, `terraform plan` in your terminal streams the output of a run that happens remotely. A plan started from the CLI is **speculative**: it shows the changes but can never be applied.

## Sharing outputs and chaining workspaces

Workspaces often depend on each other. Two features connect them:

- **Remote state sharing**: a workspace setting decides which other workspaces may read its state with `terraform_remote_state`. The `tfe_outputs` data source (from the `tfe` provider, which keeps sensitive outputs sensitive) reads outputs too, but the sharing setting doesn't apply to it: what it can read depends on the permissions of the token it uses. Share narrowly: reading state can expose everything in it.
- **Run triggers**: a workspace can name source workspaces. When a source workspace finishes an apply, HCP Terraform queues a run in the downstream workspace, so the application picks up new subnet IDs without anyone clicking.

## VCS-driven runs and speculative plans

A VCS-driven workspace is connected to a repository branch. A **pull request** gets a **speculative plan**, posted as a check on the pull request, so reviewers see the effect before merging. A merge to the tracked branch starts a normal run that can be applied, automatically or after confirmation, depending on the workspace's apply method.

## Dynamic provider credentials

Storing long-lived cloud keys as workspace variables is a risk. **Dynamic provider credentials** use **workload identity**: each run gets a signed token (OIDC) that the cloud or Vault trusts, and exchanges it for short-lived credentials that expire after the run. You configure a trust relationship in the cloud once and set a few environment variables on the workspace or a variable set. AWS, Azure, Google Cloud, Kubernetes and Vault are supported.

## Health, Explorer and change requests

- **Health assessments** run in the background on a schedule: **drift detection** runs refresh-only plans and reports objects changed outside Terraform; **continuous validation** re-checks `check` blocks and postconditions, so an expiring certificate shows up without a code change.
- **Explorer** gives an organization-wide view of workspaces, modules, providers and Terraform versions in use.
- **Change requests** let an administrator ask a workspace's owners for a change, such as a version upgrade, and track it.

## Governance terms to know

- **Policy sets** of **Sentinel** or **OPA** policies run between plan and apply. Sentinel enforcement levels are **advisory** (warn), **soft mandatory** (can be overridden by someone with permission) and **hard mandatory** (must pass). OPA policies are advisory or mandatory.
- **Run tasks** call external tools, such as a security scanner, at set stages of a run.
- The **private registry** shares approved modules and providers inside the organization.
- **Teams** get permissions on projects and workspaces.

Some of these features are only on paid plans; HCP Terraform's Free plan covers up to 500 managed resources. Check the current pricing page rather than memorising tiers: the exam asks what features do, not what they cost.

## Worked example: the platform team's day

The network workspace has remote state sharing set to the app workspaces only. The app workspaces read subnet IDs through `tfe_outputs` and list the network workspace as a run-trigger source. Every workspace in the project uses a variable set with dynamic credentials for the cloud, so no keys are stored. Drift detection flags a firewall rule changed by hand, and a hard mandatory policy blocks any plan that opens SSH to the internet.

## Try it

1. Sign in to HCP Terraform and open a workspace's **Settings > General** page: find the **Execution Mode** and **Remote state sharing** options.
2. Open **Settings > Run Triggers** and read how source workspaces are chosen.
3. Change nothing, or set any value back as it was. Nothing to clean up.

## Exam tips

- `terraform login` stores a token; the `cloud` block names the organization and workspaces; `terraform init` migrates existing state.
- A speculative plan, from a pull request or the CLI, can never be applied.
- Run triggers chain workspaces; `terraform_remote_state` reads another workspace's outputs if remote state sharing allows it; `tfe_outputs` depends on the token's permissions instead.
- Dynamic provider credentials replace stored cloud keys with short-lived ones per run.
- Hard mandatory policies can't be overridden; soft mandatory can, by someone with permission.

## Key terms

- **Cloud block**: the `terraform` sub-block that connects a configuration to HCP Terraform.
- **Speculative plan**: a plan-only run that shows changes and can't be applied.
- **Run trigger**: a link that queues a run in one workspace after another workspace applies.
- **Workload identity**: a signed token that proves which workspace and run is asking for credentials.
- **Health assessment**: background drift detection and continuous validation of a workspace.
