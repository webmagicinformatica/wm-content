# What the 004 exam tests: Terraform 1.12, HCP Terraform and what changed from 003

Terraform moves quickly. By late 2026 the current release is 1.17, with features that did not exist two years earlier. An exam can't chase every release, so each version of the Terraform Associate exam is tied to one Terraform version. For **004**, that version is **Terraform 1.12**. Knowing where that line falls saves you from two mistakes: studying features the exam never asks about, and answering with old habits the exam now treats as legacy.

## The version line: Terraform 1.12

HashiCorp's certification page says the 004 exam tests Terraform 1.12 and includes HCP Terraform. Answer every question the way Terraform 1.12 behaves.

Features that arrived **up to 1.12** are fair game:

| Release | Feature you may be asked about |
|---|---|
| 1.5 | `import` blocks with `terraform plan -generate-config-out`, and `check` blocks |
| 1.6 | `terraform test` with `.tftest.hcl` files |
| 1.7 | `removed` blocks, and mocks in `terraform test` |
| 1.10 | ephemeral values: ephemeral variables, outputs and resources that are never stored in state |
| 1.11 | write-only arguments, and native S3 state locking with `use_lockfile = true` |

Features that arrived **after 1.12** are useful at work but are not what the questions are about. Examples: list resources and `terraform query` (1.14), `action` blocks (1.14), the `deprecated` argument on variables and outputs (1.15), `import` blocks inside child modules (1.16), and Terraform Policy (1.17). If an option depends on one of these, it is unlikely to be the answer.

## What changed from 003 to 004

004 regroups the content into eight objectives (003 had nine) and, in HashiCorp's own list of differences, adds four new topics:

- **4f** Define resource dependencies in configuration: HashiCorp names `depends_on` and the `create_before_destroy` lifecycle rule as the new part (implicit dependencies through references were already tested).
- **4g** Validate configuration using custom conditions: variable `validation`, `precondition`, `postcondition` and `check` blocks.
- **4h** Understand best practices for managing sensitive data, including secrets management with Vault: the new part is **ephemeral values and write-only arguments**.
- **8c** Describe how to organize and use HCP Terraform **workspaces and projects**.

003 already had a Terraform Cloud objective; in 004 the HCP Terraform objective has four sub-objectives: creating infrastructure, collaboration and governance, workspaces and projects, and the integration with the CLI.

## Names: what the exam calls things

| Today's name | What you may see in older material |
|---|---|
| **HCP Terraform** | Terraform Cloud (renamed in April 2024) |
| **Terraform Enterprise** | the self-hosted edition, same name as before |
| **Terraform Community Edition** | "Terraform open source" or "Terraform OSS" |
| **the `cloud` block** | the `remote` backend for HCP Terraform |

Terraform has been released under the Business Source License (BUSL 1.1) since version 1.6. **OpenTofu** is the open-source fork, with its own `tofu` command. The exam is about Terraform, so read every question as a Terraform question.

## Old habits the exam treats as legacy

| Legacy | Current way |
|---|---|
| `terraform taint` and `untaint` | `terraform apply -replace=ADDRESS` |
| `terraform refresh` | `terraform plan -refresh-only` and `terraform apply -refresh-only` |
| `terraform state mv` for refactoring | a `moved` block (the command still works) |
| `terraform state rm` to stop managing an object | a `removed` block (the command still works) |
| `terraform import` one object at a time | `import` blocks, reviewed in a plan (the command still works) |
| DynamoDB table for S3 state locking | `use_lockfile = true` on the `s3` backend |

All of these still work in 1.12 (DynamoDB locking is deprecated but still works). But when a question asks for the **recommended** way, the right column is the answer.

## Worked example: reading an option through the version line

A question asks how to replace one misbehaving virtual machine without changing its configuration. The options are `terraform taint`, `terraform apply -replace`, `terraform refresh` and a `moved` block. `refresh` only updates state, and `moved` renames an address, so both are out. `taint` would work but is the legacy route. The recommended answer is `terraform apply -replace=ADDRESS`, which shows the replacement in the plan before anything happens.

## Try it

1. In a working directory with Terraform 1.12 installed, run `terraform version`.
2. Run `terraform -help` and look for `taint` and `refresh` in the list of other commands.
3. Run `terraform plan -help` and find `-replace` and `-refresh-only`.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- Answer with Terraform 1.12 behaviour; a feature from a later release is a hint that an option is wrong.
- "Recommended" or "best practice" in a question points to `-replace`, `-refresh-only`, `moved`, `removed` and `import` blocks.
- Expect HCP Terraform, not Terraform Cloud, in the wording.
- `depends_on` and `create_before_destroy`, custom conditions, ephemeral values and write-only arguments, and HCP Terraform projects are new in 004: give them extra practice.

## Key terms

- **Exam version**: the numbered edition of an exam (003, 004) tied to one product version.
- **HCP Terraform**: HashiCorp's hosted service for running Terraform as a team, formerly Terraform Cloud.
- **Legacy command**: a command that still runs but has a recommended replacement.
- **BUSL 1.1**: the Business Source License Terraform has used since version 1.6.
