# Terraform versions, the licence and OpenTofu

A colleague sends you a configuration that works on their laptop. On yours, `terraform init` stops with "Unsupported Terraform Core version". Another team says they have moved to "tofu" and asks whether your files will still work. Both questions come down to three things: how Terraform is versioned, how it is licensed, and what OpenTofu is.

## How Terraform is released

Terraform has been on the **1.x** line since 2021, when 1.0 came out. Before that came the 0.x releases, starting with 0.1 in 2014.

- A new **minor version** (1.15, 1.16, 1.17) arrives a few times a year and adds features.
- **Patch releases** (1.17.1, 1.17.2, 1.17.3) come between them and fix bugs.
- The 1.x line keeps **backward compatibility for configuration**: files written for an earlier 1.x release keep working on later ones.

In December 2026 the current version is **Terraform 1.17** (1.17.3). Check the release notes before you upgrade, because new versions add features that older ones do not understand.

## Pinning the version with required_version

A configuration can say which Terraform versions may run it, in the `terraform` block:

```hcl
terraform {
  required_version = "~> 1.17"
}
```

`~> 1.17` allows 1.17 and any later 1.x release, but not 2.0. If someone runs the configuration with a version outside the range, Terraform stops with an "Unsupported Terraform Core version" error before doing anything. `required_version` does not install Terraform for you; it only refuses to run with the wrong one.

## The licence change

Up to and including 1.5, Terraform was published under the **Mozilla Public License 2.0 (MPL 2.0)**, an open source licence. Since **Terraform 1.6 (August 2023)**, it is published under the **Business Source License 1.1 (BUSL 1.1)**.

What that means in practice:

- Using Terraform to manage **your own infrastructure**, at work or at home, is allowed.
- Building a **competing hosted Terraform product** and offering it to others is restricted.
- Most teams that simply use Terraform notice no difference in daily work.

Think of a recipe book that changed its copying rules. Cooking at home is fine. Selling the same book as your own service is not. And some cooks made a free edition from the older copy.

## OpenTofu

That free edition is **OpenTofu**: a community fork of Terraform 1.5, released under MPL 2.0 and run by the **Linux Foundation**. It has its own releases, its own registry and its own command, `tofu`. In December 2026 its current line is 1.13.

- Most configurations work in both tools: the language, providers and workflow are the same ideas.
- Newer features differ, because each project now adds its own.
- The commands match: `tofu init`, `tofu plan`, `tofu apply`.

| | Terraform | OpenTofu |
|---|---|---|
| Licence | BUSL 1.1 | MPL 2.0 |
| Run by | HashiCorp, part of IBM | The Linux Foundation |
| Command | `terraform` | `tofu` |
| Current line (Dec 2026) | 1.17 | 1.13 |

## HashiCorp and IBM

HashiCorp, the company that makes Terraform, became part of **IBM in February 2025**. Terraform, **HCP Terraform** (the hosted service) and **Terraform Enterprise** (the self-hosted version) continue as products.

## Installing and switching versions

- **Official packages and binaries** from HashiCorp, for your operating system's package manager or as a download.
- **Version managers** such as `tfenv`, which install several versions side by side and switch between them per project.
- A **dev container** that pins the version, so everyone who opens the repository gets exactly the same Terraform.

## Worked example: a version mismatch

Your configuration says `required_version = "~> 1.17"`. A teammate still has Terraform 1.16 installed. When they run `terraform init`, Terraform stops with "Unsupported Terraform Core version" and names the version it found. Nothing has been changed. They install 1.17 (or run `tfenv use` with the right version), check with `terraform version`, and run init again.

## How to decide between Terraform and OpenTofu

Follow your organisation's policy. Some organisations standardise on Terraform and HCP Terraform; others choose OpenTofu for its open source licence. The skills transfer either way: blocks, providers, state, plans and modules work the same.

## Try it

1. Run `terraform version` and note the version.
2. In an empty folder, create `main.tf` with a `terraform` block and `required_version = ">= 99.0"`.
3. Run `terraform init` and read the "Unsupported Terraform Core version" error.
4. Change the constraint to `"~> 1.17"` (or one that matches your version) and run `terraform init` again.
5. Clean up: delete the folder.

## Common mistakes

- Thinking the BUSL forbids using Terraform at work. Managing your own infrastructure is allowed; offering a competing hosted Terraform product is restricted.
- Believing `required_version` installs or upgrades Terraform. It only refuses to run with a version outside the constraint.
- Assuming OpenTofu is just a new name for Terraform. It is a separate fork with its own releases and registry, and newer features differ.
- Upgrading Terraform without reading the release notes, then finding that teammates on an older version can no longer work with the same files.

## Key terms

- **Minor version**: a release such as 1.17 that adds features.
- **Patch release**: a release such as 1.17.3 that fixes bugs.
- **required_version**: the constraint in the `terraform` block that limits which Terraform versions may run a configuration.
- **BUSL 1.1**: the Business Source License, Terraform's licence since 1.6.
- **MPL 2.0**: the Mozilla Public License, Terraform's licence before 1.6 and OpenTofu's licence.
- **OpenTofu**: the Linux Foundation fork of Terraform, run with the `tofu` command.
