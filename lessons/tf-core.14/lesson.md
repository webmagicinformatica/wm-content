# Outputs and locals

After an apply, a script needs the address of the web server you just created. Elsewhere in the same configuration, the string `shop-dev` appears in six resource names, and someone has just mistyped it in the seventh. **Outputs** solve the first problem: they publish values from a configuration. **Locals** solve the second: they give a repeated expression one name.

## Output blocks

```hcl
output "url" {
  description = "Address of the web container"
  value       = "http://localhost:${var.port}"
}

output "container_name" {
  value = docker_container.web.name
}
```

An output block takes:

- `value`: any expression, such as an attribute, a string or a map;
- `description`: what the value is, for people and for documentation;
- `sensitive = true`: hide the value in the CLI output;
- `depends_on`: an extra dependency, rarely needed;
- `precondition` blocks: checks that must pass before the output is accepted.

A precondition on an output looks like this:

```hcl
output "url" {
  description = "Address of the web container"
  value       = "http://localhost:${var.port}"

  precondition {
    condition     = var.port != 80
    error_message = "Port 80 is reserved on this host."
  }
}
```

With `-var port=80`, the plan stops with "Module output value precondition failed" and your message, before anything changes.

Terraform prints outputs at the end of `terraform apply`, and stores them in **state**, so you can read them at any time afterwards.

## Reading outputs from the CLI

| Command | What it prints |
|---|---|
| `terraform output` | Every output, as `name = value` |
| `terraform output url` | One output, in HCL form, with quotes: `"http://localhost:8092"` |
| `terraform output -raw url` | One string output, with no quotes: ideal for scripts |
| `terraform output -json` | All outputs as JSON, with value, type and sensitive flag: ideal for tools |

For example, after applying a configuration that publishes an nginx container on port 8092:

```bash
curl "$(terraform output -raw url)"
```

returns the nginx welcome page.

## Sensitive outputs

A root module output whose value comes from a sensitive value **must** be marked `sensitive = true`; otherwise the plan fails with "Output refers to sensitive values". The output list then shows `db_password = <sensitive>`. Be aware that `terraform output -raw` and `-json` still print the real value, and the value is in state in plain text: `sensitive` hides, it does not encrypt.

## What outputs are for

- **Showing results** to the person who ran apply.
- **Scripts and tools** that need a value after apply.
- **Returning values from child modules**: a module's outputs are the only values its caller can read, as `module.NAME.OUTPUT`.
- **Sharing between configurations**: another configuration can read them with the `terraform_remote_state` data source, or through HCP Terraform workspace outputs.

## Locals

A `locals` block defines **named expressions** inside a module:

```hcl
locals {
  name_prefix = "shop-${var.env}"
  common_labels = {
    env        = var.env
    managed_by = "terraform"
  }
}

resource "docker_container" "web" {
  name  = "${local.name_prefix}-web"
  image = docker_image.nginx.image_id
}
```

You declare them in `locals` (plural) and use them as `local.NAME` (singular). Typical uses are naming conventions, common labels or tags, and any expression that would otherwise be repeated. A local can use variables, resource attributes, other locals and functions: any expression can be given a name. Change the naming rule in one place, and every resource that uses `local.name_prefix` follows.

## Variables, locals and outputs

| | Variables | Locals | Outputs |
|---|---|---|---|
| Direction | In, from outside | Inside only | Out, to the caller |
| Set by | Callers, tfvars, `-var` | The module itself | The module itself |
| Referenced as | `var.NAME` | `local.NAME` | `module.NAME.OUTPUT` (from a parent) |

Callers can never set a local. If a value should be changeable from outside, it is a variable; if it is derived inside, it is a local.

Think of a kitchen: variables are the ingredients you are handed, locals are your prepared mise en place, and outputs are the dishes you send out.

## Don't over-use locals

One level of indirection helps: `local.name_prefix` is clearer than repeating `"shop-${var.env}"`. Many levels hurt: a local built from a local built from another local forces readers to jump around the file. If a local is used only once, it may not need to exist.

## Worked example

A configuration takes `var.env` and `var.port`, builds `local.name_prefix` as `"shop-${var.env}"`, and names the container `"${local.name_prefix}-web"`. After `terraform apply`, Terraform prints:

```text
Outputs:

container_name = "shop-dev-web"
url = "http://localhost:8092"
```

A deployment script then runs `curl "$(terraform output -raw url)"` and gets the nginx welcome page. A dashboard tool reads `terraform output -json` instead.

## Try it

You need Terraform and Docker.

1. Write a configuration with `variable "env"` and `variable "port"`, a `locals` block with `name_prefix`, an nginx image and a container named `"${local.name_prefix}-web"` publishing `var.port`.
2. Add the two outputs above and run `terraform apply`.
3. Compare `terraform output url`, `terraform output -raw url` and `terraform output -json`.
4. Run `curl "$(terraform output -raw url)"`.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Using `terraform output NAME` in scripts and getting quotes around the value; use `-raw`.
- Believing `sensitive = true` keeps a value secret everywhere. `-raw`, `-json` and the state file still contain it.
- Trying to set a local from the command line. Only variables can be set from outside.
- Writing `locals.name` instead of `local.name`.

## Key terms

- **Output value**: a value a configuration or module publishes, stored in state.
- **terraform output -raw**: prints one string output without quotes.
- **terraform output -json**: prints all outputs as JSON.
- **Local value**: a named expression inside a module, used as `local.NAME`.
- **terraform_remote_state**: a data source that reads another configuration's outputs.
