# Ephemeral values and write-only arguments

`sensitive = true` hides a secret on screen, but Terraform still writes it to state and plan files. For a long time that was simply the price of managing secrets with Terraform. **Ephemeral values** and **write-only arguments** remove it: they let a secret pass through a run without ever being written down.

`sensitive` is a sealed envelope kept in the file; ephemeral is a message read aloud once and never written down.

## Ephemeral values

Since Terraform 1.10, a value can be **ephemeral**: it exists only while a run is in progress, and is **never stored in state or in plan files**.

Variables can be ephemeral:

```hcl
variable "api_token" {
  type      = string
  ephemeral = true
}
```

Outputs can be ephemeral too, but only in **child modules**, to pass an ephemeral value up to the caller. In the root module it fails: `Ephemeral outputs are not allowed in context of a root module`.

Because an ephemeral value must never be persisted, Terraform only allows it in places that aren't stored: **provider configuration**, other ephemeral values, ephemeral resources, and **write-only arguments**. Using one in a normal argument is an error:

```text
Error: Invalid use of ephemeral value

Ephemeral values are not valid for "input", because it is not a write-only
attribute and must be persisted to state.
```

## Ephemeral resources

An `ephemeral` block looks like a resource, but it fetches or generates something **for the duration of the run** and is then closed, leaving nothing in state:

```hcl
ephemeral "random_password" "db" {
  length = 20
}
```

Typical ephemeral resources generate a password, fetch a short-lived token, or read a secret from a secrets manager. You refer to them as `ephemeral.random_password.db.result`.

## Write-only arguments

Since Terraform 1.11, some resources have **write-only arguments**. Terraform sends the value to the provider, which passes it to the real system, but the value is **never stored** in state. They are usually named with a `_wo` suffix and come with a `_wo_version` companion:

```hcl
resource "vault_kv_secret_v2" "db" {
  mount = "secret"
  name  = "demo/db"

  data_json_wo = jsonencode({
    password = ephemeral.random_password.db.result
  })
  data_json_wo_version = 1
}
```

After apply, state shows `"data_json_wo": null`. Because Terraform can't compare a value it never stored, it can't tell when the secret changes. That is what the **version** is for: change `data_json_wo_version` from `1` to `2`, and the plan shows an in-place update that sends a new value. Leave it alone, and later plans report no changes, even though the ephemeral password is regenerated on every run.

Write-only arguments don't stop the provider from returning other, non-secret attributes; those are stored as usual. Only the write-only value itself is left out. You can confirm it by searching the state for the secret after an apply: it shouldn't appear anywhere.

## Provider support varies

Write-only arguments and ephemeral resources are features each provider adds resource by resource. Check a resource's documentation for `_wo` arguments, and the provider's documentation for an "Ephemeral Resources" section. If they aren't there yet, `sensitive` and well-protected state are still the fallback.

## Combining them

The pieces fit into a chain that keeps a secret out of state from end to end:

1. an **ephemeral** `random_password` generates a new password during the run;
2. a **write-only** argument, such as a database's password argument, sets it on the real system;
3. the same value goes, again through a write-only argument, into a **secrets manager**, where applications read it.

Terraform never writes the password anywhere. To rotate it, bump the `_wo_version` on both resources.

## sensitive vs ephemeral

- `sensitive`: hidden on screen; stored in state and plan files.
- `ephemeral`: never stored; allowed only in places that aren't persisted.

Use `sensitive` for values that must be in state, such as an attribute the provider returns. Use ephemeral values and write-only arguments wherever the provider supports them.

## Worked example

A team stored a generated database password with `random_password`, so it sat in state. They switch to `ephemeral "random_password"`, pass it to the database's write-only password argument and to `vault_kv_secret_v2` through `data_json_wo`, both with `_wo_version = 1`. The state no longer contains the password. A quarterly rotation is a one-line change of both versions to `2`.

## Try it

You need Terraform; a local test Vault server makes the last steps realistic.

1. Declare an `ephemeral "random_password"` and a `terraform_data` with `input` set to its result. Run `terraform validate` and read the error.
2. Declare an ephemeral variable and an ephemeral output in the root module. Read the error.
3. With a dev-mode Vault, write the password to `vault_kv_secret_v2` through `data_json_wo`. Apply, then search the state for the password.
4. Change the `_wo_version` and run `terraform plan`.
5. Clean up: run `terraform destroy` and stop the test server.

## Common mistakes

- Expecting `sensitive` to keep a value out of state; that needs ephemeral values.
- Passing an ephemeral value to a normal argument.
- Declaring an ephemeral output in the root module.
- Changing a write-only value without bumping its `_wo_version`, and expecting an update.
- Assuming every provider supports write-only arguments.

## Key terms

- **Ephemeral value**: exists only during a run; never in state or plan files.
- **Ephemeral resource**: fetches or generates a value for one run.
- **Write-only argument**: sent to the provider, never stored; usually `*_wo`.
- **_wo_version**: a companion argument to change to send a new write-only value.
- **sensitive**: hides values on screen, but still stores them.
