# terraform init in depth: providers, the lock file and .terraform

Two engineers run the same configuration on the same day and get different plans. After some digging, the reason is a provider: one laptop has an older version, the other a newer one. `terraform init` and the dependency lock file exist to stop exactly this. This page looks at what init downloads, what it writes, and when you need to run it again.

## What init does with providers

When you run `terraform init`, Terraform reads the `required_providers` block:

```hcl
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.7"
    }
  }
}
```

For each provider it:

1. finds the provider in the registry by its **source address** (`kreuzwerker/docker` means `registry.terraform.io/kreuzwerker/docker`);
2. picks the **newest version that meets the constraints**, unless the lock file already names one;
3. downloads the plugin into `.terraform/providers/`, in a folder per host, namespace, type, version and platform.

```text
.terraform/
├── providers/registry.terraform.io/kreuzwerker/docker/4.7.0/linux_amd64/
└── modules/
.terraform.lock.hcl
```

## The dependency lock file

The first init writes **`.terraform.lock.hcl`** next to your configuration. It records, for each provider, the **exact version** selected, the constraint that was in force, and **checksums** (hashes) of the package:

```hcl
provider "registry.terraform.io/kreuzwerker/docker" {
  version     = "4.7.0"
  constraints = "~> 4.7"
  hashes = [
    "h1:HzzytbpOhZJuIsTJsxq0iN/mtrTkktS+goYm0+fBV9o=",
    ...
  ]
}
```

On every later init, Terraform **reuses the locked version** instead of looking for a newer one, and checks the download against the hashes. The output says so: "Reusing version 4.7.0 of kreuzwerker/docker from the dependency lock file".

**Commit the lock file to version control.** Then every laptop and every pipeline uses the same provider versions. Think of it as a shopping receipt: it says exactly which brand and size you bought, so the next shop buys the same.

The lock file covers **providers only**. Modules are not recorded in it; you pin them with their own version arguments.

## Upgrading: init -upgrade

To move to a newer provider version, run:

```bash
terraform init -upgrade
```

Terraform ignores the locked versions, picks the newest versions that still meet your constraints, downloads them and **updates the lock file**. Commit the changed lock file after you have checked the plan.

| | `terraform init` | `terraform init -upgrade` |
|---|---|---|
| Provider version | The one in the lock file | The newest allowed by the constraints |
| Lock file | Created if missing, otherwise kept | Updated |
| When | Every day, every pipeline | When you choose to upgrade |

## Hashes for other platforms

A registry install records an `h1:` hash for the platform you ran init on, plus `zh:` hashes of the published packages for every platform. Provider caches and mirrors check `h1:` hashes, so if teammates use another operating system or processor, add theirs:

```bash
terraform providers lock -platform=linux_amd64 -platform=darwin_arm64
```

## Modules and the backend

Init does more than providers:

- it installs **modules** called by `module` blocks into `.terraform/modules/`;
- it configures the **backend**, where state is stored. When you change the backend, `-migrate-state` copies existing state to the new place, and `-reconfigure` starts fresh without migrating.

## When to run init again

Run `terraform init` again after you:

- add a provider or change its constraint;
- add a module, or change a module's source or version;
- change the backend configuration.

Other commands notice when init is needed and tell you. Init is always safe to repeat.

## The plugin cache

Every working directory gets its own copy of each provider. To avoid downloading the same plugin many times, set a shared cache folder:

```bash
mkdir -p "$HOME/.terraform.d/plugin-cache"
export TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"
```

The cache folder must exist; Terraform does not create it.

## Try it

You need Terraform; the Docker provider does not need Docker to be running for these steps.

1. In an empty folder, save the `terraform` block above as `versions.tf` and run `terraform init`.
2. Look inside `.terraform/providers/` and open `.terraform.lock.hcl`.
3. Run `terraform init` again and read the "Reusing version" line.
4. Run `terraform init -upgrade` and compare the output.
5. Run `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64` and see more hashes in the lock file.
6. Clean up: delete the folder.

## Common mistakes

- Adding `.terraform.lock.hcl` to `.gitignore`. Commit it; it is what keeps versions the same everywhere. The `.terraform/` folder is the one to ignore.
- Expecting `terraform init` alone to pick up a newer provider. It reuses the locked version until you run `init -upgrade`.
- Thinking the lock file pins module versions. It records providers only.
- Forgetting to rerun init after adding a module or changing the backend.

## Key terms

- **Source address**: where a provider comes from, such as `kreuzwerker/docker` on `registry.terraform.io`.
- **.terraform/**: the folder where init stores providers and modules; not committed.
- **Dependency lock file**: `.terraform.lock.hcl`, the exact provider versions and their hashes; committed.
- **init -upgrade**: picks the newest allowed versions and updates the lock file.
- **terraform providers lock**: adds hashes for other platforms.
- **TF_PLUGIN_CACHE_DIR**: a shared folder that saves provider downloads across directories.
