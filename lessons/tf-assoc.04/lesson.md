# The Terraform CLI for the exam: every command and flag you should know

Many exam questions are a task in disguise: "You need to see every resource Terraform manages", "You want to apply exactly the plan your team reviewed", "A colleague's run crashed and left the state locked". Each one has a command or a flag as its answer. This page groups the Terraform 1.12 CLI by task, so you can go from the task to the command without guessing.

## The main workflow

| Task | Command and flags |
|---|---|
| Prepare a working directory: providers, modules, backend | `terraform init` |
| Upgrade providers and modules within their constraints | `terraform init -upgrade` |
| Supply backend settings from a file (partial configuration) | `terraform init -backend-config=backend.hcl` |
| Move existing state to a new backend | `terraform init -migrate-state` |
| Use a new backend configuration without moving state | `terraform init -reconfigure` |
| Check syntax and internal consistency, offline | `terraform validate` |
| Preview changes | `terraform plan` |
| Save a plan to apply later | `terraform plan -out=tfplan` |
| Apply exactly that plan, with no prompt | `terraform apply tfplan` |
| Preview a destroy | `terraform plan -destroy` |
| Update state from real infrastructure only | `terraform plan -refresh-only`, `terraform apply -refresh-only` |
| Skip reading real infrastructure during a plan | `terraform plan -refresh=false` |
| Replace one object | `terraform apply -replace=ADDRESS` |
| Act on one object only, in exceptional cases | `-target=ADDRESS` |
| Set a variable on the command line or from a file | `-var="name=value"`, `-var-file=prod.tfvars` |
| Skip the confirmation prompt | `terraform apply -auto-approve` |
| Destroy everything in the configuration | `terraform destroy` (the same as `terraform apply -destroy`) |

`init` is safe to run again at any time; run it after adding a provider, a module or a backend change. `validate` needs an initialised directory but no credentials and no network calls to your infrastructure.

## Style, help and setup

- `terraform fmt` rewrites files in the canonical style; `-check` only reports, and exits with a non-zero code when files need formatting, `-diff` shows the changes and `-recursive` includes subdirectories.
- `terraform version` shows the Terraform and provider versions; `terraform -help` and `terraform <command> -help` list options.
- `terraform -chdir=DIR <command>` runs a command in another directory; `-chdir` goes **before** the subcommand.
- `terraform -install-autocomplete` turns on tab completion.

## Inspecting

| Task | Command |
|---|---|
| List every resource in state | `terraform state list` |
| Show one resource's attributes from state | `terraform state show ADDRESS` |
| Show the whole state, or a saved plan, readably | `terraform show`, `terraform show tfplan` |
| Machine-readable state or plan | `terraform show -json` |
| Read outputs | `terraform output`, `terraform output -json`, `terraform output -raw NAME` |
| Print the dependency graph (DOT format) | `terraform graph` |
| See which providers the configuration and modules need | `terraform providers` |
| Try expressions and functions interactively | `terraform console` |

## Changing state

- `terraform state mv` and `terraform state rm` move or forget objects; the **`moved`** and **`removed`** blocks do the same through a reviewed plan and are recommended.
- `terraform import ADDRESS ID` attaches one existing object; **`import` blocks** with `terraform plan -generate-config-out=generated.tf` do it in bulk through a plan.
- `terraform state pull` prints the current state, wherever it is stored; `terraform state push` overwrites remote state and is rarely needed.
- `terraform force-unlock LOCK_ID` releases a lock left behind by a crashed run. Use it only when you are sure no other run is active.

## Workspaces and HCP Terraform

- `terraform workspace new`, `select`, `list`, `show` and `delete` manage CLI workspaces; `terraform.workspace` holds the current name inside the configuration.
- `terraform login` and `terraform logout` save and remove an API token for HCP Terraform.
- `terraform test` runs `.tftest.hcl` files from the `tests` directory or the working directory.

## Legacy and traps

| Trap | What to know |
|---|---|
| `terraform taint` / `untaint` | still listed, but `apply -replace` is recommended |
| `terraform refresh` | still listed, but deprecated in favour of `-refresh-only` |
| "`terraform rollback`" | does not exist; you roll back by applying an earlier configuration |
| "`terraform state backup`" | does not exist; state commands write a backup file themselves |
| `-target` | for exceptional cases, not daily use |

## Worked example: task to command

A reviewer approved a plan in a pull request, and you must apply exactly that plan in a pipeline. Run `terraform plan -out=tfplan` in the pipeline, have the plan reviewed with `terraform show tfplan`, then run `terraform apply tfplan`. A saved plan applies without a prompt, so `-auto-approve` isn't needed, and if the state changed in between, Terraform refuses to apply a stale plan.

## Try it

1. In any initialised working directory, run `terraform state list` and pick one address.
2. Run `terraform state show` with that address, then `terraform show -json | head -c 300`.
3. Run `terraform plan -out=tfplan` and `terraform show tfplan`.
4. Clean up: delete the saved plan with `rm tfplan`.

## Exam tips

- `-migrate-state` moves state to a new backend; `-reconfigure` ignores the old one; `-upgrade` updates providers and modules.
- A saved plan file applies with no prompt; a stale saved plan is refused.
- `terraform validate` checks configuration only: no state, no infrastructure.
- Know the commands that don't exist: there is no rollback command.
- `terraform plan` and `terraform apply` refresh state by default; `-refresh=false` turns that off.

## Key terms

- **Saved plan**: a plan written to a file with `-out`, applied later exactly as reviewed.
- **Partial configuration**: backend settings supplied at `init` time instead of in the backend block.
- **Lock ID**: the identifier of a state lock, needed by `force-unlock`.
- **Global option**: an option such as `-chdir` that goes before the subcommand.
