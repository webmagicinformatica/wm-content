# Exam traps across the objectives: twenty statements, true or false

True/false questions look like a gift: one statement, two choices. They are also where careful learners lose points, because each statement is built around a detail that is easy to half-remember. Here are twenty statements of the kind the Terraform Associate (004) exam uses, grouped by topic, with the reason behind each verdict. Cover the verdict column, decide for yourself, then check.

## State and sensitive data

| # | Statement | Verdict | Why |
|---|---|---|---|
| 1 | A password passed in through a variable ends up in plain text in the state file. | **True** | State records every attribute of every resource, including secrets. |
| 2 | Marking a variable `sensitive = true` keeps its value out of state. | **False** | `sensitive` only hides the value in plan and output; it is still in state. Ephemeral values and write-only arguments are what keep a secret out of state. |
| 3 | If the backend supports locking, Terraform locks state automatically for operations that could write it. | **True** | You don't run a lock command; `-lock=false` exists but is dangerous. |
| 4 | A backend block can use input variables for its bucket name. | **False** | The backend is set up before variables are evaluated. Use partial configuration with `-backend-config` instead. |

## The workflow

| # | Statement | Verdict | Why |
|---|---|---|---|
| 5 | `terraform plan` and `terraform apply` refresh state by default. | **True** | Both read real infrastructure first unless you pass `-refresh=false`. |
| 6 | Applying a saved plan file asks you to confirm. | **False** | A saved plan was already reviewed, so it applies with no prompt. |
| 7 | `terraform validate` checks whether resources exist in your cloud account. | **False** | It checks the configuration only: syntax, references and types, with no calls to your infrastructure. |

## Providers

| # | Statement | Verdict | Why |
|---|---|---|---|
| 8 | The dependency lock file records the versions of modules. | **False** | It records provider versions and checksums only. |
| 9 | You should commit `.terraform.lock.hcl` to version control. | **True** | Everyone then gets the same provider versions. The `.terraform` directory is not committed. |
| 10 | One configuration can use two configurations of the same provider. | **True** | Give the second one an `alias` and select it with `provider = aws.west` on a resource. |

## Configuration

| # | Statement | Verdict | Why |
|---|---|---|---|
| 11 | The keys of a `for_each` map or set must be known when Terraform plans. | **True** | Terraform needs the keys to build instance addresses before anything is created. |
| 12 | You need `depends_on` when one resource refers to another resource's attribute. | **False** | A reference already creates an implicit dependency. `depends_on` is for dependencies Terraform can't see. |
| 13 | A failing assertion in a `check` block stops the apply. | **False** | Check blocks report warnings; the run carries on. |
| 14 | A failing `precondition` stops Terraform before it changes that resource. | **True** | Preconditions and postconditions are errors that halt the run; postconditions are checked after the change. |

## Modules

| # | Statement | Verdict | Why |
|---|---|---|---|
| 15 | A parent module can read a child module's input variables directly. | **False** | Variables are scoped to their module; a parent reads only the child's **outputs**, as `module.NAME.OUTPUT`. |
| 16 | The `version` argument of a module block works with Git sources. | **False** | `version` works for registry sources. For Git, pin a tag or commit with `?ref=`. |

## Workspaces, logging and HCP Terraform

| # | Statement | Verdict | Why |
|---|---|---|---|
| 17 | Each CLI workspace has its own backend configuration. | **False** | CLI workspaces share one configuration and backend; each has its own state. |
| 18 | Setting `TF_LOG=DEBUG` writes logs to a file by default. | **False** | Logs go to standard error; set `TF_LOG_PATH` to write a file. |
| 19 | A speculative plan in HCP Terraform can be applied after review. | **False** | Speculative plans are plan-only; an apply needs a normal run. |
| 20 | A hard mandatory policy failure can be overridden by an organization owner. | **False** | Hard mandatory must pass. Soft mandatory can be overridden by someone with permission. |

## How to spot the trap

Most false statements here change one word of a true one: "state" becomes "output", "outputs" becomes "variables", "registry" becomes "Git", "warning" becomes "stops". When you read a statement, find the word that carries the claim and ask whether that exact word is right. Absolute words, such as "always", "never" and "only", deserve a second look, but they are not automatically false: "a saved plan always applies with no prompt" is true.

## Worked example

Statement: "Terraform state can contain sensitive data, so it should be stored in a backend that encrypts it at rest and restricts access." The claim words are "can contain" and "should be stored". Statement 1 tells you state contains secrets, and every remote backend guide recommends encryption and access control, so this one is **true**.

## Try it

1. Copy the twenty statements into a file without the verdicts.
2. Mark each true or false from memory, with a one-line reason.
3. Check against the tables and add every miss to your gap list with the topic to revisit. Nothing to clean up.

## Exam tips

- Find the one word the claim depends on and test that word.
- `sensitive` hides output; it never removes a value from state.
- References create dependencies; `depends_on` is for hidden ones.
- Check blocks warn; validations, preconditions and postconditions stop the run.
- Speculative plans never apply; hard mandatory policies never get overridden.

## Key terms

- **Implicit dependency**: an ordering Terraform works out from a reference between resources.
- **Check block**: a block of assertions that reports warnings without stopping a run.
- **Partial configuration**: backend settings left out of the backend block and given at `init` time.
- **Speculative plan**: a plan-only run in HCP Terraform.
