# References, attributes and implicit dependencies

A container must join a network, and the network does not exist yet. You never told Terraform "create the network first", yet it always does. The reason is a single line in the container block that **refers** to the network. References are how values flow between blocks, and they are also how Terraform decides the order of everything it does.

## Reference syntax

You refer to other parts of a configuration by name:

| What | Syntax | Example |
|---|---|---|
| A resource attribute | `TYPE.NAME.ATTRIBUTE` | `docker_network.app.id` |
| A data source attribute | `data.TYPE.NAME.ATTRIBUTE` | `data.docker_network.bridge.name` |
| An input variable | `var.NAME` | `var.env` |
| A local value | `local.NAME` | `local.name_prefix` |
| A module output | `module.NAME.OUTPUT` | `module.web.url` |

Note the small trap: locals are **declared** in a `locals` block (plural) but **referenced** as `local.NAME` (singular).

## References create implicit dependencies

When one block refers to another, Terraform knows the first needs the second. This is an **implicit dependency**: nobody wrote the order down; it follows from what each block uses.

- On create, the **referenced object comes first**: the network before the container that joins it.
- On destroy, the order reverses: the **referenced object goes last**, after everything that uses it.

Think of recipe steps that say "use the sauce from step 2": the order follows from what each step needs.

## The dependency graph and parallelism

From all the references, Terraform builds a **dependency graph**. Objects that do not depend on each other have no path between them, so Terraform works on them **in parallel**: by default up to **10** operations at a time. The `-parallelism=N` option on plan, apply and destroy changes that number.

You can print the graph with `terraform graph`. It writes the **DOT** format, a text format for graphs, which a tool such as Graphviz can turn into a picture:

```bash
terraform graph | dot -Tsvg > graph.svg
```

## Interpolation or a plain reference

Inside a string, `${ ... }` inserts a value: **string interpolation**.

```hcl
name = "${local.name_prefix}-web"
```

When the whole value is a single reference, write it plainly, without quotes or `${ }`:

```hcl
image = docker_image.nginx.image_id
```

`terraform fmt` even rewrites an interpolation-only string such as `"${docker_network.app.id}"` to the plain `docker_network.app.id`.

## Unknown values flow through

Some attributes are **known only after apply**, such as a new network's `id`. When another resource refers to one, that resource's plan shows the value as `(known after apply)` too. This is normal: Terraform passes the unknown value along and fills it in during apply, in graph order.

## Checking and exploring references

Because references are names, mistakes are caught early. A typo such as `docker_network.ap.id` makes `terraform validate` fail with "Reference to undeclared resource", naming the file and line, before any plan runs. The same check catches a misspelled variable or local.

To see what a reference holds, use `terraform console` in the working directory. Type `local.name_prefix` and it prints `"shop-dev"`; type `docker_network.app.id` before the network exists and it prints `(known after apply)`. After apply, the same reference prints the real ID from state. This is a quick way to check a long attribute path before you put it into configuration.

Implicit dependencies are the normal way to order things in Terraform. You get them for free just by using the values you need, and they stay correct when the configuration changes, because they come from the code itself. Explicit `depends_on` is only for the rare hidden dependency that no reference shows.

## Worked example

```hcl
locals {
  name_prefix = "shop-${var.env}"
}

resource "docker_network" "app" {
  name = "${local.name_prefix}-net"
}

resource "docker_image" "nginx" {
  name = "nginx:latest"
}

resource "docker_container" "web" {
  name  = "${local.name_prefix}-web"
  image = docker_image.nginx.image_id

  networks_advanced {
    name = docker_network.app.id
  }
}
```

The container refers to the image and the network; the image and the network refer to nothing. So `terraform apply` starts the network and the image **at the same time**, and starts the container only when both are complete:

```text
docker_network.app: Creating...
docker_image.nginx: Creating...
docker_network.app: Creation complete after 2s
docker_image.nginx: Creation complete after 5s
docker_container.web: Creating...
```

`terraform destroy` reverses it: the container goes first, then the network and the image together.

## Try it

You need Terraform and Docker.

1. Save the worked example with a `variable "env"` (default `"dev"`) and a `terraform` block requiring `kreuzwerker/docker` `~> 4.7`.
2. Run `terraform init`, then `terraform graph` and find the two arrows from the container.
3. Run `terraform apply` and watch the order of the "Creating..." lines.
4. In `terraform console`, type `docker_network.app.id` and `local.name_prefix`, then `exit`.
5. Change `name = docker_network.app.id` to `"${docker_network.app.id}"` and run `terraform fmt -diff`.
6. Clean up: run `terraform destroy` and watch the reverse order.

## Common mistakes

- Writing `locals.name_prefix` instead of `local.name_prefix`.
- Forgetting the `data.` prefix for data sources.
- Wrapping a single reference in `"${ }"` when a plain reference is enough.
- Adding `depends_on` where a reference already creates the dependency.
- Assuming Terraform creates resources in the order they appear in the files. It follows the graph, not the file.

## Key terms

- **Reference**: a name that points at a value elsewhere, such as `var.env` or `docker_network.app.id`.
- **Implicit dependency**: an order Terraform works out from a reference.
- **Dependency graph**: all resources and the dependencies between them.
- **Parallelism**: how many operations Terraform runs at once; 10 by default.
- **String interpolation**: `${ ... }` inside a string.
- **DOT**: the text graph format that `terraform graph` prints.
