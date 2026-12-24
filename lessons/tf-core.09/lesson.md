# Provider requirements, version constraints and upgrades

A configuration has run happily for months. One morning a pipeline runs `terraform init` on a fresh machine, picks up a new major version of a provider, and the plan suddenly wants to change dozens of resources. Nobody changed the code. The cause is a missing or loose version constraint. This page shows how to write constraints that keep surprises out, and how to upgrade on your own schedule.

## The terraform block

Version requirements live in the `terraform` block:

```hcl
terraform {
  required_version = ">= 1.17, < 2.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.7"
    }
    random = {
      source  = "hashicorp/random"
      version = ">= 3.9"
    }
  }
}
```

- `required_version` limits which **Terraform** versions may run the configuration.
- `required_providers` gives each provider a **source** and a **version** constraint.

## Constraint operators

A constraint is one or more conditions separated by commas; a version must meet all of them.

| Operator | Meaning | Example |
|---|---|---|
| `=` (or none) | Exactly this version | `= 4.7.0` |
| `!=` | Any version except this one | `!= 4.6.1` |
| `>`, `>=`, `<`, `<=` | Comparisons | `>= 4.7, < 5.0` |
| `~>` | Pessimistic: only the **rightmost** number may grow | `~> 6.2` |

The `~>` operator needs care:

- `~> 6.2` allows 6.2, 6.3, 6.10 and any later **6.x**, but not 7.0.
- `~> 6.2.0` allows 6.2.0, 6.2.1 and any later **6.2.x**, but not 6.3.0.

Think of a constraint as a shopping note: "any 6-series from 6.2 up" instead of "whatever is on the shelf".

## Loose in modules, tighter in roots

- A **reusable module** is used by many configurations. Give it a **minimum** (`>= 4.7`) so it does not block callers from newer versions.
- A **root module**, the configuration you actually run, can be tighter (`~> 4.7`) because it decides what is deployed.
- In both cases the **dependency lock file** pins the **exact** version that init selected. Constraints say what is allowed; the lock file says what is used.

## Upgrading a provider safely

1. Read the provider's **changelog** and, for a major version, its **upgrade guide**.
2. Raise the constraint if the new version is outside it, for example from `~> 5.0` to `~> 6.0`.
3. Run `terraform init -upgrade` to select the new version and update the lock file.
4. Run `terraform plan` and look for **unexpected changes**: renamed arguments, new defaults, replacements.
5. Commit the configuration and the lock file together, through a pull request, so reviewers see the version change and its plan side by side.

Take one major version at a time. Jumping several major versions at once mixes many breaking changes into one plan, which makes surprises much harder to trace.

## Upgrading Terraform

1. Read the **upgrade notes** for the new version.
2. Change `required_version` if needed, and install the new binary everywhere: laptops, pipelines, dev containers.
3. Run `terraform version`: it prints the Terraform version and the version of every provider the folder uses.
4. Run `terraform plan` and check the result.

Be careful with mixed versions in a team: **state written by a newer Terraform version may not be readable by older ones**. Upgrade everyone together.

## Variables and locals in provider requirements

Since Terraform 1.17, a provider's version constraint can come from a variable or a local value:

```hcl
locals {
  docker_version = "~> 4.7"
}

terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = local.docker_version
    }
  }
}
```

This helps when one setting is shared by many configurations, for example a platform team that wants every project on the same provider line. Keep it simple and well known: someone reading `required_providers` should not have to hunt for the real constraint.

## Worked example

A root module asks for `~> 4.8` of the Docker provider, but the newest release is 4.7.0. `terraform init` stops with "no available releases match the given constraints ~> 4.8". Nothing is installed or changed. Changing the constraint to `>= 4.7, < 5.0` lets init select 4.7.0, and the lock file records it. Later, when a new release appears inside that range, a plain `terraform init` keeps 4.7.0; only `terraform init -upgrade` moves to the new one.

## Try it

1. In an empty folder, write a `terraform` block that requires `kreuzwerker/docker` with `version = "~> 4.8"` and run `terraform init`. Read the error.
2. Change the constraint to `~> 4.7` and run init again. Open `.terraform.lock.hcl` and find the version and constraint.
3. Change it to `~> 4.7.0` and run `terraform init -upgrade`. Check which version is selected.
4. Move the constraint into a `locals` block as shown above and run `terraform validate`.
5. Clean up: delete the folder.

## Common mistakes

- Reading `~> 6.2` as "6.2.x only". It allows any 6.x from 6.2; `~> 6.2.0` is the one that stops at 6.2.x.
- Pinning exact versions (`= 4.7.0`) in reusable modules, which forces every caller onto that one version.
- Expecting a constraint change to take effect without `terraform init -upgrade` when the lock file already has a version that satisfies it.
- Upgrading Terraform on one laptop only, then sharing state with teammates on an older version.
- Confusing `required_version` (Terraform itself) with a provider's `version`.

## Key terms

- **required_version**: the constraint on the Terraform version.
- **required_providers**: the source and version constraint of each provider.
- **Version constraint**: conditions such as `>= 4.7, < 5.0` that a version must meet.
- **Pessimistic constraint** (`~>`): only the rightmost given number may increase.
- **Upgrade guide**: a provider's notes for moving between major versions.
