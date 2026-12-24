# HCP Terraform workflows: CLI-driven, VCS-driven and API-driven runs

Once a workspace exists in HCP Terraform, something has to start its runs. There are three ways to do it, and they suit different teams: from your terminal, automatically from a version control repository, or from your own tools through the API. All three run the same Terraform with the same state; what changes is who, or what, presses the button.

Three ways to order from the same kitchen: at the counter, which is the CLI; by a subscription that delivers whenever the menu changes, which is VCS; or through a delivery app, which is the API.

## Logging in and the cloud block

`terraform login` opens a browser, creates an **API token** and saves it in `credentials.tfrc.json` in your home directory (`~/.terraform.d/`). By default it logs in to `app.terraform.io`; give a hostname for Terraform Enterprise. Treat that file like a password.

A `cloud` block in the `terraform` block connects a configuration to HCP Terraform:

```hcl
terraform {
  cloud {
    organization = "my-org"

    workspaces {
      name    = "app-dev"
      project = "apps"
    }
  }
}
```

The `workspaces` block selects one workspace by **name**, optionally in a **project**, or several workspaces by **tags**, in which case `terraform workspace select` switches between them. A configuration has either a `cloud` block or a `backend` block, never both.

## Migrating state

If the configuration already has state, locally or in another backend, adding the `cloud` block and running `terraform init` offers to **migrate** it into the workspace. After that, the local copy is no longer used, and HCP Terraform stores the state and its versions.

## CLI-driven

With the CLI-driven workflow, you keep typing `terraform plan` and `terraform apply` in your terminal, but the run happens **remotely**. Terraform uploads the configuration, HCP Terraform runs it with the workspace's variables and credentials, and the logs stream back to your terminal. It is the easiest way to move from local work, and the run still appears in the workspace's history.

## VCS-driven

A workspace can be connected to a repository on GitHub, GitLab, Bitbucket or Azure DevOps:

- every **pull request** gets a **speculative plan**: a plan that can't be applied, shown as a status check on the pull request;
- a **merge** to the workspace's branch starts a real run;
- the apply is either **confirmed manually** in the interface or done automatically, if auto-apply is turned on.

Reviewers see exactly what a change will do before it merges, and nobody needs credentials on their laptop.

## API-driven

Pipelines and other tools can drive HCP Terraform through its **API**: upload a configuration version, start a run, wait for it and read the result. This suits teams that already have a CI/CD system with its own steps. HCP Terraform itself can be managed as code with the **`tfe` provider**, which creates projects, workspaces, variable sets and team access.

## Run stages

Every run has a plan and an apply, with optional checks around them:

1. **Plan**: what will change.
2. **Checks between plan and apply**:
   - **Run tasks**: calls to external tools, such as security scanners. A run task can be attached before the plan, after the plan, before the apply or after the apply; tasks after the plan run before the policy checks.
   - **Cost estimation**: for supported resources, the expected change in monthly cost.
   - **Policy checks**: policies that can warn or block.
3. **Apply**: after manual confirmation, or automatically with auto-apply.

Which stages appear depends on the workspace's settings and your plan.

## Dynamic provider credentials

Rather than storing cloud keys as workspace variables, HCP Terraform can give each run a **workload identity token**. The cloud provider, or Vault, trusts tokens from your organization and exchanges each one for short-lived credentials limited to that workspace. Nothing long-lived is stored.

## Worked example

A team starts CLI-driven: they add a `cloud` block, run `terraform init` to migrate state, and keep working from their terminals. Once the configuration settles, they connect the workspace to the repository. Pull requests now show speculative plans, merges to `main` start runs, and production applies wait for a manual confirmation. Their release pipeline, which builds images first, uses the API to start the infrastructure run at the right moment.

## Try it

You need a free HCP Terraform account and Terraform.

1. Run `terraform login` and find `credentials.tfrc.json`.
2. Add a `cloud` block with your organization and a new workspace name to a small configuration using `terraform_data`.
3. Run `terraform init`, then `terraform plan`, and watch the logs stream from the remote run. Find the run in the interface.
4. Run `terraform apply` and confirm.
5. Clean up: run `terraform destroy`, then delete the workspace.

## Common mistakes

- Committing `credentials.tfrc.json` or sharing the token.
- Putting both a `cloud` block and a `backend` block in one configuration.
- Expecting a speculative plan on a pull request to apply anything.
- Turning on auto-apply for production without policies or reviews.
- Storing long-lived cloud keys as workspace variables when dynamic credentials are available.

## Key terms

- **terraform login**: creates an API token and saves it locally.
- **cloud block**: connects a configuration to HCP Terraform or Terraform Enterprise.
- **Speculative plan**: a plan for review that can't be applied.
- **Auto-apply**: applies successful plans without manual confirmation.
- **Dynamic provider credentials**: short-lived credentials from a run's workload identity.
