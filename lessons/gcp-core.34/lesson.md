# Infrastructure as code on Google Cloud: Terraform, Infrastructure Manager and Config Connector

Your team built a staging environment by clicking through the console over two weeks. Now you need production to match it exactly, and nobody remembers every setting. **Infrastructure as code (IaC)** solves this: you describe your resources in files, and a tool creates them. It is a recipe instead of a meal cooked from memory: anyone can cook it again and get the same dish.

## Why infrastructure as code

- **Repeatable**: the same files create staging and production the same way.
- **Reviewable**: changes go through pull requests, so a colleague sees what will change before it happens.
- **Versioned**: Git history shows who changed what, and you can return to an earlier version.
- **Drift detection**: when someone changes a resource by hand, the tool notices the difference between the files and reality.

## Terraform with the google provider

**Terraform** is the most common IaC tool on Google Cloud. It is already installed in **Cloud Shell**. You write **HCL** files with:

- A **provider** block: `google`, with a default project and region.
- **Resource** blocks: each one is a thing to create, such as a bucket or a VM.
- **Variables** for values that change between environments, and **outputs** for values you want to see or pass on, such as an IP address.
- A **backend** block: where Terraform keeps its **state**, the record of what it created.

```hcl
terraform {
  backend "gcs" {
    bucket = "example-tf-state-2731"
    prefix = "prod"
  }
}

provider "google" {
  project = "my-project"
  region  = "us-central1"
}

resource "google_storage_bucket" "reports" {
  name                        = "my-project-reports-2731"
  location                    = "US"
  uniform_bucket_level_access = true
}

resource "google_compute_instance" "web" {
  name         = "web-1"
  machine_type = "e2-micro"
  zone         = "us-central1-a"
  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
    }
  }
  network_interface {
    network = "default"
  }
}
```

Keep state in a **Cloud Storage backend**: the `gcs` backend stores state in a bucket and **locks** it while a run is in progress, so two people can't change the same environment at once. Turn on versioning on the state bucket so you can recover an earlier state.

### The workflow

| Command | What it does |
|---|---|
| `terraform init` | Downloads the provider and connects to the backend |
| `terraform plan` | Shows what would change: `+ create`, `~ update`, `- destroy` |
| `terraform apply` | Makes the changes after you confirm |
| `terraform destroy` | Deletes everything the configuration manages |

Always read the plan. A line ending in "Plan: 2 to add, 0 to change, 0 to destroy." tells you exactly what will happen.

## Ready-made modules

- **Cloud Foundation Toolkit** modules are tested Terraform modules for common Google Cloud resources, such as projects, networks and GKE clusters.
- **Fabric FAST** builds an organization-scale **landing zone**: folders, projects, networking, IAM and logging set up the same way for a whole company.

## Infrastructure Manager

**Infrastructure Manager** is Google's managed service that **runs Terraform for you**. You give it your configuration (from a Git repository, a Cloud Storage bucket or a local folder), and it runs Terraform in Google Cloud, keeps the **state**, and records each run as a **revision** you can inspect. You don't have to manage a state bucket or a runner. The older **Deployment Manager** is being retired, so new work should use Infrastructure Manager or Terraform; check the documentation for dates.

## Config Connector

**Config Connector** manages Google Cloud resources as **Kubernetes objects**. You write a YAML manifest for, say, a Cloud Storage bucket, apply it to a cluster, and Config Connector creates and keeps the bucket in Google Cloud. It suits teams that already run everything through Kubernetes and **GitOps** tools such as **Config Sync**, which applies what is in a Git repository to clusters. For Kubernetes apps themselves, **Helm** packages manifests into charts.

## AI help, and existing resources

- **Application Design Center** offers templates to design and deploy applications.
- **Gemini Cloud Assist**, the **Gemini CLI** and **Google Antigravity** can draft Terraform for you. Treat the output like a colleague's first draft: review it and run `terraform plan` before applying anything.
- To bring existing resources under code, `gcloud beta resource-config bulk-export --resource-format=terraform` exports a project's resources as Terraform files.

## Worked example

A team writes the configuration above. `terraform init` connects to the state bucket. `terraform plan` shows two `+ create` lines, for the bucket and the VM. A colleague reviews the plan in the pull request, then `terraform apply` creates both. Later, someone changes the VM's labels in the console; the next `plan` shows the drift as a `~ update`.

## Try it

1. In Cloud Shell, make a folder with a `main.tf` containing the provider and bucket blocks above (use your project ID and a unique bucket name; skip the backend block to keep state locally).
2. Run `terraform init`, then `terraform plan`, and read the `+ create` line.
3. Run `terraform apply` and type `yes`.
4. Check the bucket in **Cloud Storage > Buckets**.
5. Clean up: `terraform destroy` and type `yes`.

## Exam tips

- Repeatable, reviewable environments: infrastructure as code, with `terraform plan` before `apply`.
- Shared state with locking: a Cloud Storage (`gcs`) backend.
- Google-managed Terraform runs with state and revisions: Infrastructure Manager; Deployment Manager is being retired.
- Managing Google Cloud resources as Kubernetes objects: Config Connector.

## Key terms

- **State**: Terraform's record of the resources it manages.
- **Provider**: the plugin that talks to a platform's API.
- **Plan**: a preview of changes.
- **Drift**: a difference between the code and the real resources.
- **Landing zone**: a standard foundation for an organization.
