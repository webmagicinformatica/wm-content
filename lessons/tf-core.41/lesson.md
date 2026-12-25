# HCP Terraform: organizations, projects and workspaces

Running Terraform from laptops works for one person. A team needs more: shared state with locking, variables and secrets kept in one place, a record of every run, and control over who can change what. **HCP Terraform**, formerly Terraform Cloud, is HashiCorp's service that provides all of that. It runs Terraform for you, stores state, variables and run history, and organises everything into **organizations**, **projects** and **workspaces**. **Terraform Enterprise** is the self-hosted version of the same product, for companies that need to run it on their own infrastructure.

An organization is a company building, projects are floors, and workspaces are offices, each with its own filing cabinet: the state.

## Organizations

The **organization** is the top level. It holds the members and **teams**, billing, single sign-on and organization-wide settings, and everything else lives inside it. Most companies have one organization; some keep a separate one for experiments.

## Projects

A **project** groups related workspaces, for example `networking` and `apps`. Projects carry **permissions**: giving a team access to a project gives it access to the workspaces inside, which is far easier than managing each workspace on its own. Variable sets can also be attached to a whole project.

## Workspaces

A **workspace** is where Terraform actually runs. Each one holds:

- **one state**, with its history of versions and locking;
- **variables** for that workspace;
- **settings**, such as the Terraform version, the execution mode and whether applies need confirmation;
- **run history**: every plan and apply, who started it and what it changed.

A workspace usually maps to **one configuration in one environment**: `network-prod`, `app-dev`, `app-prod`. This is different from CLI workspaces, which are several states for one configuration on one backend; an HCP Terraform workspace is a separate unit with its own state, variables and permissions.

## Variables and variable sets

Workspace variables come in two **categories**:

- **Terraform variables** set input variables, like a `.tfvars` file would;
- **environment variables** are set in the shell where Terraform runs, for example provider credentials or `TF_LOG`.

Either can be marked **sensitive**: the value becomes write-only in the interface, so nobody can read it back, though runs can use it.

**Variable sets** share variables across many workspaces, applied to the whole organization, to projects or to chosen workspaces, so common settings and credentials are defined once.

## Execution modes

- **Remote** (the default): plans and applies run on HCP Terraform's workers. Your terminal or VCS only starts them and shows the logs.
- **Local**: Terraform runs on your machine; HCP Terraform only stores the state. Useful while migrating.
- **Agent**: runs execute on **agents** you install in your own network, so Terraform can reach private systems that HCP Terraform's workers can't.

## Sharing outputs between workspaces

One workspace's outputs can be read by another. A workspace setting controls which workspaces may read its state with `terraform_remote_state`. The `tfe_outputs` data source from the `tfe` provider also reads outputs; the sharing setting doesn't apply to it, so what it can read depends on its token's permissions. Share as narrowly as possible: reading state means reading everything in it.

## The Free plan

HCP Terraform has a Free plan suitable for learning and small teams. At the time of writing, it allows up to **500 managed resources** and **one concurrent run**. Data sources, `null_resource` and `terraform_data` don't count as managed resources. Governance features such as policy sets are on paid plans. Limits and features change, so check the current pricing page before relying on them.

## Worked example

A company creates one organization with two projects. `networking` holds `network-dev` and `network-prod`; `apps` holds `app-dev` and `app-prod`. The network team has write access to the networking project and read access to apps; the app team the other way round. A variable set with the cloud region is attached to the organization, and `app-prod` reads the network ID from `network-prod`'s outputs, which are shared only with the apps workspaces.

## Try it

You need a browser and a free HCP Terraform account; no infrastructure is created.

1. Create an organization, then a project called `apps`.
2. Create two workspaces in it, `app-dev` and `app-prod`, using the CLI-driven workflow.
3. Add a Terraform variable `region` to `app-dev` and a sensitive environment variable to `app-prod`. Try to read the sensitive value back.
4. Create a variable set scoped to the project, and check that both workspaces inherit it.
5. Clean up: delete the workspaces and the project if you don't need them.

## Common mistakes

- Treating HCP Terraform workspaces like CLI workspaces.
- Putting several environments into one workspace.
- Managing permissions workspace by workspace instead of with projects.
- Storing credentials as plain Terraform variables instead of sensitive environment variables or dynamic credentials.
- Assuming plan limits from memory instead of checking the pricing page.

## Key terms

- **HCP Terraform**: HashiCorp's service that runs Terraform and stores state; Terraform Enterprise is self-hosted.
- **Organization**: the top level, with members, teams and billing.
- **Project**: a group of workspaces with shared permissions.
- **Workspace**: one state with its variables, settings and run history.
- **Variable set**: variables shared across workspaces or a project.
