# Module inputs, outputs and variable scope

A module is useful because it has a clear boundary. Values go in through **input variables**, values come out through **outputs**, and everything else stays inside. Understanding that boundary, which Terraform calls **scope**, explains most module errors beginners meet: a variable that "isn't declared", or a resource that "doesn't have that attribute".

A module is a vending machine: you can put in coins and press buttons, the inputs, and take what drops out, the outputs, but you can't reach inside.

## Inputs: the module's variables

A child module's `variable` blocks are its inputs. The caller sets them as arguments of the `module` block:

```hcl
module "web" {
  source = "./modules/web"

  name          = "demo-mod-web"
  external_port = 8090
}
```

A variable without a default is **required**: the caller must set it. A variable with a default is optional. Design inputs as you would any variable: give each a `type`, a `description`, a sensible default where one exists, and `validation` for rules the module depends on. A module with a few well-typed inputs is far easier to use than one with forty loosely typed ones.

## Outputs: the only way out

```hcl
output "url" {
  value = "http://localhost:${var.external_port}"
}
```

The caller reads it as `module.web.url`. Outputs are the **only** values the caller can read. Expose what callers need, such as IDs, names and URLs, and nothing more; every output becomes part of the module's contract. Once other configurations read an output, renaming or removing it is a breaking change for them, so a short list of deliberate outputs is easier to keep stable than a long list of accidental ones. Give each output a `description` too, so callers know what it holds without reading the module's resources.

## Scope

Variables, locals and resources are visible **only inside their own module**.

A child can't read the parent's variables. If the root module declares `var.env` and the child refers to `var.env` without declaring it, validation fails:

```text
Error: Reference to undeclared input variable

An input variable with the name "env" has not been declared.
```

The fix is to declare `variable "env"` in the child and pass it in: `env = var.env` in the `module` block.

The parent can't reach the child's resources directly either. `module.web.docker_container.this.name` fails with `Unsupported attribute`, because a module call exposes only its outputs. Add an output in the child instead.

## Passing data between modules

To give one module a value from another, pass an output into an input:

```hcl
module "network" {
  source = "./modules/network"
}

module "web" {
  source     = "./modules/web"
  network_id = module.network.id
}
```

This also creates the **dependency**: Terraform builds the network before anything in the web module that uses `network_id`. No `depends_on` is needed.

## Providers

Providers are the one thing that crosses the boundary without being passed explicitly, which is why they have their own rules.


By default, child modules **inherit** the default provider configurations from the root module, so a module with a `docker_container` uses the root's `docker` provider. Reusable modules should not contain `provider` blocks of their own; they declare which providers they need in `required_providers`.

To give a module a different, **aliased** provider configuration, pass it explicitly:

```hcl
module "web_remote" {
  source = "./modules/web"
  providers = {
    docker = docker.remote
  }
}
```

A module that needs more than one configuration of the same provider declares them with `configuration_aliases` in its `required_providers`.

## Sensitive values stay sensitive

If a child marks an output `sensitive = true`, the value keeps that marking when it crosses into the root. A root output that passes it on must also be marked sensitive; otherwise the plan fails with `Error: Output refers to sensitive values`. Remember that sensitive values are still stored in state.

## Worked example

A root module declares `var.env` and calls a network module and a web module. It passes `env = var.env` to both, and `network_id = module.network.id` to web. The web module exposes `url` and `container_name`, and nothing else. The root prints `module.web.url`. When the web module's internals change from one container to two, the root doesn't change at all.

## Try it

You need Terraform and Docker.

1. Create `modules/web` with `name` and `external_port` variables and a `url` output. Call it from the root and run `terraform init` and `terraform plan`.
2. Add an output in the child that uses `var.env` without declaring it. Run `terraform validate` and read the error. Then declare it and pass it in.
3. In the root, add an output with `module.web.docker_container.this.name`. Read the error, then expose the name as a module output instead.
4. Mark a child output `sensitive = true`, pass it to a root output without the flag, and run `terraform plan`.
5. Clean up: run `terraform destroy` if you applied.

## Common mistakes

- Expecting a child module to see the root's variables automatically.
- Reaching into a module's resources instead of adding an output.
- Exposing every attribute as an output "just in case".
- Putting `provider` blocks inside reusable modules.
- Adding `depends_on` between modules when passing an output already creates the order.

## Key terms

- **Input variable**: a module's variable, set by the caller.
- **Output**: a value a module exposes to its caller.
- **Scope**: where a name is visible; variables, locals and resources are visible only in their own module.
- **providers argument**: passes provider configurations, including aliases, to a module.
- **configuration_aliases**: declares the aliased providers a module expects.
