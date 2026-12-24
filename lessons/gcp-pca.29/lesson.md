# Service catalogs and governed self-service: Service Catalog, Application Design Center and Infrastructure Manager

A product team needs a new web application environment. They open a ticket with the platform team, wait two weeks, and get a project that is slightly different from the last one. Another team gets tired of waiting and builds its own, with a public database and no budget alert. Both outcomes are bad. **Governed self-service** gives teams a catalogue of approved, ready-made solutions they can deploy themselves in minutes, while the platform team's guardrails are already built in.

## Why a catalogue

- **Speed for teams**: no tickets for standard needs; deploy a tested template on demand.
- **Guardrails for the platform team**: every deployment follows the same security, network, logging and cost rules.
- **Consistency**: environments look alike, so support, audits and troubleshooting are easier.

The platform team's job shifts from building each environment to building and maintaining the templates.

## The Google Cloud building blocks

| Tool | What it does | Typical use |
|---|---|---|
| **Service Catalog** | Lets administrators share approved Terraform configurations and solutions with internal users, who deploy them from a catalogue | A simple list of approved solutions; check the current documentation for its status and features |
| **Application Design Center** | Platform teams publish **templates** in shared catalogues; developers build **application designs** from them and deploy them as governed applications registered in App Hub | Multi-component applications, such as a three-tier web app |
| **Infrastructure Manager** | Runs Terraform for you on Google Cloud, stores the **state**, keeps a **revision history**, and supports previews | The deployment engine behind templates and pipelines |
| **Cloud Marketplace** and **Private Marketplace** | Third-party and Google products; a private marketplace limits what users see to an approved list | Approved third-party software |

### Application Design Center

Platform administrators create templates from Google Cloud components, such as Cloud Run, Cloud SQL and a load balancer, with settings fixed or left open as parameters. They share the templates through catalogues. A developer picks a template, sets the open parameters, and deploys. The result is an **application**, grouped in App Hub, so it can be monitored and managed as one unit. Gemini Cloud Assist can help draft designs.

### Infrastructure Manager

Infrastructure Manager takes Terraform from a Git repository, a Cloud Storage bucket or a local folder and applies it with a service account you choose. Google stores the Terraform state and keeps each **revision**, so you can see what changed and when. You do not have to run your own Terraform servers or state buckets.

## Guardrails behind self-service

Self-service is safe only if the limits are enforced by the platform, not by the template alone:

- **Organization policies** on the folder where teams deploy: allowed regions, no external IPs, no service account keys.
- **Budgets and alerts** on each team's projects. Budgets alert; they do not stop spending by themselves.
- **Labels** such as `team`, `env` and `cost-centre` set by every template, so costs can be split.
- **Naming conventions** built into templates, so resources are easy to find and audit.
- A deployment **service account** with only the roles the template needs; developers do not need broad roles themselves.

## Measuring it

- **Adoption**: how many deployments use catalogue templates, and how many environments are still built by hand.
- **Lead time**: how long from request to a working environment.
- **Cost per team**: export billing data to BigQuery and group it by labels.

Low adoption usually means the templates are missing something teams need. Treat the catalogue as a product with users.

## Worked example: a three-tier web app on demand

The platform team publishes a "three-tier web app" template: a load balancer, Cloud Run, Cloud SQL with high availability, CMEK, logging and labels. A developer chooses it, sets the application name and region, and deploys it. Behind the scenes Infrastructure Manager runs the Terraform into a new project in the team's folder, where organization policies already apply:

```bash
gcloud infra-manager deployments apply \
  projects/PROJECT_ID/locations/us-central1/deployments/web-app \
  --service-account=projects/PROJECT_ID/serviceAccounts/im-deployer@PROJECT_ID.iam.gserviceaccount.com \
  --git-source-repo=https://github.com/example-org/templates.git \
  --git-source-directory=three-tier-web --git-source-ref=main \
  --input-values=project_id=PROJECT_ID,region=us-central1

gcloud infra-manager revisions list --deployment=web-app --location=us-central1
```

If the developer tries a region outside the allowed list, the organization policy refuses it. The budget alert and labels are in place from the first minute.

## Try it

1. In a test project, enable the Infrastructure Manager API: `gcloud services enable config.googleapis.com`.
2. Create a service account `im-deployer` and grant it `roles/config.agent` and `roles/storage.admin` on the project.
3. In an empty folder, write a `main.tf` with a `variable "project_id"` and one `google_storage_bucket` resource that uses it.
4. Deploy it: `gcloud infra-manager deployments apply projects/PROJECT_ID/locations/us-central1/deployments/try-im --service-account=projects/PROJECT_ID/serviceAccounts/im-deployer@PROJECT_ID.iam.gserviceaccount.com --local-source=. --input-values=project_id=PROJECT_ID`.
5. Open **Infrastructure Manager** in the console and look at the deployment and its revision.
6. Clean up: `gcloud infra-manager deployments delete projects/PROJECT_ID/locations/us-central1/deployments/try-im --delete-policy=delete`, then delete the service account.

## Exam tips

- "Let teams provision approved configurations themselves" points to a catalogue (Service Catalog or Application Design Center) backed by Terraform.
- "Managed Terraform with state and history, no servers to run" is Infrastructure Manager.
- Guardrails come from organization policies, budgets and labels on the folder, not only from the template.
- "Only approved third-party products" points to a private marketplace.

## Key terms

- **Governed self-service:** teams provision on their own within limits the platform enforces.
- **Template:** a reusable, approved definition of infrastructure with parameters.
- **Revision:** one recorded run of a deployment in Infrastructure Manager.
- **Label:** a key and value on a resource, used for cost and ownership.
