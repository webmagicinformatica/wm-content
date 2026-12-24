# Provisioners, terraform_data and why they are a last resort

Terraform describes the end state of infrastructure, and providers know how to reach it. Sometimes, though, you want to *run something*: a script on a new server, a command on your own machine after a deploy, a file copied onto a host. **Provisioners** do that. They are part of the language and they work, but HashiCorp's own guidance is to use them only as a **last resort**. This lesson explains why, what to use instead, and how `terraform_data` fits in.

Provisioners are duct tape: they hold in an emergency, but you wouldn't build the house with them.

## The three provisioners

- **local-exec** runs a command on the machine that runs Terraform: your laptop or the CI runner.
- **remote-exec** runs commands on the new resource itself, over SSH or WinRM. It needs a `connection` block with an address and credentials.
- **file** copies files or directories from the machine running Terraform to the remote resource, also through a `connection`.

By default a provisioner runs once, when the resource is **created**. With `when = destroy`, it runs just before the resource is destroyed instead.

## Why a last resort

- **Terraform can't plan what a script does.** The plan shows the resource, not the effect of the commands. A script that changes a database or a firewall is invisible to review.
- **Failures leave tainted resources.** If a creation-time provisioner fails, the resource exists but is marked **tainted**, and the next plan replaces it: `terraform_data.x is tainted, so must be replaced`.
- **They need access.** remote-exec and file need network access to the new machine and credentials to log in, from wherever Terraform runs. That widens what your pipeline can reach.
- **They run once.** Changing the script later doesn't re-run it on existing resources, so machines drift apart.

## Better options

Before reaching for a provisioner, go up this ladder:

1. **Provider features.** Many resources accept the setting directly: an argument for environment variables, a mounted file, a startup command.
2. **cloud-init or user data.** Most cloud platforms run a startup script when an instance first boots. You pass it as an ordinary resource argument, and Terraform plans it like any other value.
3. **Machine images built with Packer.** Bake the software into the image, so new machines start ready.
4. **Configuration management tools** such as Ansible, for ongoing configuration after the machine exists.

Only when none of these fit, use a provisioner, keep it small, and make it safe to run twice.

## terraform_data

`terraform_data` is a built-in resource. It doesn't create anything outside Terraform; it **stores values** in state and can **trigger replacement**:

```hcl
resource "terraform_data" "deploy_note" {
  triggers_replace = [var.release]

  provisioner "local-exec" {
    command = "echo Deployed release ${var.release} >> deploy.log"
  }

  provisioner "local-exec" {
    when       = destroy
    command    = "echo Removed a release >> deploy.log"
    on_failure = continue
  }
}
```

- `input` stores any value and exposes it again as `output`.
- `triggers_replace` replaces the resource whenever its value changes. Here, a new `release` replaces `deploy_note`, so its provisioners run again: the destroy-time command for the old one, then the create-time command for the new one.
- It is a natural home for provisioners that aren't tied to a real object.

`terraform_data` **replaces** `null_resource` from the separate `null` provider. It is built in, so there's no extra provider to install and keep up to date. For new code, use `terraform_data`.

Applying the example and then changing the release gives:

```text
Deployed release 1.0.0
Removed a release
Deployed release 1.1.0
```

## on_failure and when

- `on_failure = fail` is the default: a failing command stops the apply and taints the resource.
- `on_failure = continue` ignores the error and carries on. Use it only when the command really doesn't matter, such as a log line.
- `when = destroy` runs the provisioner before the resource is destroyed. It runs only if the provisioner is still in the configuration when the destroy happens.

## The store block

Since Terraform 1.16, `terraform_data` can also contain a `store` block. It keeps ephemeral or sensitive values between plan and apply, so a value that must not be written in plain form can still be carried through a run. Treat it as an advanced feature and read the documentation for its arguments before using it.

## Worked example

A team used `remote-exec` to install a web server on each new machine. Runs failed whenever the network was slow, and failed machines were tainted and rebuilt. They moved the install into a cloud-init script passed as user data, which Terraform now plans as an ordinary argument, and kept one `terraform_data` with a `local-exec` that posts a deploy note, with `triggers_replace` set to the release.

## Try it

You need Terraform.

1. Save the `terraform_data` example above with a `release` variable defaulting to `"1.0.0"`. Run `terraform init` and `terraform apply`.
2. Run `terraform apply -var release=1.1.0` and read `deploy.log`.
3. Change the first command to `exit 1`, run `terraform apply -var release=1.2.0`, and then `terraform plan`. Find the word "tainted".
4. Put the command back and apply again.
5. Clean up: run `terraform destroy -var release=1.2.0` and delete `deploy.log`.

## Common mistakes

- Using `remote-exec` to install software that belongs in an image or cloud-init.
- Expecting a changed script to re-run on resources that already exist.
- Setting `on_failure = continue` on commands that matter, so failures go unnoticed.
- Writing new code with `null_resource` instead of the built-in `terraform_data`.
- Putting credentials for `connection` blocks directly in the configuration.

## Key terms

- **Provisioner**: a block that runs a command or copies files during create or destroy.
- **local-exec / remote-exec / file**: run locally, run on the resource, copy to the resource.
- **Tainted**: a resource whose creation-time provisioner failed; the next plan replaces it.
- **terraform_data**: a built-in resource that stores values and triggers replacement.
- **triggers_replace**: replace the resource when this value changes.
