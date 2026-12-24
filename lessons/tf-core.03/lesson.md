# The core workflow: init, validate, plan, apply and destroy

You have an empty folder and a task: create a small piece of infrastructure, check it, change it and remove it again. Terraform does this with five commands, always in the same order. Once you know what each one does, and what it does not do, every Terraform project feels familiar.

## The working directory

Terraform works on one folder at a time. A folder of `.tf` files is a **working directory**, and the configuration in it is called the **root module**. Every command below runs inside that folder and reads all of its `.tf` files together.

## terraform init

`terraform init` prepares the working directory:

- downloads the **providers** the configuration needs into `.terraform/`;
- downloads any **modules** it calls;
- sets up the **backend**, the place where state is stored;
- writes the **dependency lock file**, `.terraform.lock.hcl`, which records the exact provider versions.

Init is safe to run again at any time. You must run it first in a new folder, and again after you add a provider or module or change the backend.

## terraform validate

`terraform validate` checks that the configuration is **syntactically valid and internally consistent**: blocks are well formed, references point at things that exist, and arguments have the right types. It does **not** contact any API and does **not** read state, so it is fast and safe to run anywhere, including in a pipeline. It needs the providers that init installed, so run init first.

## terraform plan

`terraform plan` compares three things: the configuration, the state and the real objects. It then shows the **proposed actions**, such as `+ create`, `~ update in-place` or `- destroy`, and a summary line like `Plan: 2 to add, 0 to change, 0 to destroy.` **Nothing changes** when you plan. It is the builder's quote, not the build.

## terraform apply

`terraform apply` makes the changes. Without arguments, it creates a fresh plan, shows it, and asks you to type `yes`. Anything else cancels.

- `terraform apply tfplan` applies a plan you saved earlier with `terraform plan -out=tfplan`. It does **not** ask for confirmation, because you already reviewed that plan.
- `-auto-approve` skips the question. Use it only in automation, where a person or a policy reviewed the plan before.

## terraform destroy

`terraform destroy` plans and applies the removal of **everything the state tracks** for this configuration. It shows the plan and asks for `yes`, just like apply. It is the same as `terraform apply -destroy`.

## Automation flags

Pipelines cannot answer questions, so two flags matter:

- `-input=false` makes Terraform fail instead of waiting for input, for example when a required variable has no value.
- `terraform plan -detailed-exitcode` returns exit code **0** when there are no changes, **1** on an error and **2** when there are changes. A script can use this to decide whether an apply is needed.

| Command | What it does | Changes infrastructure? |
|---|---|---|
| `init` | Downloads providers and modules, sets up the backend, writes the lock file | No |
| `validate` | Checks syntax and consistency, offline | No |
| `plan` | Compares configuration, state and reality, shows actions | No |
| `apply` | Makes the planned changes after `yes` | Yes |
| `destroy` | Removes everything in state after `yes` | Yes |

Think of it as a building job. Init is unpacking the toolbox, validate is checking the drawing, plan is the builder's quote, apply is the build and destroy is the demolition.

## Worked example

With a configuration that runs one web server container through the Docker provider:

```bash
terraform init                    # installs kreuzwerker/docker, writes the lock file
terraform validate                # "The configuration is valid."
terraform plan                    # Plan: 2 to add, 0 to change, 0 to destroy.
terraform apply                   # type yes; "Apply complete! Resources: 2 added"
terraform plan -detailed-exitcode # no changes, exit code 0
terraform destroy                 # type yes; "Destroy complete! Resources: 2 destroyed."
```

The second plan reports no changes because configuration, state and reality now agree.

## Try it

You need Terraform and Docker.

1. In an empty folder, write a `main.tf` that uses the `kreuzwerker/docker` provider to pull `nginx:latest` and run a container.
2. Run `terraform validate` before init and read the "Missing required provider" error, then run `terraform init` and validate again.
3. Run `terraform plan` and read the summary line.
4. Run `terraform apply` and answer `no`. Check that nothing was created with `docker ps`.
5. Run `terraform apply` again and answer `yes`.
6. Run `terraform plan -detailed-exitcode`, then `echo $?` to see the exit code.
7. Clean up: run `terraform destroy`, type `yes`, and check `docker ps` again.

## Common mistakes

- Expecting `terraform validate` to catch problems on the platform, such as a name that is already taken. It never contacts an API; only plan and apply do.
- Thinking `terraform plan` changes anything. It only shows proposed actions.
- Using `-auto-approve` on your own machine by habit and applying a plan nobody read.
- Forgetting that `terraform apply tfplan` does not ask for confirmation.
- Believing `terraform destroy` removes only what is in your files. It removes everything the state tracks for that working directory.

## Key terms

- **Working directory**: the folder of `.tf` files Terraform runs in; its configuration is the root module.
- **terraform init**: prepares the directory: providers, modules, backend and lock file.
- **terraform validate**: offline check of syntax and internal consistency.
- **terraform plan**: shows proposed actions without changing anything.
- **terraform apply**: makes the changes after confirmation, or applies a saved plan.
- **terraform destroy**: removes everything in state; the same as `apply -destroy`.
