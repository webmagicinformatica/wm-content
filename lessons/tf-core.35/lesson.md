# Importing existing infrastructure: import blocks and generated configuration

Not everything starts in Terraform. Resources get created by hand in a console during an incident, by a script, by another tool, or long before the team adopted Terraform at all. To manage them with Terraform from now on, without destroying and recreating them, you **import** them: Terraform records the existing object in state under a resource address, and your configuration describes it from then on.

Importing is adding an existing building to the architect's drawings, so all future work goes through the plans.

## Import blocks

Since Terraform 1.5, the recommended way is an `import` block:

```hcl
import {
  to = docker_volume.data
  id = "demo-imp-data"
}
```

- `to` is the resource address the object will have.
- `id` is the object's identifier in the provider's terms. Each resource type's documentation gives the **import ID format**: a name for some types, a full ID or a combined string for others. A Docker network, for example, is imported by its full network ID, not its name.

An import block is part of the configuration, so the import is **planned and reviewed** like any other change:

```text
# docker_volume.data will be imported
Plan: 1 to import, 0 to add, 0 to change, 0 to destroy.
```

Nothing happens until `terraform apply`, which reports `1 imported`. After that, the import block has done its job and can be removed, or kept as a record.

Import blocks also accept `for_each`, so one block can import a whole set of similar objects:

```hcl
import {
  for_each = var.names
  to       = docker_volume.this[each.key]
  id       = "demo-imp-${each.key}"
}
```

Since Terraform 1.16, import blocks can also live **inside modules**, so a module can adopt its own existing objects.

## Generating configuration

Writing the resource block by hand for an existing object is tedious. With import blocks, Terraform can write a starting point for you:

```text
terraform plan -generate-config-out=generated.tf
```

For every import block that has no matching resource block, Terraform asks the provider for the object's current values and writes a resource block into `generated.tf`:

```hcl
# __generated__ by Terraform from "demo-imp-data"
resource "docker_volume" "data" {
  driver      = "local"
  driver_opts = {}
  name        = "demo-imp-data"
}
```

Terraform warns that config generation is experimental and asks you to review the file. Treat it as a draft: remove arguments that just restate defaults, replace hard-coded values with variables or references, and move the block into your normal files. The option works only with import blocks.

## The terraform import command

The older command does the same job in one step:

```text
terraform import docker_network.app NETWORK_ID
```

Two differences matter:

- It needs the **resource block written first**. Without it, the command fails: `resource address "docker_network.app" does not exist in the configuration`.
- It changes **state immediately**, with no plan and no review, and only in the state you run it against.

Prefer import blocks for anything shared; the command is fine for a quick one-off.

## Some imports are lossy

A provider can only read back what the real system reports. For some resource types, imported state lacks values that were set at creation, and a later plan proposes changes or even replacement. Docker containers are an example: environment variables, ports and volumes can differ after import and force a replacement. Always read the first plan after an import carefully. Volumes and networks, by contrast, import cleanly: after importing a hand-made Docker network with its full ID and a matching resource block, the plan reports no changes. When a type is known to be lossy, it can be simpler to let Terraform create a fresh object and retire the old one in a planned window.

## Finding objects to import

Since Terraform 1.14, `terraform query` can search real infrastructure using **list resources** that some providers offer, defined in `.tfquery.hcl` files. It lists matching objects and can generate configuration for them, which helps when there are many objects to adopt.

## The goal: no changes

The import is finished when `terraform plan` reports **No changes**: state, configuration and reality agree. Until then, adjust the configuration, not the object.

## Worked example

A team has three Docker volumes created by hand. They write one import block with `for_each` over the three names, run `terraform plan -generate-config-out=generated.tf`, tidy the generated block into a single `for_each` resource, and apply. The plan said `3 to import`, the apply said `3 imported`, and the next plan reports no changes.

## Try it

You need Terraform and Docker.

1. Run `docker volume create demo-imp-data`.
2. Write an import block for `docker_volume.data` with that ID, in a configuration requiring `kreuzwerker/docker`. Run `terraform init`.
3. Run `terraform plan -generate-config-out=generated.tf` and read the file.
4. Run `terraform apply`, then `terraform plan`, and confirm no changes.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Running `terraform import` before writing the resource block.
- Guessing the import ID instead of reading the resource type's documentation.
- Committing generated configuration without reviewing it.
- Using `-generate-config-out` with the import command; it only works with import blocks.
- Applying after an import without reading the plan, when it proposes a replacement.

## Key terms

- **Import**: recording an existing object in state under a resource address.
- **import block**: a planned, reviewed import, with `to` and `id`.
- **Import ID**: the provider-specific identifier of the object.
- **-generate-config-out**: writes resource blocks for import blocks that have none.
- **terraform import**: the older command that changes state immediately.
