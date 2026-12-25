"""The planned outline of HashiCorp Terraform Associate (004) Exam Prep (wm-lms BLUEPRINT, CB46-02).

Planned in a Claude session from the official exam content list (generator/inputs/exam-guides/<slug>.md, read
25 Dec 2026); the new lessons, scripts, quizzes and labs are written in the session too (owner, 22 Dec: no API key),
in the generator's formats and saved with tools/ingest_answers.py. Run once to write courses/<slug>.yaml and the
lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/hashicorp-certified-terraform-associate.py

Most lessons are the shared tf-core.* and core-iac.* lessons written by CB45 (registry generator/inputs/tf-shared.md)
and the core-exam.* lessons; the exam-only lessons are the tf-assoc.* family (same registry).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "hashicorp-certified-terraform-associate"

WHERE = ("a GitHub Codespace on your own private lab repository (tf-assoc-lab), with Terraform 1.12, the version the "
         "exam tests, and Docker, so Terraform builds real containers, networks and volumes without a cloud account")


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show,
            "exam": list(exam)}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, analogy=""):
    """A new tf-assoc.* lesson: exam-only, listed in the registry (generator/inputs/tf-shared.md)."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title, exam=()):
    """A shared library lesson reused as written: its title, length and brief are the library's; only the exam
    tags are this course's. It keeps its one video (which must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="10%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


KEEP = ("Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing "
        "here costs money within the free monthly Codespaces allowance.")

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the Terraform Associate (004) exam",
    "lessons": [
        N("tf-assoc.01", "The Terraform Associate (004) exam: eight objectives in one hour", 5,
          "Explain how the HashiCorp Certified: Terraform Associate (004) exam is delivered, what it tests and how to prepare for each of its eight objectives.",
          ["who the exam is for: cloud engineers, operators and developers who know basic Terraform and HCP Terraform concepts; prerequisites are basic terminal skills and a basic understanding of on-premises and cloud architecture",
           "format: online proctored, 1 hour, English; three question types: true/false, multiple choice (one answer) and multiple answer (the question says how many to pick); HashiCorp publishes no question count and no weights, so prepare every objective",
           "the version: 004 is current (it replaced 003); it tests Terraform 1.12 and includes HCP Terraform",
           "the eight objectives: IaC with Terraform, Terraform fundamentals, core workflow, configuration, modules, state management, maintaining infrastructure, HCP Terraform; configuration has the most sub-objectives",
           "fee US$70.50 plus local taxes at the time of writing, no free retake, the credential lasts 2 years; check the official certification page before booking",
           "how to prepare: watch, read the notes with their exam tips, do the labs in a Codespace, take each section quiz, then the two practice exams; the official sample questions are written not to trick you"],
          "the eight objectives as cards in a row, sub-objective counts under each; the study loop of lesson, lab, quiz and practice exam.",
          ["1a"],
          analogy="Preparing for this exam is like a driving test: the theory questions are easy once you have actually driven the car."),
        R("core-exam.01", "How certification exams work: formats, scoring and booking"),
        R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
        N("tf-assoc.02", "What the 004 exam tests: Terraform 1.12, HCP Terraform and what changed from 003", 6,
          "Tell which Terraform features and names the 004 exam expects, which newer features it does not test, and what changed from 003.",
          ["the exam tests Terraform 1.12: answer with 1.12 behaviour; newer features (list resources and terraform query, action blocks, deprecated on variables, import blocks inside modules, Terraform Policy from 1.14 to 1.17) are useful at work but not examined",
           "features that are in 1.12 and fair game: import blocks with -generate-config-out (1.5), check blocks (1.5), terraform test (1.6), removed blocks (1.7), ephemeral values (1.10), write-only arguments (1.11), S3 native locking with use_lockfile",
           "new topics in 004 over 003 (003 had nine objectives, 004 has eight): 4f depends_on and create_before_destroy, 4g custom conditions, 4h ephemeral values and write-only arguments, 8c HCP Terraform workspaces and projects",
           "names: HCP Terraform (Terraform Cloud until April 2024) and Terraform Enterprise (self-hosted); Terraform Community Edition; the CLI; the Terraform Registry",
           "retired habits the exam now treats as legacy: terraform taint (use apply -replace), terraform refresh (use -refresh-only), the remote backend (use the cloud block), DynamoDB locking for S3 (use use_lockfile)",
           "the licence: Terraform is BUSL 1.1 since 1.6, OpenTofu is the open-source fork; the exam is about Terraform"],
          "a timeline from 1.5 to 1.17 with features as pins; a bracket marks 'tested: up to 1.12'; a two-column card of old name and current name.",
          ["1c", "2a", "3a", "8a"]),
    ],
    "labs": [
        LAB("Lab: Set up the exam lab in a Codespace with Terraform 1.12", 4, 25,
            ["Create your own private repository `tf-assoc-lab` with a dev container that installs Terraform 1.12.2 (the version the exam tests) and Docker-in-Docker, and open it in a GitHub Codespace.",
             "Check `terraform version` and `docker version`; turn on tab completion with `terraform -install-autocomplete`; list the subcommands with `terraform -help`.",
             "Write a first configuration in `01-start/` with the random and local providers and a `required_version` constraint, and run init, plan, apply.",
             "Look at `.terraform/`, `.terraform.lock.hcl` and `terraform.tfstate`, and answer three exam-style questions about which files to commit.",
             "Destroy, add a `.gitignore` and commit the configuration and the lock file only."],
            "`terraform version` shows 1.12.2, the first apply created the file, a second plan says 'No changes', destroy removed it, and the commit holds `main.tf` and `.terraform.lock.hcl` but no state.",
            "Destroyed in the last step. " + KEEP),
    ],
    "quiz": {"focus": [
        "How long the Terraform Associate (004) exam lasts and how it is delivered",
        "The three question types on the exam",
        "Which Terraform version the 004 exam tests",
        "Whether HashiCorp publishes per-objective weights",
        "The current name of Terraform Cloud",
        "Which command replaced terraform taint",
        "Which objectives were added in 004",
        "Which of a list of features is newer than the version the exam tests",
        "How long the certification stays valid",
        "Which files of a working directory belong in version control",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Objective 1: infrastructure as code with Terraform",
    "lessons": [
        R("core-iac.01", "Why infrastructure as code", ["1a", "1b"]),
        R("core-iac.02", "Declarative vs imperative, provisioning vs configuration", ["1a"]),
        R("core-iac.03", "Choosing a tool: native templates vs Terraform vs CDK", ["1b", "1c"]),
        R("tf-core.01", "How Terraform works: Terraform core, providers and the workflow", ["1c", "2b", "3a"]),
        R("tf-core.02", "Terraform versions, the licence and OpenTofu", ["1c"]),
    ],
    "labs": [
        LAB("Lab: One workflow, many providers: containers, files and keys together", 4, 25,
            ["In `02-agnostic/`, require four providers from different sources: kreuzwerker/docker, hashicorp/random, hashicorp/local and hashicorp/tls.",
             "Create a Docker network and an nginx container, a random suffix for their names, a TLS private key and a local file that records what was built.",
             "Run one plan and read how Terraform orders work across providers through references.",
             "Run `terraform providers` and `terraform graph` and match the graph to the references.",
             "Apply, check the container answers with curl, then destroy everything with one command."],
            "One apply builds objects from four providers, the container answers on its port, `terraform providers` lists all four, and one destroy removes everything.",
            "`terraform destroy` in `02-agnostic/` removes every object. " + KEEP),
    ],
    "quiz": {"focus": [
        "What infrastructure as code means",
        "Advantages of IaC over clicking in a console",
        "Declarative versus imperative tools",
        "Provisioning tools versus configuration management tools",
        "How Terraform supports multi-cloud and hybrid workflows",
        "What a service-agnostic workflow is",
        "What Terraform core does and what providers do",
        "Why one Terraform workflow can manage resources from many providers",
        "The licence Terraform has used since 1.6 and what OpenTofu is",
        "When a cloud-native template tool might be chosen over Terraform",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Objective 2: Terraform fundamentals: providers and state",
    "lessons": [
        R("tf-core.08", "Providers: plugins, the Terraform Registry and provider tiers", ["2b"]),
        R("tf-core.09", "Provider requirements, version constraints and upgrades", ["2a"]),
        R("tf-core.05", "terraform init in depth: providers, the lock file and .terraform", ["2a", "3b"]),
        R("tf-core.10", "Configuring providers: credentials, aliases and multiple providers", ["2c", "1c"]),
        R("tf-core.24", "What Terraform state is and why it matters", ["2d"]),
    ],
    "labs": [
        LAB("Lab: Provider versions, the lock file, upgrades and aliases", 3, 30,
            ["In `03-providers/`, pin the random provider to an older minor version with `= 3.7.2`, init, and read the lock file.",
             "Change the constraint to `~> 3.7` and see that init keeps the locked version; run `terraform init -upgrade` and see the lock file change.",
             "Try a constraint no version satisfies and read the error.",
             "Configure the docker provider twice, the second with an alias, and choose it on a resource with `provider = docker.<alias>`.",
             "Run `terraform providers lock` for linux_amd64 and darwin_arm64 and see the extra hashes."],
            "The lock file shows 3.7.2 then a newer 3.x after `-upgrade`, the impossible constraint fails at init, and a resource uses the aliased provider.",
            "`terraform destroy` in `03-providers/`. " + KEEP),
    ],
    "quiz": {"focus": [
        "How Terraform finds and installs providers",
        "The source address format of a provider",
        "Version constraint operators, especially the pessimistic operator",
        "What the dependency lock file records and whether to commit it",
        "What terraform init -upgrade does",
        "Provider tiers in the Terraform Registry",
        "How to use two configurations of the same provider with alias",
        "Where provider credentials should come from",
        "What Terraform state is used for",
        "Why state may contain sensitive values",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Objective 3: the core Terraform workflow",
    "lessons": [
        R("tf-core.03", "The core workflow: init, validate, plan, apply and destroy", ["3a", "3b", "3c", "3d", "3e", "3f"]),
        R("tf-core.04", "HCL syntax, files and terraform fmt", ["3g"]),
        R("tf-core.06", "Reading a plan: create, update in place, replace and destroy", ["3d", "3e"]),
        R("tf-core.07", "Destroying, targeting and replacing resources", ["3f"]),
    ],
    "labs": [
        LAB("Lab: Core workflow drill: fmt, validate, saved plans, replace and destroy", 4, 30,
            ["In `04-workflow/`, write a badly formatted configuration for an nginx container; run `terraform fmt -check -diff`, then `terraform fmt`.",
             "Break the configuration twice (an undeclared variable and a wrong argument name) and read what `terraform validate` reports; fix both.",
             "Save a plan with `terraform plan -out=tfplan`, read it with `terraform show tfplan`, and apply exactly that plan.",
             "Change the published port and read the replacement in the plan; force a replacement with `-replace`; preview a destroy with `terraform plan -destroy`.",
             "Destroy and check that the container is gone."],
            "fmt and validate pass, the saved plan applied without a prompt, `-replace` replaced only the container, and destroy left nothing running.",
            "`terraform destroy` in `04-workflow/`. " + KEEP),
    ],
    "quiz": {"focus": [
        "The order of the core workflow commands",
        "What terraform init does and when to run it again",
        "What terraform validate checks and what it does not",
        "How to apply exactly the plan you reviewed",
        "What the -/+ symbol in a plan means",
        "What terraform fmt changes and how -check is used in CI",
        "How to preview a destroy without destroying",
        "Which command replaced terraform taint",
        "What -auto-approve does and when it is risky",
        "Why -target is for exceptional cases only",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Objective 4, part 1: resources, data sources, variables and types",
    "lessons": [
        R("tf-core.11", "Resources and data sources", ["4a"]),
        R("tf-core.12", "References, attributes and implicit dependencies", ["4b", "4f"]),
        R("tf-core.13", "Input variables: types, defaults and ways to set them", ["4c"]),
        R("tf-core.14", "Outputs and locals", ["4c"]),
        R("tf-core.15", "Complex types: lists, maps, sets, objects and tuples", ["4d"]),
    ],
    "labs": [
        LAB("Lab: Variable precedence, outputs and complex types", 5, 30,
            ["In `05-variables/`, declare variables of type string, number, list, map and object, with a default for one and `validation` on another.",
             "Set the same variable five ways (default, terraform.tfvars, a *.auto.tfvars file, TF_VAR_ environment variable, -var) and record which value wins each time.",
             "Read a data source (`docker_image` registry data or `docker_network` for the default bridge) and use its attributes in a resource.",
             "Add outputs, mark one sensitive, and read them with `terraform output` and `terraform output -json`.",
             "Use `terraform console` to index a map, a list and an object attribute."],
            "You recorded the precedence order (-var beats TF_VAR_ and tfvars files), the data source fed a resource, and the sensitive output showed only with `terraform output <name>`.",
            "`terraform destroy` in `05-variables/`. " + KEEP),
    ],
    "quiz": {"focus": [
        "The difference between a resource block and a data block",
        "How to reference an attribute of another resource",
        "What an implicit dependency is",
        "The precedence order of variable values",
        "How to mark a variable or output sensitive and what that does",
        "The difference between a list, a set and a tuple",
        "The difference between a map and an object",
        "How to index a map variable in an expression",
        "What locals are for",
        "How a child module's outputs are referenced",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Objective 4, part 2: expressions, functions, dependencies and conditions",
    "lessons": [
        R("tf-core.16", "Expressions: conditionals, for expressions and splats", ["4e"]),
        R("tf-core.17", "Built-in functions and terraform console", ["4e"]),
        R("tf-core.18", "count and for_each: many resources from one block", ["4e"]),
        R("tf-core.19", "Dynamic blocks", ["4e"]),
        R("tf-core.20", "Explicit dependencies: depends_on and the dependency graph", ["4f"]),
        R("tf-core.21", "The lifecycle block: create_before_destroy, prevent_destroy, ignore_changes and replace_triggered_by", ["4f"]),
        R("tf-core.22", "Custom conditions: validation, preconditions, postconditions and check blocks", ["4g"]),
        R("tf-core.23", "Provisioners, terraform_data and why they are a last resort", ["4a"]),
    ],
    "labs": [
        LAB("Lab: Expressions, functions, count, for_each and dynamic blocks", 4, 30,
            ["In `06-expressions/`, try conditionals, for expressions, splats and functions (lookup, merge, join, toset, cidrsubnet, format) in `terraform console`.",
             "Create three containers with `count`, then rewrite them with `for_each` over a map and compare their addresses.",
             "Remove the middle item from each version and read which objects the plan destroys or replaces.",
             "Use a `dynamic` block to publish a list of ports on one container.",
             "Output a map of names to ports with a for expression."],
            "The console answers match your predictions, the count version shifts indexes while the for_each version removes only one container, and the dynamic block publishes every port.",
            "`terraform destroy` in `06-expressions/`. " + KEEP),
        LAB("Lab: Dependencies, lifecycle rules and custom conditions", 7, 30,
            ["In `06-lifecycle/`, make a container depend on a volume through a reference, then add an explicit `depends_on` and see the graph.",
             "Add `prevent_destroy` and try to destroy; add `create_before_destroy` and read the +/- symbol; add `ignore_changes` for a label and change it outside Terraform.",
             "Add a variable `validation` and see the plan fail on a bad value.",
             "Add a `precondition` and a `postcondition` on the container and a `check` block that reports a warning without stopping the apply.",
             "Use `replace_triggered_by` with `terraform_data` to replace the container when a version string changes."],
            "prevent_destroy blocked the destroy, create_before_destroy showed +/-, validation and precondition failures stopped the run, and the check block only warned.",
            "Remove `prevent_destroy`, then `terraform destroy` in `06-lifecycle/`. " + KEEP),
    ],
    "quiz": {"focus": [
        "The syntax of a conditional expression",
        "What a for expression returns with square brackets and with braces",
        "What a splat expression does",
        "When to use for_each instead of count",
        "How resource addresses look with count and with for_each",
        "What a dynamic block generates",
        "When depends_on is needed",
        "What each lifecycle argument does",
        "The difference between validation, preconditions, postconditions and check blocks",
        "Why provisioners are a last resort",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Objective 4h: sensitive data and secrets with Vault",
    "lessons": [
        R("core-security.06", "Secrets: what not to hard-code, and where to keep them", ["4h"]),
        R("tf-core.38", "Sensitive data in Terraform: sensitive values and what ends up in state", ["4h"]),
        R("tf-core.39", "Ephemeral values and write-only arguments", ["4h"]),
        R("tf-core.40", "Secrets from HashiCorp Vault with the Vault provider", ["4h"]),
    ],
    "labs": [
        LAB("Lab: Sensitive values, state and secrets from Vault", 4, 30,
            ["In `07-secrets/`, set a password through a sensitive variable and see it redacted in the plan, then find it in plain text in `terraform.tfstate`.",
             "Start a Vault dev server in a container, write a secret to its KV store and read it with the `vault_kv_secret_v2` data source.",
             "Use the secret in a container's environment, and show that the value is still saved in state.",
             "Read the same secret with the `ephemeral` resource and pass it to a write-only argument, and show that it is no longer in state.",
             "Answer exam-style questions about where secrets live and how to protect state."],
            "The sensitive value was redacted in output but present in state, Vault fed the container, and the ephemeral and write-only path kept the secret out of state.",
            "`terraform destroy` in `07-secrets/` and `docker rm -f vault-dev`. " + KEEP),
    ],
    "quiz": {"focus": [
        "Whether marking a variable sensitive keeps it out of state",
        "Where secrets should come from instead of the configuration",
        "How to protect a state file that contains secrets",
        "What the Vault provider reads and what that means for state",
        "What an ephemeral value is",
        "What a write-only argument is",
        "Why credentials should not be in provider blocks",
        "How sensitive values show in plan and output",
        "How to read a sensitive output on purpose",
        "Which HCP Terraform feature avoids long-lived cloud credentials",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Objective 5: Terraform modules",
    "lessons": [
        R("tf-core.30", "Modules: root and child modules and why to reuse", ["5c"]),
        R("tf-core.31", "Module sources and versions: local paths, the registry and Git", ["5a", "5d"]),
        R("tf-core.32", "Module inputs, outputs and variable scope", ["5b"]),
        R("tf-core.33", "Writing good modules: structure, documentation and versioning", ["5d"]),
    ],
    "labs": [
        LAB("Lab: Build a module, call it twice and pin a registry module", 3, 30,
            ["In `08-modules/`, write a local child module `modules/web` with variables, a container and outputs.",
             "Call it twice from the root module with different inputs, and see that the root cannot read the module's variables directly, only its outputs.",
             "Call a public registry module with a `version` constraint, run `terraform get` and init, and find where it was downloaded.",
             "Refer to a Git source with a `?ref=` tag and read the difference between registry and Git versioning.",
             "List the module addresses in state with `terraform state list`."],
            "Two module instances run with different ports, the root reads only outputs, the registry module is pinned and downloaded under `.terraform/modules`.",
            "`terraform destroy` in `08-modules/`. " + KEEP),
    ],
    "quiz": {"focus": [
        "What a root module and a child module are",
        "The source address formats for local, registry and Git modules",
        "Which sources support the version argument",
        "How to pin a Git module to a tag",
        "Variable scope between a parent and a child module",
        "How a parent module reads values from a child module",
        "What terraform init and terraform get do for modules",
        "Where downloaded modules are stored",
        "How providers reach child modules",
        "Good practices for publishing and versioning a module",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Objective 6: Terraform state management",
    "lessons": [
        R("tf-core.25", "The local backend and the state file", ["6a"]),
        R("tf-core.26", "Remote state: the backend block, S3, azurerm, gcs and HCP Terraform", ["6c"]),
        R("tf-core.27", "State locking", ["6b"]),
        R("tf-core.29", "Drift: refresh-only plans and reconciling changes", ["6d"]),
        R("tf-core.34", "Environments: CLI workspaces vs separate configurations", ["6c", "8c"]),
    ],
    "labs": [
        LAB("Lab: Remote state with locking and migrating state", 3, 30,
            ["Start an S3-compatible store (SeaweedFS) in a container and create a bucket for state.",
             "In `09-state/`, apply with the local backend, then add an `s3` backend block with `use_lockfile = true` and partial configuration in a `backend.hcl` file.",
             "Run `terraform init -backend-config=backend.hcl -migrate-state` and see the state move to the bucket.",
             "Hold a lock from one terminal while a second plan waits or fails; read the lock ID and the `-lock-timeout` option, and learn when `terraform force-unlock` is safe.",
             "Read the state with `terraform state pull` and compare it with the object in the bucket."],
            "The state lives in the bucket, a second run was blocked by the lock, and the local `terraform.tfstate` is no longer used.",
            "`terraform destroy` in `09-state/`, then `docker rm -f seaweedfs`. " + KEEP),
        LAB("Lab: Drift, refresh-only plans and CLI workspaces", 5, 25,
            ["In `09-drift/`, apply a container, then change it outside Terraform with `docker` commands.",
             "Run `terraform plan -refresh-only` and accept the drift into state with `terraform apply -refresh-only`; then plan normally and see Terraform put the configuration back.",
             "Delete the container by hand and see the plan recreate it.",
             "Create `dev` and `prod` CLI workspaces, use `terraform.workspace` in names, and apply in each.",
             "List the separate state files under `terraform.tfstate.d/`."],
            "The refresh-only plan showed the drift without changing infrastructure, the normal plan restored it, and the two workspaces have separate state files and containers.",
            "`terraform destroy` in each workspace, then `terraform workspace select default` and delete the others. " + KEEP),
    ],
    "quiz": {"focus": [
        "Where the local backend stores state",
        "What the backend block may not contain",
        "What partial backend configuration is",
        "What terraform init -migrate-state does",
        "Which operations lock state",
        "When terraform force-unlock is appropriate",
        "What a refresh-only plan does",
        "How to bring drift back to the configuration",
        "What CLI workspaces share and what they separate",
        "How HCP Terraform workspaces differ from CLI workspaces",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Objective 7: maintain infrastructure: import, inspect state and debug",
    "lessons": [
        R("tf-core.35", "Importing existing infrastructure: import blocks and generated configuration", ["7a"]),
        R("tf-core.28", "Inspecting and changing state: state commands, moved and removed blocks", ["7b", "6d"]),
        R("tf-core.36", "Debugging Terraform with TF_LOG", ["7c"]),
        R("tf-core.37", "Testing configurations with terraform test", ["3c", "4g"]),
    ],
    "labs": [
        LAB("Lab: Import a hand-made container and generate its configuration", 1, 25,
            ["Create a container and a network with `docker` commands, outside Terraform.",
             "In `10-import/`, write `import` blocks with their IDs and run `terraform plan -generate-config-out=generated.tf`.",
             "Read and tidy the generated configuration, then apply to import without changing anything.",
             "Import a second object with the `terraform import` command and compare the two ways.",
             "Run `terraform plan` until it reports no changes."],
            "Both objects are in state, the plan says 'No changes', and the generated configuration is in your folder.",
            "`terraform destroy` in `10-import/`. " + KEEP),
        LAB("Lab: Inspect and refactor state, and debug with TF_LOG", 3, 30,
            ["In `10-state-cli/`, apply a small configuration and inspect it with `terraform state list`, `terraform state show`, `terraform show` and `terraform show -json`.",
             "Rename a resource with a `moved` block and with `terraform state mv`, and see the plan keep the object.",
             "Stop managing an object with a `removed` block (`destroy = false`) and see it keep running.",
             "Run a plan with `TF_LOG=DEBUG` and `TF_LOG_PATH`, then `TF_LOG_PROVIDER=TRACE`, and find the provider requests in the log.",
             "Read a crash-free error and say which part (core or provider) raised it."],
            "The renames produced no replacement, the removed container still runs outside Terraform, and the log file contains DEBUG lines from Terraform core and the provider.",
            "`terraform destroy` in `10-state-cli/` and `docker rm -f` the container you removed from state. " + KEEP),
    ],
    "quiz": {"focus": [
        "How an import block differs from the terraform import command",
        "What -generate-config-out does",
        "Which command lists the resources in state",
        "Which command shows one resource's attributes from state",
        "What a moved block does",
        "What a removed block with destroy = false does",
        "Which TF_LOG levels exist",
        "How to write logs to a file",
        "How to log only the provider or only core",
        "What terraform test runs and where test files live",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Objective 8: HCP Terraform",
    "lessons": [
        R("tf-core.41", "HCP Terraform: organizations, projects and workspaces", ["8a", "8c"]),
        R("tf-core.42", "HCP Terraform workflows: CLI-driven, VCS-driven and API-driven runs", ["8a", "8d"]),
        R("tf-core.43", "HCP Terraform collaboration and governance: teams, variable sets, registry and policy", ["8b"]),
        N("tf-assoc.03", "HCP Terraform for the exam: integrations, run triggers, health and dynamic credentials", 7,
          "Answer exam questions on HCP Terraform features beyond the basics: the cloud block and terraform login, remote state sharing, run triggers, health assessments, dynamic provider credentials, Explorer and change requests.",
          ["connecting the CLI: terraform login stores an API token in credentials.tfrc.json; the cloud block names the organization and workspaces (by name or tags); terraform init migrates local state into the workspace",
           "remote and local execution modes: in remote mode plans and applies run on HCP Terraform agents or workers and variables come from the workspace; in local mode only state is stored remotely",
           "sharing outputs: terraform_remote_state, limited by the workspace's remote state sharing setting, or the tfe_outputs data source, limited by its token's permissions instead; run triggers start a run in one workspace after another applies",
           "speculative plans on pull requests in VCS-driven workspaces; plan-only runs cannot apply",
           "dynamic provider credentials: workload identity (OIDC) so runs get short-lived cloud credentials instead of stored keys",
           "health: drift detection and continuous validation of checks (health assessments) on Plus or higher plans; Explorer to view workspaces, modules and providers across the organization; change requests to ask a workspace owner for a change",
           "governance names for the exam: Sentinel and OPA policy sets, policy enforcement levels (advisory, soft mandatory, hard mandatory), run tasks, private registry, teams and workspace permissions",
           "what is in which plan: check the HCP Terraform pricing page; Free covers up to 500 managed resources; policies and health assessments need paid tiers"],
          "a map of an organization: projects holding workspaces, arrows for run triggers and remote state sharing, a shield for policy checks between plan and apply, and an OIDC token flowing to a cloud.",
          ["8a", "8b", "8c", "8d"]),
    ],
    "labs": [
        LAB("Lab: Run a configuration in HCP Terraform with the CLI-driven workflow", 2, 35,
            ["Create a free HCP Terraform organization, a project and a CLI-driven workspace.",
             "Run `terraform login`, add a `cloud` block to `11-hcp/` and run `terraform init` to migrate local state into the workspace.",
             "Add a workspace variable and a variable set, then run `terraform plan` and `apply` remotely and watch the run in the UI.",
             "Switch the workspace to local execution mode and see what changes.",
             "Read the state versions and the run history in the UI."],
            "The run appears in the workspace's history, state versions are stored in HCP Terraform, and variables came from the workspace and the variable set.",
            "Queue a destroy run in the workspace, then delete the workspace (keep the organization for the next lab). " + KEEP,
            ui="40%", env="mixed"),
        LAB("Lab: VCS-driven workspaces, speculative plans and run triggers", 4, 35,
            ["Create a second repository `tf-assoc-vcs` and connect it to a new VCS-driven workspace in the same project.",
             "Open a pull request and read the speculative plan in the pull request checks.",
             "Merge it and confirm the apply in the UI.",
             "Share outputs from the first workspace and read them with the `tfe_outputs` data source; add a run trigger so the second workspace runs after the first one applies.",
             "Review team access and the project's workspace list, and note which governance features need a paid plan."],
            "A pull request showed a speculative plan, the merge applied, and the run trigger started a run in the second workspace.",
            "Queue destroy runs in both workspaces, then delete the workspaces and the project; you can delete the organization from its settings. " + KEEP,
            ui="50%", env="mixed"),
    ],
    "quiz": {"focus": [
        "What a workspace holds in HCP Terraform",
        "How projects organize workspaces",
        "The three run workflows",
        "What terraform login does",
        "What the cloud block configures",
        "What a speculative plan is",
        "What run triggers do",
        "What dynamic provider credentials replace",
        "Sentinel and OPA policy enforcement levels",
        "What variable sets are for",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Final review and exam day",
    "lessons": [
        N("tf-assoc.04", "The Terraform CLI for the exam: every command and flag you should know", 7,
          "Name the Terraform CLI command and flag for each exam task, and spot commands that are deprecated or don't exist.",
          ["workflow: init (-upgrade, -backend-config, -migrate-state, -reconfigure), validate, plan (-out, -destroy, -refresh-only, -refresh=false, -replace, -target, -var, -var-file), apply (a saved plan, -auto-approve), destroy",
           "style and help: fmt (-check, -diff, -recursive), version, -help, -chdir=DIR, -install-autocomplete",
           "inspect: show (a plan or state, -json), output (-json, -raw), state list, state show, graph, providers, console",
           "change state: state mv, state rm, state pull and push, force-unlock with a lock ID, import; the blocks that replace them: moved, removed, import",
           "workspaces: workspace new, select, list, show, delete; terraform.workspace in configuration",
           "HCP Terraform: login, logout; the cloud block; test runs terraform test",
           "legacy and traps: taint and untaint (use -replace), refresh (use -refresh-only), there is no terraform rollback or terraform state backup command"],
          "a cheat sheet grid of commands by task, with legacy commands struck through and their replacements beside them.",
          ["3a", "3b", "3c", "3d", "3e", "3f", "3g", "6d", "7a", "7b"]),
        N("tf-assoc.05", "Exam traps across the objectives: twenty statements, true or false", 7,
          "Recognise the statements the exam uses to test understanding, and explain why each is true or false.",
          ["state: sensitive values are stored in plain text in state; locking happens automatically for operations that write state if the backend supports it; the backend block cannot use variables",
           "plans: terraform plan and apply refresh state by default; a saved plan is applied without a prompt; -target is for exceptions",
           "providers: one configuration can use many providers and several configurations of one provider with alias; the lock file is committed and records provider versions, not module versions",
           "configuration: for_each keys must be known at plan time; count.index and each.key; depends_on only when there is no reference; check blocks warn and don't stop an apply; preconditions run before, postconditions after",
           "modules: a parent reads only a child's outputs; the version argument works for registry sources only; terraform init downloads modules",
           "workspaces: CLI workspaces share one configuration and backend, HCP Terraform workspaces each have their own configuration, variables and state",
           "logging: TF_LOG levels TRACE, DEBUG, INFO, WARN, ERROR (and JSON), TF_LOG_PATH writes a file",
           "HCP Terraform: speculative plans can't apply; policies run between plan and apply; dynamic credentials avoid stored cloud keys"],
          "statement cards flipping to TRUE or FALSE with a one-line reason, grouped by objective colour.",
          ["2a", "2d", "3d", "4e", "4f", "4g", "4h", "5b", "5d", "6b", "6c", "7c", "8b", "8c"]),
        R("core-exam.04", "Answering scenario questions: keywords and elimination"),
        R("core-exam.06", "Using mock tests well: review, gap list and retake"),
        N("tf-assoc.06", "Final review: one page per objective and your last week", 6,
          "Run a last-week plan that rechecks every 004 objective with a one-page summary, two practice exams and targeted labs.",
          ["objective 1 and 2: IaC benefits, declarative, providers from the registry, version constraints and the lock file, state as Terraform's record",
           "objective 3: init, validate, plan, apply, destroy, fmt; saved plans; -replace",
           "objective 4: resources vs data sources, references, variables and outputs, types, expressions and functions, depends_on and lifecycle, conditions, sensitive data and Vault",
           "objective 5 and 6: module sources, scope and versions; local and remote backends, locking, drift",
           "objective 7 and 8: import, state inspection, TF_LOG; HCP Terraform workspaces, projects, workflows, governance",
           "the last week: practice exam 1, a gap list, redo the matching labs, practice exam 2, rest the day before"],
          "eight summary cards, one per objective, each with three key facts; a seven-day calendar with practice exams on day 1 and day 5.",
          ["1a", "2a", "3a", "4a", "5a", "6a", "7a", "8a"]),
        R("core-exam.07", "Exam day: online proctoring checklist and time management"),
        R("core-exam.08", "After you pass: badge, LinkedIn, resume and renewals"),
    ],
    "labs": [
        LAB("Lab: Exam drill: predict the plan, then prove it", 2, 30,
            ["In `12-drill/`, apply a starting configuration of containers, a network and random names.",
             "For ten short changes (a renamed resource, a removed count item, a changed immutable argument, a new depends_on, a lifecycle rule, a sensitive output, a moved block and more), write down the plan you expect before you run it.",
             "Run the plan for each and compare it with your prediction.",
             "Record every surprise as an item on your gap list with the lesson to rewatch.",
             "Destroy at the end."],
            "You wrote a prediction for all ten changes, checked each with a real plan, and have a gap list of the ones you missed.",
            "`terraform destroy` in `12-drill/`; delete the Codespace now if this was your last lab. " + KEEP),
    ],
    "quiz": {"focus": [
        "Which command initialises a backend with a partial configuration file",
        "Which flag applies a saved plan without a prompt",
        "Which command shows state as JSON",
        "Which commands are legacy and what replaced them",
        "Which statements about sensitive values and state are true",
        "Which statements about the lock file are true",
        "Which statements about module versions are true",
        "What check blocks do when an assertion fails",
        "How CLI workspaces differ from HCP Terraform workspaces",
        "How to plan the last week before the exam",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "HashiCorp Terraform Associate (004) Exam Prep",
    "subtitle": "Every Terraform Associate (004) objective, with hands-on labs on Terraform 1.12 and two practice exams",
    "level": "Intermediate",
    "project": "A Codespace lab repository where you run every exam objective for real: providers, the workflow, configuration, modules, remote state, import and HCP Terraform",
    "prerequisites": ["Basic terminal skills", "A basic idea of cloud or on-premises infrastructure", "A free GitHub account"],
    "page": {
        "description": "Prepare for the HashiCorp Certified: Terraform Associate (004) exam, the current version, objective by objective. Learn infrastructure as code, providers and state, the core workflow, configuration, modules, state management, import and debugging, and HCP Terraform, then practise each one in 16 hands-on labs in a GitHub Codespace with Terraform 1.12, the version the exam tests, and Docker, so you need no cloud account. Section quizzes and two practice exams check you are ready.",
        "highlights": [
            "Covers all eight Terraform Associate (004) objectives and their sub-objectives",
            "16 hands-on labs in a GitHub Codespace with Terraform 1.12 and Docker, no cloud account needed",
            "HCP Terraform labs on the free plan: CLI-driven and VCS-driven workspaces, projects and run triggers",
            "Exam tips in every lesson and a final review of the CLI and the common traps",
            "A quiz after every section; two practice exams sold separately as a mock-test pack",
        ],
        "outcomes": [
            "Explain infrastructure as code and how Terraform works with providers and state",
            "Install and pin providers, read the lock file and use several providers in one configuration",
            "Run and read the core workflow, including saved plans, replace and destroy",
            "Write configuration with variables, outputs, complex types, expressions, functions, dependencies and custom conditions",
            "Handle sensitive data safely, including secrets from HashiCorp Vault",
            "Use and version modules, and manage local and remote state with locking and drift",
            "Import infrastructure, inspect and refactor state, and debug with TF_LOG",
            "Use HCP Terraform workspaces, projects, workflows and governance features",
        ],
        "seo_title": "Terraform Associate (004) Exam Prep: Course, Labs and Practice Tests",
        "seo_description": "Pass HashiCorp Terraform Associate (004): all eight objectives, 16 hands-on labs on Terraform 1.12 in a Codespace, HCP Terraform labs, quizzes and practice exams.",
        "tools": ["Terraform", "HCP Terraform", "HashiCorp Vault", "Docker", "SeaweedFS", "Git", "GitHub", "GitHub Codespaces"],
    },
    "sections": S,
    "notes": [
        "Exam-prep course for the HashiCorp Certified: Terraform Associate (004) exam (generator/inputs/exam-guides/<slug>.md). Most lessons are shared tf-core.* and core-iac.* lessons (registry generator/inputs/tf-shared.md) and core-exam.* lessons, reused with their videos; the tf-assoc.* lessons are exam-only. Don't invent version numbers, dates, prices, limits, question counts or weights.",
        "Facts checked on 25 Dec 2026 (developer.hashicorp.com certification pages, content list, learning path and sample questions; releases.hashicorp.com): 004 is current, 1 hour, online proctored, English, true/false, multiple choice and multiple answer questions, US$70.50 plus taxes, no free retake, valid 2 years, tests Terraform 1.12 and includes HCP Terraform; no question count or weights are published. Terraform 1.17.3 is current. 004 added 4f, 4g, 4h and 8c over 003. HCP Terraform was called Terraform Cloud until April 2024. Health assessments (drift detection and continuous validation) need HCP Terraform Plus or higher; Free covers up to 500 managed resources and one concurrent run.",
        "Labs: the learner's own private repository `tf-assoc-lab`, opened in a GitHub Codespace from a dev container with Terraform 1.12.2 (the exam's version) and the Docker-in-Docker feature. Each lab works in its own folder (01-start, 02-agnostic, ...). Providers: kreuzwerker/docker ~> 4.7 (checked with Terraform 1.12.2), hashicorp/random, local, tls, vault. SeaweedFS in a container is the S3-compatible state backend with use_lockfile; Vault runs as a dev server in a container; HCP Terraform labs use a free organization and configurations that need no cloud credentials. Use only commands and arguments that exist in Terraform 1.12 and the pinned providers, and run them before writing them down.",
        "tf-assoc.* lessons may name the exam and its objectives (they are exam-only), but never name this course or any other course in the video script.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    for s in S:
        s["lessons"] = [x for x in s["lessons"] if x is not None]
        for lab in s.get("labs", []):
            lab["after_lesson"] = min(lab["after_lesson"], len(s["lessons"]))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
