# Environments: CLI workspaces vs separate configurations

Most teams run the same infrastructure more than once: development, staging and production, perhaps a short-lived copy for each feature branch. Each copy needs its **own state**, so a change to development can never touch production. Terraform offers two common ways to get there: **CLI workspaces** inside one configuration, and **separate configurations** per environment. They suit different jobs.

CLI workspaces are tabs in one notebook; separate configurations are separate notebooks, each with its own lock.

## CLI workspaces

A CLI workspace is a named state for the same configuration and backend. Every configuration starts in a workspace called `default`.

```text
terraform workspace new dev       # create and switch
terraform workspace select dev    # switch
terraform workspace list          # list, * marks the current one
terraform workspace show          # print the current name
terraform workspace delete dev    # delete an empty workspace
```

```text
$ terraform workspace list
  default
  dev
* feature-login
```

Inside the configuration, `terraform.workspace` holds the current name, so you can keep names apart:

```hcl
resource "docker_volume" "data" {
  name = "demo-${terraform.workspace}-data"
}
```

Applying in `dev` and in `feature-login` creates `demo-dev-data` and `demo-feature-login-data`, each tracked in its own state. With the local backend, those states live in `terraform.tfstate.d/dev/` and `terraform.tfstate.d/feature-login/`. Remote backends store them under a workspace-specific key.

A workspace that still manages resources can't be deleted: `Error: Workspace is not empty`. Destroy its resources first.

## Where workspaces fit

CLI workspaces work well for **short-lived copies of the same stack**: a feature environment per branch, a test copy for an experiment. Create, apply, test, destroy and delete.

## Their limits

- **Same backend and credentials.** Every workspace uses the same backend configuration and, usually, the same provider credentials. You can't give production a separate account, bucket or set of permissions.
- **Easy to apply to the wrong one.** The current workspace is invisible unless you check. Running `apply` in `prod` when you thought you were in `dev` is a classic mistake.
- **Differences hidden in conditionals.** Real environments differ: sizes, counts, features. With workspaces, those differences end up as expressions such as `terraform.workspace == "prod" ? 3 : 1` scattered through the code.

## Separate configurations per environment

The common choice for real, long-lived environments is a folder per environment, each a small root module calling the **same modules**:

```text
envs/
├── dev/
│   ├── main.tf        # module "web" { source = "../../modules/web" ... }
│   ├── backend.tf     # its own state key
│   └── dev.tfvars
└── prod/
    ├── main.tf
    ├── backend.tf
    └── prod.tfvars
modules/
└── web/
```

Each environment has its **own backend key** and can have its own credentials and access rules. Differences are explicit inputs in each environment's files, not hidden conditionals. You run Terraform from `envs/dev` or `envs/prod`, so the folder you're in tells you which environment you're changing.

The cost is a little repetition between the environment folders. Keeping the logic in shared modules keeps that small.

## HCP Terraform workspaces are different

The word "workspace" means something else in HCP Terraform. There, each workspace is a separate unit with its **own state, variables, permissions and run history**, usually connected to one environment folder or branch. It is closer to a separate configuration than to a CLI workspace.

Side by side, the choice usually comes down to one question: does this environment need to be isolated from the others, with its own credentials and access, and a record of who changed it? If yes, give it its own configuration (or HCP Terraform workspace). If it's a temporary copy that lives for days and is thrown away, a CLI workspace is quicker.

## Promotion

With separate configurations, a change moves through environments in steps. A new module version is released, development's configuration is updated to use it through a pull request, and once it works there, the same version goes to staging and then production in further pull requests. Every step is reviewed and every plan is seen. Because each environment pins the module version it uses, production keeps running the tested version until someone deliberately moves it, and a problem found in staging never reaches production by accident.

## Worked example

A team keeps `envs/dev`, `envs/staging` and `envs/prod`, each with its own state key and credentials, all calling `modules/web`. Developers also use CLI workspaces inside `envs/dev` to spin up a copy per feature branch, using `terraform.workspace` in resource names, and delete them after merging.

## Try it

You need Terraform and Docker.

1. Create a configuration with a `docker_volume` named `demo-${terraform.workspace}-data`.
2. Run `terraform workspace new dev` and apply, then `terraform workspace new feature-login` and apply.
3. Run `terraform workspace list` and look inside `terraform.tfstate.d`.
4. Try `terraform workspace delete dev` while it still has resources, and read the error.
5. Clean up: destroy in each workspace, switch back to `default` and delete both workspaces.

## Common mistakes

- Using CLI workspaces for production and development with the same credentials.
- Applying without checking `terraform workspace show`.
- Hiding environment differences in `terraform.workspace` conditionals.
- Confusing CLI workspaces with HCP Terraform workspaces.
- Copying whole configurations per environment instead of calling shared modules.

## Key terms

- **CLI workspace**: one of several named states for the same configuration.
- **terraform.workspace**: the current workspace name in expressions.
- **terraform.tfstate.d**: where the local backend keeps non-default workspace states.
- **Environment folder**: a small root module per environment with its own backend.
- **Promotion**: moving the same module version from one environment to the next.
