# Lab: Provision governed infrastructure with Infrastructure Manager: preview, apply, revise and delete

**Goal:** see managed Terraform as a platform team would offer it. You give Infrastructure Manager a small Terraform configuration and a service account with only the roles it needs, preview the change, apply it, change an input to create a second revision, and delete the deployment so its resources go with it. Infrastructure Manager keeps the state, the revisions and the logs for you.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 30 minutes. Infrastructure Manager runs Terraform on Cloud Build, so you use a few build-minutes from the free allowance, and the state is stored in a small Cloud Storage bucket. The configuration creates one empty bucket. The default Terraform version is the one with no Infrastructure Manager charge. Expect a cost of a few cents at most.

**Before you start:** watch the lessons "Service catalogs and governed self-service: Service Catalog, Application Design Center and Infrastructure Manager" and "Infrastructure as code on Google Cloud: Terraform, Infrastructure Manager, Config Connector, Helm and Application Design Center". Continue in the project from the first lab. Your user account is an Owner of the project.

## Step 1: Enable the API and create the service account

Infrastructure Manager acts as a service account you choose. That account, not the person who starts the deployment, needs the roles to create the resources: this is how self-service stays governed.

```bash
gcloud services enable config.googleapis.com cloudbuild.googleapis.com
export PROJECT_ID=$(gcloud config get-value project)
export REGION=us-central1
gcloud iam service-accounts create infra-deployer --display-name="Infrastructure Manager deployer"
export IM_SA=infra-deployer@${PROJECT_ID}.iam.gserviceaccount.com
for ROLE in roles/config.agent roles/storage.admin; do
  gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:${IM_SA}" \
    --role=$ROLE --condition=None --quiet > /dev/null && echo "Granted $ROLE"
done
```

You see two `Granted` lines. **Cloud Infrastructure Manager Agent** (`roles/config.agent`) lets the service account run deployments and write their logs and state. **Storage Admin** is for the one resource type this configuration creates. A catalogue entry that created networks would need network roles instead.

## Step 2: Write the Terraform configuration

```bash
mkdir -p ~/im-lab && cd ~/im-lab
cat > main.tf <<'EOF'
variable "project_id" {
  type = string
}

variable "bucket_name" {
  type = string
}

variable "retention_days" {
  type    = number
  default = 30
}

resource "google_storage_bucket" "team_data" {
  project                     = var.project_id
  name                        = var.bucket_name
  location                    = "US-CENTRAL1"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = true

  lifecycle_rule {
    condition {
      age = var.retention_days
    }
    action {
      type = "Delete"
    }
  }

  labels = {
    managed-by = "infra-manager"
  }
}

output "bucket_url" {
  value = google_storage_bucket.team_data.url
}
EOF
```

The bucket is the kind of approved building block a platform team publishes: secure defaults (no public access, uniform access) are fixed, and only the name and retention can change. `force_destroy` lets the lab delete it even if it holds files.

## Step 3: Preview the deployment

A preview runs `terraform plan` in Infrastructure Manager without changing anything.

```bash
export DEPLOYMENT=projects/${PROJECT_ID}/locations/${REGION}/deployments/team-data
gcloud infra-manager previews create projects/${PROJECT_ID}/locations/${REGION}/previews/team-data-preview \
  --service-account=projects/${PROJECT_ID}/serviceAccounts/${IM_SA} \
  --local-source=. \
  --input-values=project_id=${PROJECT_ID},bucket_name=${PROJECT_ID}-team-data
```

The command uploads the folder, waits for the plan and ends with the preview's details, with state `SUCCEEDED`. Read the result in the console: **Infrastructure Manager > Previews > team-data-preview** shows the plan, with one resource to add (`google_storage_bucket.team_data`).

**CLI alternative:** `gcloud infra-manager previews export projects/${PROJECT_ID}/locations/${REGION}/previews/team-data-preview` prints signed URLs from which you can download the plan files.

## Step 4: Apply it

```bash
gcloud infra-manager deployments apply $DEPLOYMENT \
  --service-account=projects/${PROJECT_ID}/serviceAccounts/${IM_SA} \
  --local-source=. \
  --input-values=project_id=${PROJECT_ID},bucket_name=${PROJECT_ID}-team-data
```

This takes two or three minutes. It ends with the deployment in state `ACTIVE`. Check the bucket and the deployment:

```bash
gcloud storage buckets describe gs://${PROJECT_ID}-team-data --format="yaml(labels,lifecycle_config)"
gcloud infra-manager deployments describe $DEPLOYMENT --format="yaml(state,latestRevision)"
```

The bucket has the label `managed-by: infra-manager` (plus `goog-terraform-provisioned: true`, which the Terraform provider adds) and a lifecycle rule with `age: 30`. The deployment shows `state: ACTIVE` and its first revision, `r-0`.

**UI alternative:** **Infrastructure Manager > Deployments > team-data** shows the revision, the created resource, the Terraform outputs and a link to the Cloud Build log.

## Step 5: Change an input and create a new revision

The team now needs 90-day retention:

```bash
gcloud infra-manager deployments apply $DEPLOYMENT \
  --service-account=projects/${PROJECT_ID}/serviceAccounts/${IM_SA} \
  --local-source=. \
  --input-values=project_id=${PROJECT_ID},bucket_name=${PROJECT_ID}-team-data,retention_days=90
gcloud infra-manager revisions list --deployment=$DEPLOYMENT
gcloud storage buckets describe gs://${PROJECT_ID}-team-data --format="yaml(lifecycle_config)"
```

The revisions list shows two revisions, and the bucket's lifecycle rule now says `age: 90`. Each revision records the inputs, the source and the result: an audit trail for who changed what.

## Step 6: See what happens to changes made by hand

Change the bucket outside Infrastructure Manager, then apply the same configuration again:

```bash
gcloud storage buckets update gs://${PROJECT_ID}-team-data --update-labels=managed-by=someone-else
gcloud infra-manager deployments apply $DEPLOYMENT \
  --service-account=projects/${PROJECT_ID}/serviceAccounts/${IM_SA} \
  --local-source=. \
  --input-values=project_id=${PROJECT_ID},bucket_name=${PROJECT_ID}-team-data,retention_days=90
gcloud storage buckets describe gs://${PROJECT_ID}-team-data --format="value(labels)"
```

The label is back to `managed-by=infra-manager` (next to `goog-terraform-provisioned=true`), because the configuration says so. In a governed platform, changes go through the configuration, not the console. Write down for your notes how Service Catalog and Application Design Center sit on top of this: they let teams pick approved configurations like this one without writing Terraform.

## Check your work

- The preview `team-data-preview` succeeded before anything was created.
- `gcloud infra-manager revisions list --deployment=...` shows three revisions.
- The bucket's lifecycle rule is 90 days.

## Clean up

Deleting the deployment destroys the resources it created:

```bash
gcloud infra-manager deployments delete $DEPLOYMENT --quiet
gcloud infra-manager previews delete projects/${PROJECT_ID}/locations/${REGION}/previews/team-data-preview --quiet
for ROLE in roles/config.agent roles/storage.admin; do
  gcloud projects remove-iam-policy-binding $PROJECT_ID --member="serviceAccount:${IM_SA}" \
    --role=$ROLE --condition=None --quiet > /dev/null
done
gcloud iam service-accounts delete $IM_SA --quiet
rm -rf ~/im-lab
```

Check that `gcloud storage ls gs://${PROJECT_ID}-team-data` now fails with `not found`. Infrastructure Manager may leave a bucket for its uploaded sources and state, with a name that includes `blueprint-config` or `infra-manager`; list buckets with `gcloud storage buckets list --format="value(name)"` and delete it if only this lab used it.

## Troubleshooting

- **The apply fails with `Error 403` creating the bucket.** `infra-deployer` is missing **Storage Admin**. Grant it, wait a minute and apply again.
- **`PERMISSION_DENIED` about Cloud Build or logs.** `infra-deployer` is missing **Cloud Infrastructure Manager Agent**. Grant `roles/config.agent`.
- **`The requested bucket name is not available`.** Someone else has that name. Use another `bucket_name`, for example with `-2` at the end.
- **The deployment is stuck in `FAILED`.** Read the Cloud Build log linked from the deployment's page in the console; the Terraform error is near the end.
