# Modules: root and child modules and why to reuse

As configurations grow, the same patterns appear again and again: a web container with the same image, ports and labels; a network with the same naming rules; a database with the same backup settings. Copying blocks between files and projects works for a while, then the copies drift apart and every fix has to be made in five places. **Modules** are Terraform's way to package a set of resources once and use it many times.

A module is a flat-pack kit: the same kit builds a bookcase in every room, in the colour you choose.

## Every configuration is a module

A module is simply a folder of `.tf` files. The folder you run Terraform in is the **root module**. When the root module contains a `module` block, it calls a **child module**, which can itself call other modules. A typical root module for an application might call three children: network, web and database.

## Calling a module

```hcl
module "web" {
  source = "./modules/web"

  name          = "demo-mod-web"
  external_port = 8090
}

output "web_url" {
  value = module.web.url
}
```

- `source` says where the module's code is. Here it is a local folder; registries and Git work too.
- The other arguments are the module's **inputs**: they set the child module's variables.
- `module.web.url` reads one of the module's **outputs**.

Inside the child module, resources keep their own names. In the plan and in state, they get an address that starts with the module call:

```text
# module.web.docker_container.this will be created
# module.web.docker_image.this will be created
```

## Run init after adding a module

Terraform has to install modules before it can use them, even local ones. Adding or changing a `module` block without running `terraform init` fails:

```text
Error: Module not installed

This module is not yet installed. Run "terraform init" to install all modules
required by this configuration.
```

`terraform init` prints `- web in modules/web` and records the module in `.terraform/modules`. A local module is read in place, so later edits to its files are picked up at the next plan with no new init; init is needed again only when you add a module block or change its `source`.

## Why use modules

- **Reuse.** Write the pattern once, call it from every project or environment.
- **Consistent standards.** Naming, labels, security defaults and logging settings live in one place, so every copy follows them.
- **Encapsulation.** Callers set a few inputs and don't need to know every detail inside.
- **Smaller root configurations.** The root module reads like a list of components rather than hundreds of resource blocks.

## When not to

A module should add something: sensible defaults, a combination of resources, a standard. A module that wraps a **single resource** and passes every argument straight through adds a layer of indirection and nothing else. Readers now have to open two files to understand one resource, and every new provider argument has to be added to the module too. In that case, use the resource directly.

Good signs that a module is worth it: several resources that always go together, decisions you want made once, and inputs that are fewer and simpler than the resources underneath.

## Inputs and outputs are the contract

A child module can't see the caller's variables, and the caller can't reach the resources inside the child. Everything passes through the module's **variables** and **outputs**. That boundary is what makes a module safe to reuse: as long as its inputs and outputs stay the same, the inside can change without breaking callers. It also means a good module is designed from the outside in: decide what a caller needs to set and what they need back, and keep both lists short.

## Meta-arguments on module blocks

`count`, `for_each`, `depends_on` and `providers` all work on `module` blocks:

```hcl
module "web" {
  source   = "./modules/web"
  for_each = { blue = 8090, green = 8091 }

  name          = "demo-mod-${each.key}"
  external_port = each.value
}
```

This creates two complete copies of everything in the module, with addresses such as `module.web["blue"].docker_container.this`. The outputs become a map of module instances: `module.web["blue"].url`.

## Worked example

A team has three services, each with a hand-written container, image and port block, and each slightly different. They move the pattern into `modules/web` with inputs for the name and port and an output for the URL. The root module shrinks to three short `module` blocks. When the security team asks for a new label on every container, the change is made once in the module and appears in all three plans.

## Try it

You need Terraform and Docker.

1. Create `modules/web` with a `docker_image`, a `docker_container` named from a `name` variable, an `external_port` variable and a `url` output. Add a `versions.tf` requiring `kreuzwerker/docker`.
2. In the root, call it with `source = "./modules/web"`. Run `terraform plan` before `init` and read the error.
3. Run `terraform init`, then `terraform plan`, and find the `module.web.` addresses.
4. Add `for_each` with two entries and apply. Run `terraform state list`.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Forgetting `terraform init` after adding or changing a module block.
- Wrapping a single resource in a module that only passes arguments through.
- Trying to read a resource inside a module directly instead of through an output.
- Copying a module folder into each project instead of calling one shared source.
- Expecting resources in a module to keep their old addresses after moving them in. Use `moved` blocks.

## Key terms

- **Module**: a folder of Terraform configuration files.
- **Root module**: the folder where you run Terraform.
- **Child module**: a module called from another module with a `module` block.
- **source**: where a module's code comes from.
- **Module output**: a value a module exposes, read as `module.NAME.OUTPUT`.
