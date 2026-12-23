# Infrastructure as code in your portfolio: what reviewers look for

An interviewer asks: "How did you create the infrastructure for this project?" If the answer is "I clicked through the console", the next questions are hard ones. Can you rebuild it? Who reviewed the change? What exactly exists right now? Infrastructure as code (IaC) answers all three, and even a small Terraform folder in your repository shows you work the way teams do.

## Why infrastructure as code

IaC means describing infrastructure in text files that a tool reads and applies. Compared with console clicks it is:

- **Repeatable:** the same files create the same resources in a new account or region.
- **Reviewable:** changes go through pull requests, so someone can read them before they happen.
- **Traceable:** Git history shows who changed what and why.

Terraform is the most widely asked-about IaC tool in cloud and DevOps job descriptions, so it is a sensible choice for a portfolio. The same ideas apply to OpenTofu, Bicep, CloudFormation and Pulumi.

## Terraform basics to explain

| Term | What it means |
|---|---|
| **Provider** | A plugin that talks to one platform's API, such as `hashicorp/aws`, `hashicorp/azurerm` or `hashicorp/google` |
| **Resource** | One thing to manage, such as a storage bucket or a network |
| **Variable** | An input, so values aren't hard-coded |
| **Output** | A value printed after apply, such as an ID or URL |
| **State** | Terraform's record of what it created and how that maps to your code |
| **Plan** | A preview: what will be added, changed or destroyed |
| **Apply** | Carries out the plan |

The workflow is `terraform init` (download providers, set up state), `terraform plan` (preview), `terraform apply` (make the change) and, when you are done, `terraform destroy`.

## A small, clean example

Put Terraform in its own folder, for example `infra/` in `devops-portfolio-app`:

```text
infra/
  main.tf
  variables.tf
  outputs.tf
```

`main.tf`:

```hcl
terraform {
  required_version = ">= 1.6"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.region
}

resource "aws_s3_bucket" "site" {
  bucket = var.bucket_name
  tags   = var.tags
}
```

`variables.tf`:

```hcl
variable "region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "ap-south-1"
}

variable "bucket_name" {
  description = "Globally unique name for the bucket"
  type        = string
}

variable "tags" {
  description = "Tags added to every resource"
  type        = map(string)
  default     = { project = "devops-portfolio-app" }
}
```

`outputs.tf`:

```hcl
output "bucket_arn" {
  description = "ARN of the bucket"
  value       = aws_s3_bucket.site.arn
}
```

This example uses AWS because its provider is common in job descriptions; an Azure or Google Cloud version has the same shape.

## What reviewers look for

- **Small, readable files or modules** with one clear job each.
- **Variables instead of hard-coded values** for names, regions and tags.
- **No secrets** in `.tf` files or variables files. Credentials come from the environment or, in pipelines, from OIDC federation. Add `.terraform/`, `*.tfstate` and `*.tfvars` files that hold real values to `.gitignore`.
- **Remote state for teams**, such as an S3 bucket, an Azure Storage account or a Google Cloud Storage bucket, with locking. Local state on one laptop can't be shared safely.
- **Formatting and validation in CI**, so every pull request is checked.

## Checks in the pipeline without cloud credentials

`terraform fmt -check` fails if any file isn't in the standard format. `terraform validate` checks that the configuration is valid and internally consistent. Neither needs cloud access if you initialise without a backend. Add a job to `.github/workflows/ci.yml`:

```yaml
  terraform:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: infra
    steps:
      - uses: actions/checkout@v7
      - uses: hashicorp/setup-terraform@v4
      - run: terraform fmt -check -recursive
      - run: terraform init -backend=false
      - run: terraform validate
```

`init -backend=false` downloads the provider but skips remote state, and `validate` doesn't call the cloud API, so the job needs no secrets and costs nothing. A reviewer sees a green check on every pull request that touches `infra/`.

## If you deploy to a real cloud

Deploying is optional. If you do it:

- Set a **budget alert** first. An alert warns you; it does not cap spending.
- Use the **smallest resources** and free-tier options where they exist; check the provider's current pricing page.
- Write the clean-up command, `terraform destroy`, in the README's "Costs and clean-up" section, and run it when you finish.

## The interview angle

- **What is state for?** It maps your code to real resources, so Terraform knows what to change or destroy. Lose it and Terraform no longer knows what it manages.
- **What is state locking?** A lock on remote state so only one run can change it at a time.
- **What if two people apply at once?** Without locking, both runs read the same old state and can overwrite each other's changes or corrupt the state. With locking, the second run waits or fails with a lock error.
- **What is drift?** A difference between the real infrastructure and the code, often from a manual console change. `terraform plan` shows it; the fix is to bring the code and reality back in line, then stop making manual changes.

## Try it

1. In your Codespace, create `infra/` with the three files above.
2. Add the `terraform` job to `.github/workflows/ci.yml`, commit on a branch and open a pull request.
3. Watch the job pass. Then add extra spaces before an `=` in `main.tf`, push, and watch `fmt -check` fail.
4. Fix the formatting and merge. You never ran `apply`, so nothing was created and there is nothing in the cloud to clean up.

## Common mistakes

- **Committing state files or `.tfvars` with real values**; state can contain secrets.
- **Hard-coded names and regions** everywhere instead of variables.
- **Running `apply` from a laptop** with no plan review.
- **Forgetting `-backend=false`** in CI, so `init` tries to reach remote state and fails without credentials.
- **Leaving resources running** after a demo.

## Key terms

- **Infrastructure as code:** managing infrastructure through files a tool applies.
- **Provider:** a plugin that talks to a platform's API.
- **State:** Terraform's record of the resources it manages.
- **Plan / apply:** preview a change, then carry it out.
- **State locking:** stops two runs changing state at the same time.
- **Drift:** a difference between real infrastructure and the code.
