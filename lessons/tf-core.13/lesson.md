# Input variables: types, defaults and ways to set them

The same configuration should run a small web container in dev and a larger one in production, on different ports, with different names. Copying the files and editing numbers by hand is how environments drift apart. **Input variables** let one configuration take different values each time it runs, and Terraform has precise rules for where those values come from.

## The variable block

```hcl
variable "port" {
  type        = number
  description = "Published port for the web container"
  default     = 8080

  validation {
    condition     = var.port >= 1024 && var.port <= 65535
    error_message = "The port must be between 1024 and 65535."
  }
}
```

You use the value as `var.port`. A variable block can hold:

- `type`: the kind of value allowed, such as `string`, `number`, `bool`, or a complex type like `list(string)`. Terraform rejects values that cannot be converted.
- `default`: the value used when nothing else sets one.
- `description`: what the variable is for. Write one for every variable; it documents the configuration.
- `validation`: rules that reject bad values early (see below).
- `sensitive = true`: hide the value in plan and apply output.
- `nullable = false`: do not accept `null` as a value.
- `ephemeral = true`: the value is available during the run but never written to state or plan files.
- `deprecated` (since Terraform 1.15): a message shown as a warning when someone sets the variable, so you can retire it gently.

Terraform checks every value against the `type`. A word where a `number` is expected is rejected before anything runs, and where it is safe Terraform converts a value for you, for example the string `"8080"` to the number `8080`.

Think of variables as the blanks on a form, and of `.tfvars` files as forms already filled in for each environment.

## Required variables

A variable **without a default is required**. If no value is given, Terraform asks for it interactively. In automation with `-input=false`, it fails instead:

```text
Error: No value for required variable

The root module input variable "name_prefix" is not set, and has no default
value. Use a -var or -var-file command line argument to provide a value for
this variable.
```

## Ways to set a value

- **Environment variables** named `TF_VAR_` plus the variable name: `export TF_VAR_port=8081`.
- **`terraform.tfvars`** or **`terraform.tfvars.json`** in the working directory, loaded automatically.
- Any **`*.auto.tfvars`** or **`*.auto.tfvars.json`** file, also loaded automatically.
- **`-var-file=dev.tfvars`** on the command line, for files with other names.
- **`-var="port=8087"`** on the command line, for a single value.
- The **default** in the variable block, when nothing else is set.

## Precedence

When the same variable is set in several places, the **later source wins**. From lowest to highest:

1. Environment variables (`TF_VAR_port`)
2. `terraform.tfvars`
3. `terraform.tfvars.json`
4. `*.auto.tfvars` and `*.auto.tfvars.json` files, in **lexical** (alphabetical) order of file name
5. `-var` and `-var-file` options, **in the order they appear** on the command line

The default only applies when none of these sets a value.

## Validation

A `validation` block has a `condition` that must be true and an `error_message` shown when it is not. It is checked at the start of the run, before anything changes:

```text
Error: Invalid value for variable

  var.port is 80

The port must be between 1024 and 65535.
```

You can add several validation blocks to one variable; each is checked, and each failure shows its own message. Write messages that tell the person what to do, not just what went wrong: "The port must be between 1024 and 65535" is more useful than "Invalid port".

## Secrets and tfvars files

`.tfvars` files are often committed to Git, so **keep secrets out of them**. Pass secret values through `TF_VAR_` environment variables set by a pipeline's secret store, a secrets manager, or ephemeral variables, and mark such variables `sensitive`.

## Worked example

With `default = 8080`, each step below was run in the same folder, adding one source at a time and checking `var.port` in `terraform console`:

| Sources present | `var.port` |
|---|---|
| Only the default | 8080 |
| `TF_VAR_port=8081` | 8081 |
| plus `terraform.tfvars` with 8082 | 8082 |
| plus `terraform.tfvars.json` with 8083 | 8083 |
| plus `a.auto.tfvars` (8084) and `b.auto.tfvars` (8085) | 8085 |
| plus `-var-file=dev.tfvars` (8086) | 8086 |
| `-var-file=dev.tfvars -var=port=8087` | 8087 |
| `-var=port=8087 -var-file=dev.tfvars` | 8086 |

The last two lines show that on the command line, the **last option wins**.

## Try it

1. Save the `variable "port"` block above as `variables.tf` and run `terraform init`.
2. Run `echo 'var.port' | terraform console` and see 8080.
3. Run `export TF_VAR_port=8081` and check again; then create `terraform.tfvars` with `port = 8082` and check again.
4. Run `echo 'var.port' | terraform console -var=port=80` and read the validation error.
5. Clean up: `unset TF_VAR_port` and delete the folder.

## Common mistakes

- Thinking environment variables override files. `TF_VAR_` values have the **lowest** precedence of all the ways to set a value.
- Expecting `dev.tfvars` to load automatically. Only `terraform.tfvars` and `*.auto.tfvars` files do; others need `-var-file`.
- Forgetting that a variable without a default is required, and that `-input=false` turns the prompt into an error.
- Putting passwords in committed `.tfvars` files.

## Key terms

- **Input variable**: a named value set from outside the configuration, used as `var.NAME`.
- **Default**: the value used when nothing else is set; a variable without one is required.
- **tfvars file**: a file of variable values, such as `terraform.tfvars` or `dev.tfvars`.
- **TF_VAR_name**: an environment variable that sets the variable `name`.
- **Variable precedence**: the order that decides which value wins.
- **Validation block**: a condition and error message that reject bad values.
