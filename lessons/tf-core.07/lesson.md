# Destroying, targeting and replacing resources

A test environment has done its job and should go. A single container is misbehaving and needs a fresh start, even though its configuration has not changed. And during an incident, someone suggests applying "just this one resource". Terraform has a tool for each situation, and each comes with its own risks.

## Destroying everything: terraform destroy

`terraform destroy` removes **every object the state tracks** for the working directory. Like apply, it shows a plan first and asks you to type `yes`.

To see what would go without being asked anything, run:

```bash
terraform plan -destroy
```

Every resource appears with a `-` and the summary reads, for example, `Plan: 0 to add, 0 to change, 2 to destroy.` `terraform destroy` is the same as `terraform apply -destroy`.

## Destroying one thing: remove it from the configuration

You rarely need a special command to remove a single object. Delete its `resource` block from the configuration and run `terraform plan`: Terraform sees an object in state with no matching block, and plans to destroy it. Apply, and that one object is gone. This is the normal, reviewable way to remove something.

## Replacing one object: -replace

Sometimes an object is broken or stale but its configuration is fine, so a plan shows no changes. To force Terraform to destroy and recreate it, use:

```bash
terraform apply -replace=docker_container.web
```

The plan says `# docker_container.web will be replaced, as requested` and shows `-/+`. `-replace` works with `plan` too, so you can review it first.

`-replace` is the modern replacement for **`terraform taint`**, which marked an object for replacement by changing state directly, with no plan to review. Prefer `-replace`.

Think of `-replace` as swapping one light bulb: the rest of the house is untouched.

## Limiting a plan: -target

```bash
terraform plan -target=docker_image.nginx
```

`-target` limits the plan to the named resource **and the resources it depends on**. Everything else is ignored. Terraform prints a warning every time:

```text
Warning: Resource targeting is in effect
...
The -target option is not for routine use, and is provided only for
exceptional situations such as recovering from errors or mistakes, or when
Terraform specifically suggests to use it as part of an error message.
```

Why the warning? Because the rest of the configuration is **not checked**. Changes elsewhere are left unapplied, and state and configuration can drift apart without anyone noticing. Use `-target` to recover from an error, then run a full plan straight afterwards. If you find yourself targeting by habit, the configuration probably needs to be split into smaller parts.

`-target` is wiring one room while ignoring the rest of the house.

## Protecting what matters: prevent_destroy

Some objects must never be deleted by accident: databases, storage, volumes with data. Add a lifecycle rule:

```hcl
resource "docker_volume" "data" {
  name = "demo-data"

  lifecycle {
    prevent_destroy = true
  }
}
```

Now **any plan that would destroy this object fails**, including `terraform destroy` and replacements, with "Instance cannot be destroyed". To remove the object on purpose, first change the setting and apply. Note that deleting the whole resource block also removes the protection with it.

| Tool | Effect | When |
|---|---|---|
| `terraform destroy` | Removes everything in state | Tearing down a whole environment |
| Remove the block | Destroys that one object | Normal removal, through review |
| `-replace=ADDRESS` | Recreates one object | A broken object with unchanged configuration |
| `-target=ADDRESS` | Plans only one resource and its dependencies | Exceptional recovery only |
| `prevent_destroy` | Fails any plan that destroys the object | Protecting data |

## Worked example

A web container serves stale content. Its configuration is unchanged, so `terraform plan` shows no changes. You run `terraform apply -replace=docker_container.web`: the plan shows `Plan: 1 to add, 0 to change, 1 to destroy.`, you type `yes`, and the container gets a new ID. Later the environment is no longer needed: `terraform plan -destroy` lists the image and the container, and `terraform destroy` removes both.

## Try it

You need Terraform and Docker, and a configuration with an `nginx` image and a container.

1. Apply it and note the container ID with `docker ps`.
2. Run `terraform apply -replace=docker_container.web` and check that the ID changed.
3. Run `terraform plan -target=docker_image.nginx` and read the warning.
4. Add a `docker_volume` with `prevent_destroy = true`, apply, and run `terraform plan -destroy`. Read the error.
5. Clean up: set `prevent_destroy = false`, then run `terraform destroy` and check `docker ps`.

## Common mistakes

- Still using `terraform taint`. Use `-replace`, which shows a plan before anything happens.
- Using `-target` as a routine shortcut. It skips the rest of the configuration and lets state drift from it.
- Believing `prevent_destroy` stops someone deleting the resource block. Removing the block removes the protection.
- Running `terraform destroy` in the wrong folder. It removes everything that folder's state tracks; run `plan -destroy` first.

## Key terms

- **terraform destroy**: removes everything in state; the same as `apply -destroy`.
- **plan -destroy**: shows what destroy would remove.
- **-replace**: forces one object to be destroyed and recreated.
- **terraform taint**: the older way to mark an object for replacement.
- **-target**: limits a plan to one resource and its dependencies, for exceptional cases.
- **prevent_destroy**: a lifecycle rule that fails any plan that would destroy the object.
