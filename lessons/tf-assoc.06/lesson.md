# Final review: one page per objective and your last week

A week before the exam, you don't need more material. You need to check what you already know against the eight objectives, fix the gaps, and arrive rested. This page gives a short summary for each objective of the Terraform Associate (004) exam, then a seven-day plan that uses both practice exams.

## One page per objective

**1. Infrastructure as Code with Terraform**
- IaC defines infrastructure in versioned, reviewable code, so environments are repeatable and changes are traceable.
- Terraform is declarative: you describe the end state and Terraform works out the steps.
- One workflow covers many clouds and services, because providers translate the same language into each platform's API.

**2. Terraform fundamentals**
- Providers are plugins installed by `terraform init` from a source address such as `hashicorp/aws`, with version constraints like `~> 6.0`.
- `.terraform.lock.hcl` records the exact provider versions and checksums; commit it. `init -upgrade` updates it.
- State maps your configuration to real objects and stores their attributes, including secrets; several providers, and aliases of one provider, can share a configuration.

**3. Core Terraform workflow**
- Write, `init`, `validate`, `plan`, `apply`, `destroy`; `fmt` keeps style consistent and `fmt -check` fits CI.
- Read the plan symbols: `+` create, `~` update in place, `-/+` replace, `-` destroy.
- `plan -out` then `apply` with the file applies exactly the reviewed plan; `-replace` replaces one object.

**4. Terraform configuration**
- `resource` blocks manage objects; `data` blocks read existing ones. References create implicit dependencies; `depends_on` covers hidden ones.
- Variables have types, defaults, `validation` and `sensitive`; outputs expose values; locals name expressions. Complex types: list, map, set, object, tuple.
- Expressions and functions, `count`, `for_each` and `dynamic` blocks make configuration flexible; preconditions, postconditions and `check` blocks validate it; secrets come from Vault, with ephemeral values and write-only arguments keeping them out of state.

**5. Terraform modules**
- Sources: local paths, the registry (with `version`), Git (with `?ref=`) and others; `init` downloads them.
- A module's variables are its inputs; the caller reads only its outputs.
- Pin versions, and change module versions deliberately.

**6. Terraform state management**
- The local backend writes `terraform.tfstate` in the working directory.
- Remote backends (`s3`, `azurerm`, `gcs`), and HCP Terraform through the `cloud` block, share state; locking prevents two runs writing at once; the backend block can't use variables.
- Drift: `-refresh-only` updates state to match reality; a normal apply puts reality back to the configuration.

**7. Maintain infrastructure**
- `import` blocks (with `-generate-config-out`) or `terraform import` bring existing objects under management.
- `state list`, `state show` and `show -json` inspect state; `moved` and `removed` blocks refactor it.
- `TF_LOG` sets the log level, `TF_LOG_PATH` writes a file, `TF_LOG_CORE` and `TF_LOG_PROVIDER` split the two sources.

**8. HCP Terraform**
- Organizations hold projects, projects hold workspaces; each workspace has its own configuration, variables, state and runs.
- Runs are CLI-driven, VCS-driven or API-driven; pull requests get speculative plans.
- Teams, variable sets, the private registry, policies, run tasks, dynamic credentials and health assessments support collaboration and governance.

## Your last seven days

| Day | Do |
|---|---|
| 1 | Practice exam 1 under exam conditions: one sitting, timed, no notes |
| 2 | Review **every** question, right or wrong; write a gap list with the objective and lesson for each miss |
| 3 | Rewatch the lessons for your biggest gaps; redo their labs |
| 4 | Redo the labs for configuration and the workflow, the areas with the most sub-objectives; review the CLI and the traps |
| 5 | Practice exam 2 under exam conditions, then review it |
| 6 | Read these summaries and your gap list once; check your exam-day setup |
| 7 | Rest. A light recap at most |

If you score well below your target on practice exam 2, move the exam date rather than hoping. A week of targeted labs usually changes the result more than another pass through the videos.

## Worked example: a gap list entry

You missed a question about reading another workspace's outputs. The entry reads: "Objective 8, remote state sharing and `tfe_outputs`; rewatch the lesson "HCP Terraform for the exam: integrations, run triggers, health and dynamic credentials"; redo the VCS-driven lab, step on shared outputs." On day 3 you do exactly that, and the entry gets a tick.

## Try it

1. Write the eight objectives on one page.
2. Under each, write the three facts above from memory.
3. Compare, and add every missing fact to your gap list. Nothing to clean up.

## Exam tips

- Review right answers too: a lucky guess is still a gap.
- Configuration and the workflow have the most sub-objectives; spend practice time there.
- Don't book for the day after a poor practice score; book for when your gap list is empty.
- Rest the day before: memory consolidates during sleep, and the exam is only an hour.

## Key terms

- **Gap list**: your list of missed topics, each with the lesson and lab that fix it.
- **Exam conditions**: one timed sitting with no notes, as on the real exam.
- **Objective summary**: the few facts that sum up one objective.
