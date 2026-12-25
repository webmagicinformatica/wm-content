# Shared Terraform lessons (wave 9: CB45 Terraform: Zero to Pro; reused by the Terraform Associate course, row 46)

Wave 9 (24 Dec 2026) builds **Terraform: Zero to Pro** (`terraform-for-beginners`, CB45). The HashiCorp Terraform
Associate (004) Exam Prep course (`hashicorp-certified-terraform-associate`, row 46 of wm-lms
`docs/curriculum-resume.md`, next wave) reuses these lessons instead of writing its own (one lesson, one video, many
courses: README "One lesson, many courses").

**Rule:** before writing a new Terraform lesson, look here and in `lessons/` on `main`. If a key fits, list it in your
course (with your own `exam` tags) instead of writing a new one. If you need a shared lesson that isn't here, take the
next free number, add a row here in the same pull request, and merge it to `main` early. Shared lessons are written
course-neutral: no course name, no "in this course", no "in the lab", no exam domain names in the script; exam traps
go in the reading text's "Exam tips".

**Families and owners:**

| Family | Owner (writes it) | Scope |
|---|---|---|
| `tf-core.*` | CB45 Terraform: Zero to Pro | the Terraform CLI and workflow, providers, the configuration language, state, modules, import, testing, secrets, HCP Terraform |
| `core-iac.01`-`.03` | CB45 (library lessons planned in `library.json`) | why IaC, declarative vs imperative, choosing an IaC tool |

`core-iac.04` (state, drift and idempotency) and `core-iac.05` (modules, environments and reuse) stay unwritten:
`tf-core.25`-`.30` and `tf-core.31`-`.35` cover them for Terraform. Already written (reuse as written):
`core-iac.06` (IaC in a pipeline), `core-security.06` (secrets), `core-cicd.*`, `core-git.*`.

**Facts checked on 24 Dec 2026** (releases.hashicorp.com, developer.hashicorp.com, the Terraform changelogs,
registry.terraform.io): Terraform **1.17.3** is current (1.17.0 on 21 Oct 2026: variables and locals in provider
requirements, `-minimal-refresh`, Terraform Policy GA with `-policies`). 1.16.0 (26 Aug 2026): `import` blocks inside
modules, `terraform_data` `store` block. 1.15.0 (29 Apr 2026): `deprecated` on variables and outputs, `convert()`,
variables and locals in module `source` and `version`, `validate` checks the backend block. 1.14.0 (19 Nov 2025):
list resources and `terraform query` (`*.tfquery.hcl`), `action` blocks. Earlier: ephemeral values (1.10), write-only
arguments (1.11), S3 native locking with `use_lockfile` (DynamoDB locking deprecated). The **Terraform Associate
(004)** exam tests Terraform **1.12**: one hour, multiple choice, eight objectives (IaC with Terraform; Terraform
fundamentals; core workflow; configuration; modules; state management; maintaining infrastructure; HCP Terraform).
Licence: Terraform is under the Business Source License (BUSL 1.1) since 1.6 (Aug 2023); **OpenTofu** is the
MPL 2.0 fork under the Linux Foundation (1.13.x current); IBM completed its acquisition of HashiCorp in Feb 2025.
HCP Terraform Free: up to 500 managed resources, one concurrent run; the legacy free plan ended 31 Mar 2026.
Providers on 24 Dec: hashicorp/aws 6.75, azurerm 5.16, google 8.12, random 3.9, local 2.9, null 3.3, tls 4.4,
http 3.6, tfe 0.84, kreuzwerker/docker 4.7.

## Planned and written by CB45

The 004 objective each lesson covers is in brackets (for the exam course's `exam` tags).

| Key | Title | Minutes | 004 |
|---|---|---|---|
| `core-iac.01` | Why infrastructure as code | 6 | 1a, 1b |
| `core-iac.02` | Declarative vs imperative, provisioning vs configuration | 6 | 1a |
| `core-iac.03` | Choosing a tool: native templates vs Terraform vs CDK | 6 | 1b, 1c |
| `tf-core.01` | How Terraform works: Terraform core, providers and the workflow | 7 | 1c, 2b, 3a |
| `tf-core.02` | Terraform versions, the licence and OpenTofu | 6 | 1c |
| `tf-core.03` | The core workflow: init, validate, plan, apply and destroy | 7 | 3a-3f |
| `tf-core.04` | HCL syntax, files and terraform fmt | 6 | 3g |
| `tf-core.05` | terraform init in depth: providers, the lock file and .terraform | 6 | 2a, 3b |
| `tf-core.06` | Reading a plan: create, update in place, replace and destroy | 7 | 3d, 3e |
| `tf-core.07` | Destroying, targeting and replacing resources | 5 | 3f |
| `tf-core.08` | Providers: plugins, the Terraform Registry and provider tiers | 6 | 2b |
| `tf-core.09` | Provider requirements, version constraints and upgrades | 6 | 2a |
| `tf-core.10` | Configuring providers: credentials, aliases and multiple providers | 7 | 2c, 1c |
| `tf-core.11` | Resources and data sources | 6 | 4a |
| `tf-core.12` | References, attributes and implicit dependencies | 6 | 4b, 4f |
| `tf-core.13` | Input variables: types, defaults and ways to set them | 7 | 4c |
| `tf-core.14` | Outputs and locals | 5 | 4c |
| `tf-core.15` | Complex types: lists, maps, sets, objects and tuples | 6 | 4d |
| `tf-core.16` | Expressions: conditionals, for expressions and splats | 7 | 4e |
| `tf-core.17` | Built-in functions and terraform console | 6 | 4e |
| `tf-core.18` | count and for_each: many resources from one block | 7 | 4e |
| `tf-core.19` | Dynamic blocks | 5 | 4e |
| `tf-core.20` | Explicit dependencies: depends_on and the dependency graph | 5 | 4f |
| `tf-core.21` | The lifecycle block: create_before_destroy, prevent_destroy, ignore_changes and replace_triggered_by | 6 | 4f |
| `tf-core.22` | Custom conditions: validation, preconditions, postconditions and check blocks | 7 | 4g |
| `tf-core.23` | Provisioners, terraform_data and why they are a last resort | 5 | 4a |
| `tf-core.24` | What Terraform state is and why it matters | 6 | 2d |
| `tf-core.25` | The local backend and the state file | 5 | 6a |
| `tf-core.26` | Remote state: the backend block, S3, azurerm, gcs and HCP Terraform | 7 | 6c |
| `tf-core.27` | State locking | 5 | 6b |
| `tf-core.28` | Inspecting and changing state: state commands, moved and removed blocks | 7 | 7b |
| `tf-core.29` | Drift: refresh-only plans and reconciling changes | 6 | 6d |
| `tf-core.30` | Modules: root and child modules and why to reuse | 6 | 5c |
| `tf-core.31` | Module sources and versions: local paths, the registry and Git | 6 | 5a, 5d |
| `tf-core.32` | Module inputs, outputs and variable scope | 6 | 5b |
| `tf-core.33` | Writing good modules: structure, documentation and versioning | 6 | 5d |
| `tf-core.34` | Environments: CLI workspaces vs separate configurations | 6 | 6c, 8c |
| `tf-core.35` | Importing existing infrastructure: import blocks and generated configuration | 7 | 7a |
| `tf-core.36` | Debugging Terraform with TF_LOG | 5 | 7c |
| `tf-core.37` | Testing configurations with terraform test | 7 | 3c, 4g |
| `tf-core.38` | Sensitive data in Terraform: sensitive values and what ends up in state | 6 | 4h |
| `tf-core.39` | Ephemeral values and write-only arguments | 6 | 4h |
| `tf-core.40` | Secrets from HashiCorp Vault with the Vault provider | 6 | 4h |
| `tf-core.41` | HCP Terraform: organizations, projects and workspaces | 7 | 8a, 8c |
| `tf-core.42` | HCP Terraform workflows: CLI-driven, VCS-driven and API-driven runs | 7 | 8a, 8d |
| `tf-core.43` | HCP Terraform collaboration and governance: teams, variable sets, registry and policy | 7 | 8b |

## Planned and written by CB46 (Terraform Associate 004 Exam Prep)

Exam-only lessons for `hashicorp-certified-terraform-associate` (25 Dec 2026). They may name the 004 exam and its
objectives; they never name a course. The course reuses all 43 `tf-core.*` lessons above, plus
`core-iac.01`-`.03`, `core-security.06` and `core-exam.01/.02/.04/.06/.07/.08`.

| Family | Owner (writes it) | Scope |
|---|---|---|
| `tf-assoc.*` | CB46 Terraform Associate (004) Exam Prep | the 004 exam: format, version scope, CLI review, traps, HCP Terraform extras, final review |

| Key | Title | Minutes | 004 |
|---|---|---|---|
| `tf-assoc.01` | The Terraform Associate (004) exam: eight objectives in one hour | 5 | all |
| `tf-assoc.02` | What the 004 exam tests: Terraform 1.12, HCP Terraform and what changed from 003 | 6 | 1c, 2a, 3a, 8a |
| `tf-assoc.03` | HCP Terraform for the exam: integrations, run triggers, health and dynamic credentials | 7 | 8a-8d |
| `tf-assoc.04` | The Terraform CLI for the exam: every command and flag you should know | 7 | 3, 6d, 7a, 7b |
| `tf-assoc.05` | Exam traps across the objectives: twenty statements, true or false | 7 | all |
| `tf-assoc.06` | Final review: one page per objective and your last week | 6 | all |
