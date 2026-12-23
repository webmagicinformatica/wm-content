# Infrastructure as code on Google Cloud: Terraform, Infrastructure Manager, Config Connector, Helm and Application Design Center

Your team needs one more Cloud Storage bucket. One engineer writes Terraform, another applies a Kubernetes YAML file, and a third clicks through a template in the console. All three can work, and the exam expects you to know which one fits a given team. This page compares the main infrastructure-as-code (IaC) options on Google Cloud and gives you a way to choose.

## Why infrastructure as code

With IaC you describe resources in files, keep the files in Git and let a tool make the cloud match them. You get review before change, a history of who changed what, and the same result every time you run it. The tools differ in **who runs the engine**, **how state is kept** and **how drift is handled**. Drift is any difference between the files and what really exists, for example a setting changed by hand in the console.

## Terraform with the Google provider

Terraform reads `.tf` files written in HCL (HashiCorp Configuration Language), compares them with its **state file** and the real resources, and shows a **plan** before it changes anything. The `google` provider covers almost every Google Cloud service.

State matters. It maps each resource block to a real resource. Keep it in a **Cloud Storage bucket**, not on a laptop:

```hcl
terraform {
  backend "gcs" {
    bucket = "my-project-tfstate"
    prefix = "prod"
  }
}
```

- The `gcs` backend **locks** the state while a run is in progress, so two people can't apply at once.
- Turn on **object versioning** on the bucket so you can recover an earlier state if one is damaged.
- Limit who can read the bucket: state can contain sensitive values.

Terraform only sees drift when you run `plan`. Between runs, a manual change stays in place.

## Infrastructure Manager

**Infrastructure Manager** is Google's managed service for running Terraform. You give it a Terraform configuration (from a local folder, a Git repository or a Cloud Storage bucket) and a service account. It runs Terraform for you through **Cloud Build** and keeps the state for you.

- A **deployment** is one managed Terraform configuration.
- Each apply creates a **revision**, so you can see the history and its logs.
- A **preview** shows the plan without applying it, which suits a pull request check.

```bash
gcloud infra-manager deployments apply \
  projects/my-project/locations/us-central1/deployments/assets-bucket \
  --service-account=projects/my-project/serviceAccounts/infra@my-project.iam.gserviceaccount.com \
  --local-source=. \
  --inputs-file=prod.tfvars
```

It is still Terraform, so your modules and skills carry over. What you gain is no state bucket to manage, runs that use a service account instead of a person, and audit history in one place.

## Config Connector

**Config Connector** is a Kubernetes add-on that lets you manage Google Cloud resources as Kubernetes objects. You apply YAML with `kubectl`, and a controller creates the real resource:

```yaml
apiVersion: storage.cnrm.cloud.google.com/v1beta1
kind: StorageBucket
metadata:
  name: my-project-assets
spec:
  location: US-CENTRAL1
  uniformBucketLevelAccess: true
  versioning:
    enabled: true
```

The key difference is **continuous reconciliation**. The controller keeps checking, and if someone changes the bucket by hand, it puts the bucket back to match the YAML. That makes it a natural fit for **GitOps**, where a tool such as Config Sync applies whatever is in Git to the cluster. You need a GKE cluster to run it, so it suits teams that already live in Kubernetes.

## Helm, and where it stops

**Helm** packages Kubernetes applications as **charts**: templates plus a `values.yaml` file. You install a chart as a **release**, upgrade it and roll it back. Helm is about what runs **inside** a cluster: Deployments, Services, ConfigMaps. It doesn't create a VPC, a Cloud SQL instance or the cluster itself. For those you use Terraform, Infrastructure Manager or Config Connector. (A chart can contain Config Connector objects, but then Config Connector is doing the cloud work.)

## Application Design Center

**Application Design Center** works at the level of a whole application. You build an **application template** from **components**, such as a Cloud Run service, a database and a bucket, on a visual canvas, and connect them. Templates can be shared through a catalog so other teams start from an approved design. When you deploy a template, it becomes an **application** deployed with Terraform, and you can look at or export the Terraform behind it. Gemini Cloud Assist can help draft a design from a description.

It is newer than the other tools, and its console paths and features are still changing, so check the current documentation before you rely on a specific step.

## Choosing a tool

| Question | Lean towards |
|---|---|
| Team knows Terraform and wants full control | Terraform with a `gcs` backend |
| Terraform, but no state bucket or runner to look after | Infrastructure Manager |
| Team runs GKE and wants drift fixed automatically | Config Connector with GitOps |
| Packaging an app that runs in Kubernetes | Helm |
| Platform team offers approved application designs | Application Design Center |

Governance points the same way: managed runs with a service account (Infrastructure Manager, Application Design Center) give you a clear audit trail, and continuous reconciliation (Config Connector) gives you the strongest drift control.

## Try it

This uses Cloud Shell in your lab project and costs nothing.

1. Make a folder and a file:

```bash
mkdir -p ~/iac-try && cd ~/iac-try
cat > main.tf <<'EOF'
resource "google_storage_bucket" "try" {
  name                        = "iac-try-${var.project_id}"
  project                     = var.project_id
  location                    = "US-CENTRAL1"
  uniform_bucket_level_access = true
}
variable "project_id" { type = string }
EOF
```

2. Run `terraform init`, then `terraform plan -var="project_id=$(gcloud config get-value project)"`. Read the plan: one bucket to add.
3. You don't need to apply it. Clean up with `cd ~ && rm -rf ~/iac-try`.

## Exam tips

- "Fix manual changes automatically" or "Kubernetes-native" points to **Config Connector**.
- "Managed Terraform", "no state to manage" or "previews" points to **Infrastructure Manager**.
- Terraform state belongs in a **versioned Cloud Storage bucket** with the `gcs` backend, never on a laptop or in Git.
- Helm packages apps **inside** clusters; it is not the answer for creating cloud resources.
- **Application Design Center** is about application templates built from components, deployed as Terraform.

## Key terms

- **State**: Terraform's record of which real resource each block manages.
- **Drift**: a difference between your code and what really exists.
- **Deployment and revision**: an Infrastructure Manager configuration and one applied version of it.
- **Reconciliation**: a controller repeatedly making reality match the declared configuration.
- **Chart**: a Helm package of Kubernetes templates and default values.
- **Application template**: an Application Design Center design made of connected components.
