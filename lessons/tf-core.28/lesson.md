# Inspecting and changing state: state commands, moved and removed blocks

Sooner or later you need to look inside state, or change it: a resource gets a better name, code moves into a module, a `count` becomes a `for_each`, or an object should stay alive but leave Terraform's control. Editing the JSON by hand is never the answer. Terraform gives you commands to **inspect** state, and two kinds of block, `moved` and `removed`, to **change** it in a way that is planned and reviewed like any other change.

A `moved` block is a change-of-address card: the house stays where it is, and only the label in the register changes.

## Inspecting state

- `terraform state list` prints every address in state, one per line, including data sources and resources inside modules, such as `module.storage.docker_volume.data`.
- `terraform state show ADDRESS` prints one resource's recorded attributes, in HCL-like form:

```text
$ terraform state show docker_volume.data
# docker_volume.data:
resource "docker_volume" "data" {
    driver     = "local"
    id         = "demo-data"
    mountpoint = "/var/lib/docker/volumes/demo-data/_data"
    name       = "demo-data"
}
```

- `terraform show` prints the whole current state in readable form, or a saved plan file if you pass one.

These commands only read. They are safe to run at any time, and they are the quickest way to answer questions like "is this object managed here?" or "what ID does Terraform think it has?" before you change anything.

## Renaming and moving: moved blocks

If you simply rename a resource block, Terraform sees one address disappear and a new one appear, and plans to **destroy** the old object and **create** a new one. A `moved` block tells it the two addresses are the same object:

```hcl
resource "docker_container" "web" {
  name  = "demo-mv-web"
  image = docker_image.nginx.image_id
}

moved {
  from = docker_container.app
  to   = docker_container.web
}
```

The plan then says:

```text
# docker_container.app has moved to docker_container.web
```

with nothing to add or destroy for it. Because it is in configuration, the move is **reviewed** in a pull request and **applied** like any change, for every copy of the configuration and every environment.

`moved` blocks also handle:

- moving a resource **into or out of a module**: `from = docker_volume.data`, `to = module.storage.docker_volume.data`;
- switching from **count to for_each**: `from = docker_volume.data[0]`, `to = docker_volume.data["web"]`;
- renaming a **module** call.

Keep moved blocks in the code for a while, so every state that still has the old address gets updated, then remove them once nobody needs them.

## terraform state mv

For a one-off move in a single state, there is a command:

```text
$ terraform state mv docker_volume.data docker_volume.files
Move "docker_volume.data" to "docker_volume.files"
Successfully moved 1 object(s).
```

It changes state immediately, with no plan and no review, and only in the state you run it against. Prefer `moved` blocks for anything shared.

## Stopping management: removed blocks

Sometimes an object should **stay**, but Terraform should forget it, for example because another team or tool takes it over. Deleting the resource block would destroy it. Instead, replace the block with:

```hcl
removed {
  from = docker_volume.data

  lifecycle {
    destroy = false
  }
}
```

The plan says the resource "will no longer be managed by Terraform, but will not be destroyed". After apply, it is gone from state and still exists in reality.

The command equivalent is `terraform state rm ADDRESS`, which removes the entry immediately. Remember to delete the resource block too: if the block stays, the next plan tries to **create** the object again, and fails or makes a duplicate.

## Always plan afterwards

After any state change, run `terraform plan`. For a pure move or removal, you expect **no changes** to real infrastructure. Anything else means the move didn't match what you intended.

## Keep a backup

Before manual state commands, save a copy:

```text
terraform state pull > backup.tfstate
```

If something goes wrong, you have the exact state from before. With a remote backend that has versioning, you also have earlier versions there.

## Worked example

A team renames `docker_container.app` to `docker_container.web` and moves its data volume into a `storage` module. They add two `moved` blocks in the same pull request. The plan shows two "has moved to" lines and nothing to create or destroy. Reviewers approve, the pipeline applies, and `terraform state list` shows the new addresses. Six months later they delete the moved blocks.

## Try it

You need Terraform and Docker.

1. Create a `docker_volume` named `demo-data` and a `docker_network` named `app`. Apply, then run `terraform state list` and `terraform state show docker_volume.data`.
2. Rename the network block to `web` and add a `moved` block. Run `terraform plan` and find "has moved to". Apply.
3. Run `terraform state pull > backup.tfstate`.
4. Replace the volume block with a `removed` block with `destroy = false`. Plan, apply, and check with `docker volume ls` that the volume still exists.
5. Clean up: run `terraform destroy`, then `docker volume rm demo-data`.

## Common mistakes

- Renaming a resource block without a `moved` block, and destroying the object.
- Using `state rm` but leaving the resource block, so the next plan recreates it.
- Running `state mv` in one environment and forgetting the others. A `moved` block reaches them all.
- Skipping the plan after a state change.
- Making manual state changes without a backup.

## Key terms

- **state list / state show**: list addresses in state, or show one resource's attributes.
- **moved block**: records that an object has a new address.
- **removed block**: stops managing an object; with `destroy = false` it survives.
- **state mv / state rm**: immediate, unreviewed state changes.
- **Pure move**: a change of address with no change to real infrastructure.
