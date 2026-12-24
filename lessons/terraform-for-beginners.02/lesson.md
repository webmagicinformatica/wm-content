# Production checklist and where to go next

Knowing Terraform's features is one thing; running it safely for real systems is another. The difference is mostly habits: where state lives, how changes are reviewed, how secrets are handled, and what happens when someone changes things by hand. This lesson turns those habits into a short checklist you can hold any Terraform setup against, then looks at where to take your skills next.

A pilot's pre-flight checklist is boring, short, and the reason flights land safely. This one works the same way.

## The production checklist

### State

- [ ] State is in a **remote backend** with **locking**, for example `s3` with `use_lockfile = true`, or HCP Terraform.
- [ ] The state store has **encryption** at rest, **versioning** and strict **access control**.
- [ ] There is **one state per environment and component**, such as `network-prod` and `app-prod`, so a mistake has a small blast radius.
- [ ] No state files in Git: `.gitignore` covers `*.tfstate*` and `.terraform/`.

### Versions

- [ ] `required_version` pins the Terraform version range.
- [ ] Every provider has a version constraint in `required_providers`.
- [ ] `.terraform.lock.hcl` is **committed**, and provider upgrades happen with `terraform init -upgrade` in a reviewed change.
- [ ] Every external module is pinned: `version` for registry modules, `?ref=` with a tag for Git.

### Changes

- [ ] Every change goes through a **pull request** that shows the **plan** output.
- [ ] Pipelines run `terraform fmt -check`, `terraform validate` and `terraform test` on each pull request.
- [ ] **Policy checks** block what must never happen, such as public storage.
- [ ] **No local applies to production**: production changes come from the pipeline or HCP Terraform, after review, with a manual confirmation.
- [ ] Inputs have **validation**, and important assumptions are written as **preconditions**, **postconditions** or **check** blocks.

### Secrets

- [ ] No secrets in `.tf` files or committed `.tfvars` files.
- [ ] Secrets stay out of **state and plan files** where providers allow it: **ephemeral** values and **write-only** arguments.
- [ ] Secrets come from a secrets manager such as **Vault**.
- [ ] Providers use **least-privilege, short-lived credentials**: OIDC workload identity or Vault dynamic secrets, not long-lived keys.
- [ ] Debug logs (`TF_LOG`) are off by default, and pipeline logs mask secrets.

### Operations

- [ ] Shared code lives in **small modules** with documentation, tests and **tagged releases**.
- [ ] **Drift detection** runs on a schedule, and drift is reconciled deliberately.
- [ ] Anything created by hand is **imported**, with import blocks, so Terraform knows about it.
- [ ] Temporary environments have a **destroy plan**: who removes them, and when.

You don't need every box ticked on day one. Start with state, versions and pull requests; they prevent the most expensive mistakes. Add the rest as the setup grows.

## Where to go next

### A cloud provider

Everything you've practised carries over to the big cloud providers. The **AWS**, **Azure** (`azurerm`) and **Google Cloud** (`google`) providers use the same language, the same workflow and the same state rules; what changes is the resource types and how each cloud authenticates. Pick the cloud you use at work, build a small network and a service with modules, and keep the checklist in mind.

### The Terraform Associate certification

The **HashiCorp Certified: Terraform Associate (004)** exam checks the foundations covered here: infrastructure as code concepts, the core workflow, configuration, modules, state, and HCP Terraform. It is a **one-hour, multiple-choice** exam that tests **Terraform 1.12**. Features added after 1.12, such as `terraform query`, action triggers or the `deprecated` argument, are newer than the exam's version, so read the official exam objectives before you book and practise with the version it covers.

### Policy as code

Sentinel, OPA and Terraform Policy let you turn your checklist into automatic checks. Learning one policy language is a natural next step once you work in a team.

### OpenTofu

**OpenTofu** is an open-source fork of Terraform. Its `tofu` command works much like `terraform`, with the same language and workflow, so the skills you have transfer directly. Check its documentation for where features differ.

## Worked example

A team holds its setup against the checklist. State is remote and locked, but the lock file isn't committed and two people still apply production from laptops. They commit the lock file, move production applies into the pipeline with a manual approval, and add a nightly drift check. Two weeks later, the drift check finds a hand-made firewall change, which they import and review.

## Try it

1. Copy the checklist into your project's documentation.
2. Tick what's already true for one of your configurations.
3. Pick the three unticked items with the highest risk and write them down as tasks.
4. Read the official Terraform Associate (004) exam objectives and mark the topics you want to review.
5. Clean up: destroy any practice infrastructure you no longer need.

## Common mistakes

- Treating the checklist as all-or-nothing and doing none of it.
- Pinning providers but not committing the lock file.
- Allowing "just this once" local applies to production.
- Studying for the exam on a much newer Terraform version without checking what it covers.
- Assuming OpenTofu and Terraform are identical in every feature.

## Key terms

- **Production checklist**: the habits that make Terraform safe for real systems.
- **Least privilege**: giving each identity only the access it needs.
- **Destroy plan**: a decision about who removes temporary infrastructure, and when.
- **Terraform Associate (004)**: HashiCorp's foundation certification for Terraform.
- **OpenTofu**: an open-source fork of Terraform with the `tofu` command.
