# Resources and data sources

You need a container attached to a network that already exists: another team created it, and you must not change it. You do not want Terraform to manage that network, but you do need its name and ID. Terraform has two kinds of blocks for exactly this split: **resources** for things you build, and **data sources** for things you only look up.

## Resource blocks

A **resource** block declares an object that Terraform **creates, updates and deletes**:

```hcl
resource "docker_container" "web" {
  name  = "demo-web"
  image = docker_image.nginx.image_id
}
```

The form is `resource "TYPE" "NAME" { ... }`. The type comes from a provider; the name is your local name. Together they make the address, `docker_container.web`. Every resource is recorded in state, and Terraform owns its life cycle: change the block and Terraform updates or replaces the object; remove the block and Terraform destroys it.

## Data blocks

A **data** block reads an existing object, or a computed value, **without managing it**:

```hcl
data "docker_network" "bridge" {
  name = "bridge"
}
```

The form is `data "TYPE" "NAME" { ... }`, and you reference it as `data.TYPE.NAME.ATTRIBUTE`, for example `data.docker_network.bridge.id`. Terraform never creates, changes or deletes the object behind a data source. If it does not exist, the plan fails.

Typical data sources include:

- the latest **machine image** that matches a filter;
- an existing **network** or subnet created by another team;
- the **current account** or caller identity Terraform is running as;
- a **DNS zone**;
- a **secret** from a secrets manager (with care: the value ends up in state).

Think of it this way: a resource is something you build; a data source is something you look up in the phone book.

| | Resource | Data source |
|---|---|---|
| Block | `resource "TYPE" "NAME"` | `data "TYPE" "NAME"` |
| Reference | `TYPE.NAME.attr` | `data.TYPE.NAME.attr` |
| Terraform | Creates, updates, deletes | Reads only |
| Plan symbols | `+`, `~`, `-/+`, `-` | `<=` when read during apply |

## Arguments and attributes

- **Arguments** are what you **set** in a block: `name = "demo-web"`.
- **Attributes** are what you can **read** from a resource or data source. They include the arguments you set, plus **computed** values the provider fills in, such as `id`.

The provider's documentation lists both for each type. An attribute that is computed shows as `(known after apply)` in a plan until the object exists.

## When data sources are read

- If all of a data source's arguments are **known at plan time**, Terraform reads it **during plan**. The values are available immediately.
- If an argument depends on something **known only after apply**, such as the ID of a resource being created in the same run, Terraform reads it **during apply** and the plan shows `<= read`.

Prefer data sources whose inputs are known up front: they make plans more complete and easier to review.

Either way, a data source's result is stored in **state**, like a resource's attributes. That is why reading a secret through a data source puts the secret in state.

## Meta-arguments

Besides the provider's own arguments, every resource accepts **meta-arguments** that Terraform itself understands:

- `depends_on`: an extra, explicit dependency;
- `count` and `for_each`: several instances from one block;
- `provider`: choose an aliased provider configuration;
- `lifecycle`: change how Terraform creates, replaces and protects the object.

Separate from the meta-arguments, `provisioner` and `connection` blocks run scripts, as a last resort.

## Worked example

```hcl
data "docker_network" "bridge" {
  name = "bridge"
}

resource "docker_image" "nginx" {
  name = "nginx:1.29"
}

resource "docker_container" "web" {
  name  = "demo-web"
  image = docker_image.nginx.image_id

  networks_advanced {
    name = data.docker_network.bridge.name
  }
}

output "network_driver" {
  value = data.docker_network.bridge.driver
}
```

The plan shows two resources to add; the data source was already read, because its only argument was known. After apply, `terraform state list` shows three entries: `data.docker_network.bridge`, `docker_container.web` and `docker_image.nginx`. The output prints `network_driver = "bridge"`. `terraform destroy` removes two resources, and the bridge network is untouched, because Terraform never managed it.

## Try it

You need Terraform and Docker.

1. Save the worked example with a `terraform` block requiring `kreuzwerker/docker` `~> 4.7`.
2. Run `terraform init` and `terraform plan`. Count the resources to add.
3. Apply, then run `terraform state list` and `terraform output`.
4. Change the data source's `name` to `does-not-exist` and run `terraform plan`. Read the "Could not find docker network" error, then change it back.
5. Clean up: run `terraform destroy` and check that `docker network ls` still shows `bridge`.

## Common mistakes

- Using a resource block for something another team owns. Terraform will try to manage it, and may change or delete it.
- Forgetting the `data.` prefix in a reference to a data source.
- Expecting a data source to create the object if it is missing. It only reads.
- Mixing up arguments (you set them) and attributes (you read them, including computed ones like `id`).
- Thinking data sources stay out of state. Their results are stored there too.

## Key terms

- **Resource**: an object Terraform creates, updates and deletes.
- **Data source**: an existing object or value Terraform reads without managing it.
- **Argument**: a value you set in a block.
- **Attribute**: a value you can read, including computed ones.
- **Computed attribute**: a value the provider fills in, such as `id`.
- **Meta-argument**: an argument Terraform itself understands on every resource, such as `count` or `lifecycle`.
