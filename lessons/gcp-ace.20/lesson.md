# Cloud Foundation Fabric and FAST: a landing zone from ready-made Terraform

A company is about to move dozens of teams onto Google Cloud. Before the first workload arrives, it needs folders, projects, a shared network, logging, organization policies and the service accounts that will run all of it. Writing that Terraform from nothing takes months. Cloud Foundation Fabric and its FAST stages give you a tested starting point.

## Cloud Foundation Fabric

**Cloud Foundation Fabric** is an open-source collection of Terraform code maintained by Google Cloud engineers in the `GoogleCloudPlatform/cloud-foundation-fabric` repository on GitHub. It has three parts:

- **Modules**: small, composable building blocks, such as `project`, `folder`, `net-vpc`, `iam-service-account`, `gcs` and GKE cluster modules.
- **Blueprints**: worked examples that combine modules for a pattern, such as a Shared VPC or a data platform.
- **FAST**: a full landing zone built from the modules.

## FAST: a staged landing zone

**FAST** (Fabric FAST) sets up an organization's foundation in **stages**. Each stage is a separate Terraform root module that you apply in order, and each one hands its outputs to the next.

| Stage | What it creates |
|---|---|
| Bootstrap | Organization-level IAM and policies, billing roles, an automation project, the service accounts and the Cloud Storage buckets that hold Terraform state, audit log sinks |
| Resource management | The folder hierarchy, and a service account and state bucket for each later stage; a project factory for creating projects from simple files |
| Security | Centralised Cloud KMS keys and related security settings |
| Networking | Shared VPC hosts, subnets, Cloud NAT, DNS, firewall policies and hybrid connectivity such as Cloud VPN |
| Project and application stages | Projects for teams and workloads, for example GKE or data platforms |

Stage names, numbering and contents change between FAST releases, so read the FAST README for the release you use.

## Why stages

- **Small permissions**: each stage runs as its **own service account**, with only the roles it needs. The networking stage can manage the network folder but not the security keys.
- **Separate state**: each stage keeps its **own state bucket**, so a mistake in one stage can't damage another's state, and different teams can own different stages.
- **Clear hand-offs**: a stage writes its outputs, such as folder IDs and provider settings, for the next stage to read.

## What you need first

- An **organization** (from Cloud Identity or Google Workspace).
- A **billing account**.
- An **administrator** with organization-level roles who runs the **bootstrap stage once** with their own credentials. After that, stages run as the automation service accounts through impersonation, and the administrator's broad access can be reduced.

```bash
gcloud auth application-default login
cd fast/stages/0-bootstrap
terraform init
terraform apply
```

The folder name shown matches recent releases; follow the README for yours.

## Using one Fabric module in your own Terraform

You don't have to adopt all of FAST. Any module can be used on its own. Pin the source to a release tag so upgrades happen only when you choose:

```hcl
module "app_project" {
  source          = "github.com/GoogleCloudPlatform/cloud-foundation-fabric//modules/project?ref=RELEASE_TAG"
  name            = "app-prod"
  parent          = "folders/123456789"
  billing_account = "ABCDEF-123456-ABCDEF"
  services        = ["run.googleapis.com", "sqladmin.googleapis.com"]
}
```

Replace `RELEASE_TAG` with a tag from the repository's releases page; the folder and billing IDs are placeholders.

## Where it sits

- **Google Cloud Setup** in the console guides you through a foundation with forms (organization, users and groups, hierarchy, billing, networking, logging) and can export Terraform. It suits a quick, guided start.
- **FAST** suits teams that want the whole foundation as code, reviewed in pull requests and extended over time.
- **Infrastructure Manager** is Google Cloud's managed service for running Terraform, so you can apply Fabric modules or FAST stages without your own Terraform runners.

## Worked example

A platform team forks the repository, sets the organization ID and billing account in the bootstrap variables, and the organization administrator runs bootstrap once. The team then applies resource management, security and networking as the stage service accounts. Application teams get projects from the project factory by adding a short YAML file in a pull request.

## Try it

1. Open the `cloud-foundation-fabric` repository and read the FAST README and the bootstrap stage's README.
2. Look at the `modules/project` README and list the variables it accepts.
3. In a sandbox project, write a small configuration that uses the `gcs` module, pinned to a release tag, and run `terraform plan`.
4. If you applied it, clean up with `terraform destroy`.

## Exam tips

- "A ready-made, Google-maintained Terraform landing zone" points to Fabric FAST.
- FAST stages each use their own service account and state, which keeps permissions to least privilege.
- Bootstrap needs an organization, a billing account and an administrator who runs it once.
- To run Terraform as a managed service on Google Cloud, use Infrastructure Manager.

## Key terms

- **Landing zone**: the foundation of hierarchy, identity, network, security and logging that workloads land in.
- **Module**: a reusable Terraform building block.
- **Stage**: a FAST Terraform root module applied in order.
- **Project factory**: a stage that creates projects from simple configuration files.
- **State bucket**: a Cloud Storage bucket that stores Terraform state.
