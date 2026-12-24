# Sensitive data in Terraform: sensitive values and what ends up in state

Most real configurations handle secrets: database passwords, API tokens, private keys, connection strings. Terraform has a simple feature for them, `sensitive = true`, and it is widely misunderstood. It keeps secrets **off your screen**. It does **not** keep them out of state, plan files or anything else Terraform writes. Knowing exactly where that line falls is what keeps secrets from leaking.

`sensitive` is frosted glass on the meeting room: people walking past can't read the whiteboard, but anyone inside can.

## Marking values sensitive

On a variable:

```hcl
variable "db_password" {
  type      = string
  sensitive = true
}
```

Terraform then hides the value wherever it would print it. Anything **derived** from it is sensitive too:

```hcl
locals {
  connection = "postgres://app:${var.db_password}@db.example.com:5432/app"
}

resource "terraform_data" "app" {
  input = local.connection
}
```

The plan shows:

```text
+ input = (sensitive value)
```

An output that exposes a sensitive value must be marked too, or the plan fails with `Error: Output refers to sensitive values`:

```hcl
output "connection" {
  value     = local.connection
  sensitive = true
}
```

After apply, the output is listed as `connection = <sensitive>`.

## What sensitive does not do

`sensitive` doesn't encrypt anything. The values are stored in **plain text**:

- in **state**: `terraform.tfstate` contains the full connection string, password included;
- in **saved plan files** created with `terraform plan -out`;
- in output commands: `terraform output connection`, `terraform output -raw connection` and `terraform output -json` all print the real value, because you asked for it explicitly.

So anyone who can read the state, a plan file or run `terraform output` can read the secret. That is by design: Terraform needs the real values to compare configuration with reality on the next run, so it has to keep them somewhere. The `sensitive` flag is a display setting that travels with the value, nothing more.

## nonsensitive()

Sometimes a value derived from a secret is safe to show, such as its length or whether it is set. `nonsensitive()` removes the mark:

```hcl
output "password_length" {
  value = nonsensitive(length(var.db_password))
}
```

Use it only when you are sure the result reveals nothing useful. Never wrap the secret itself. If you find yourself adding `nonsensitive()` often, or to silence an error about an output, stop and ask why a secret is flowing into that place at all; usually the design needs to change, not the mark.

## Protect the state

Because state holds secrets, treat it as a secret:

- store it in a **remote backend** with encryption at rest and strict access control, with versioning to recover from mistakes;
- **never** commit it to Git;
- HCP Terraform encrypts state and controls who can read it per workspace.

## Keep secrets out of code

A secret written in a `.tf` file or a committed `.tfvars` file is in your Git history for good. Instead:

- pass values through environment variables: `TF_VAR_db_password` sets `var.db_password`;
- read them from a **secrets manager** such as HashiCorp Vault at run time;
- use **ephemeral** values and write-only arguments, which keep secrets out of state and plan files entirely.

Environment variables are not perfect either: they can appear in process listings or shell history if you type them on the command line, so prefer having the pipeline or a secrets tool set them. But they keep the value out of files that get committed and shared, which is the most common leak.

## Pipelines

CI/CD systems print logs. Mark secrets as masked in the pipeline so they are replaced in logs, keep debug logging off unless needed, and give providers **short-lived credentials** through OIDC workload identity instead of long-lived keys stored as pipeline secrets.

## Where secrets leak: a checklist

- `.tf` and committed `.tfvars` files
- state files and their backups
- saved plan files
- `terraform output` in a shared terminal or pipeline log
- `TF_LOG` debug logs
- pipeline logs without masking

## Worked example

A team passes a database password with `TF_VAR_db_password`, marks the variable sensitive, and builds a connection string from it. Plans show `(sensitive value)` and nobody sees the password in review. Their state lives in an encrypted, access-controlled bucket, plan files are not kept as pipeline artifacts, and a later change moves the password to an ephemeral value so it no longer reaches state at all.

## Try it

You need Terraform.

1. Save the variable, local, `terraform_data` and both outputs above. Run `terraform init`.
2. Run `TF_VAR_db_password=example-only-123 terraform apply` and read the output.
3. Run `grep example-only terraform.tfstate`.
4. Run `terraform output -raw connection`.
5. Clean up: run `terraform destroy` with the same variable, and delete the state files.

## Common mistakes

- Believing `sensitive = true` encrypts the value or keeps it out of state.
- Committing a `.tfvars` file with real passwords.
- Keeping saved plan files as pipeline artifacts that anyone can download.
- Wrapping a whole secret in `nonsensitive()` to silence an error.
- Forgetting that `terraform output -json` prints sensitive values.

## Key terms

- **sensitive**: hides a value in plan, apply and output listings.
- **(sensitive value)**: how plans show a hidden value.
- **nonsensitive()**: removes the sensitive mark from a safe derived value.
- **TF_VAR_name**: an environment variable that sets an input variable.
- **Plan file**: a saved plan from `-out`, which contains values in plain text.
