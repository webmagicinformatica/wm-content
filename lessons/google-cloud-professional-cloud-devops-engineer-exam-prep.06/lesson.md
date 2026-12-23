# Terraform modules, blueprints and scripted automation

A new team needs three projects, a network and central logging, and it needs them the same way the last ten teams got them. Copying last month's Terraform files and editing them by hand works once. By the tenth copy, every project is slightly different. Modules, Google's blueprints and a few careful scripts fix that.

## Terraform modules

A **module** is a folder of Terraform files that you call from another configuration. The configuration you run `terraform plan` in is the **root module**; the folders it calls are **child modules**.

- **Inputs** are the module's variables, such as a project ID or a list of subnets.
- **Outputs** are values it hands back, such as a network's self link, for other modules to use.
- A module can live in a local folder, a Git repository or a registry.

Here a root module calls the Google network module from the public Terraform Registry:

```hcl
module "vpc" {
  source  = "terraform-google-modules/network/google"
  version = "~> 18.0" # pin a major version; check the registry for the latest release

  project_id   = var.project_id
  network_name = "prod-vpc"
  subnets = [
    {
      subnet_name   = "app-us-central1"
      subnet_ip     = "10.10.0.0/24"
      subnet_region = "us-central1"
    }
  ]
}

output "network" {
  value = module.vpc.network_self_link
}
```

### Pin module versions

Without `version`, Terraform takes the newest release on every fresh `init`, and a new major version can change resources under you. Pin the version (`~> 18.0` allows 18.x updates but not 19.0), upgrade on purpose in a pull request, and read the plan. For Git sources, pin to a tag with `?ref=`. Commit `.terraform.lock.hcl` too: it pins the **provider** versions in the same way.

## Google's blueprints

You don't have to design a landing zone from scratch. Google publishes **Terraform blueprints**: tested modules for common building blocks (projects, networks, GKE, Cloud SQL, logging) in the `terraform-google-modules` collection, and larger end-to-end examples.

The **enterprise foundation blueprint** (the `terraform-example-foundation` repository) builds a whole organization foundation in stages:

| Stage | What it sets up |
|---|---|
| Bootstrap | Seed project, state bucket, the pipeline and service accounts that run the later stages |
| Organization | Shared folders and projects, organization policies, central logging sinks |
| Environments | Folders and projects for development, non-production and production |
| Networks | Shared VPC (or hub-and-spoke) networks, firewall rules, DNS |
| Projects | Application projects attached to the right network and folder |
| App infrastructure | Example workloads deployed through the pipeline |

Use it as a reference or a starting point, then adapt it. It encodes Google-recommended choices, such as separate environments, central logs and organization policies, so a scenario that asks for "the Google-recommended way to set up folders, networks and logging" points here. The repository and its stage names change over time, so check the current version.

## Making changes safely

Infrastructure changes break things when they are big and unreviewed. A safe routine:

1. Change code on a branch.
2. Run `terraform fmt -check`, `terraform validate` and `terraform plan`.
3. Put the plan in the pull request and have someone review it, looking for **destroy** and **replace** actions.
4. Apply exactly the reviewed plan (`terraform plan -out=tfplan`, then `terraform apply tfplan`).
5. Prefer **small changes**. A plan with one change is easy to review and easy to undo; a plan with sixty is not.

## Scripting what IaC doesn't fit

Some jobs aren't "make this resource exist". Reports, one-off migrations, tidying labels across hundreds of projects, and glue between systems are easier in a script. Google provides **client libraries** for Python, Go, Java, Node.js and more, and they handle authentication through Application Default Credentials.

This Python script finds buckets without a `team` label:

```python
from google.cloud import storage

client = storage.Client()
for bucket in client.list_buckets():
    if "team" not in (bucket.labels or {}):
        print(f"{bucket.name} has no team label")
```

Good automation scripts share three habits:

- **Idempotent**: running twice gives the same result. Check before you create, and set a label to a value rather than appending.
- **Retries with backoff** for temporary errors such as rate limits. The client libraries already retry many safe calls; add your own only where they don't.
- **Dry run first**: print what would change, then act with a flag.

Go is a common choice for tools you ship as a single binary, such as a CLI used by many teams; Python is quick for reports and glue. Either way, if a script starts creating long-lived resources, that part probably belongs in Terraform.

## Keep it all in Git

Modules and scripts are code. Keep them in Git, review every change, and test them:

- `terraform fmt`, `terraform validate` and a linter such as `tflint` in CI.
- `terraform test` for module behaviour.
- `pytest` and a linter for Python; `go test` and `go vet` for Go.

## Try it

This uses Cloud Shell and costs nothing.

1. Install the client library in a virtual environment: `python3 -m venv ~/labels-venv && ~/labels-venv/bin/pip install google-cloud-storage`.
2. Save the script above as `labels.py` and run `~/labels-venv/bin/python labels.py`. It lists buckets in your current project that have no `team` label (if you have no buckets yet, it prints nothing).
3. Clean up: `rm -rf labels.py ~/labels-venv`.

## Exam tips

- "Google-recommended way to build folders, networks and logging" points to the **enterprise foundation blueprint** and Google's Terraform modules.
- Always **pin module and provider versions**; upgrade on purpose and review the plan.
- Prefer small, reviewed changes, and apply the plan that was reviewed.
- Reports, bulk fixes and glue are scripting jobs with **client libraries**; long-lived resources belong in IaC.
- Automation scripts should be **idempotent** and retry temporary errors.

## Key terms

- **Root module**: the configuration you run Terraform in.
- **Child module**: a reusable folder of Terraform called by another module.
- **Blueprint**: a tested, Google-published Terraform module or example architecture.
- **Lock file**: `.terraform.lock.hcl`, which records the exact provider versions.
- **Idempotent**: safe to run again with the same result.
