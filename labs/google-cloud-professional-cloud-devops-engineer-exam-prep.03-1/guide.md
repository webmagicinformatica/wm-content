# Lab: Provision lab resources with Terraform and remote state

**Goal:** keep Terraform state in a versioned Cloud Storage bucket, then use Terraform to create the Artifact Registry repository `devops-repo` and the service account `ci-builder` that the CI/CD labs use.

**Where and cost:** Cloud Shell and the Google Cloud console in your `devops-lab-<your initials>` project, about 15 minutes. The state bucket holds a few kilobytes and an empty repository stores nothing, so the cost is close to zero. Images you push later count towards Artifact Registry storage, which has a small free allowance; check the current pricing page.

**Before you start:** you need the lab project from the first lab, with `PROJECT_ID` and `REGION=us-central1` exported in `~/.bashrc` and the Artifact Registry and IAM APIs enabled.

## 1. Create the state bucket

1. Open the console, select your lab project and click **Activate Cloud Shell** in the top bar.
2. Check your variables:

```bash
source ~/.bashrc
echo "$PROJECT_ID $REGION"
```

You should see your project ID and `us-central1`.

3. Create the bucket and turn on object versioning:

```bash
gcloud storage buckets create gs://$PROJECT_ID-tfstate \
  --location=us-central1 --uniform-bucket-level-access
gcloud storage buckets update gs://$PROJECT_ID-tfstate --versioning
```

4. In the console, open **Cloud Storage > Buckets**, click `<your project ID>-tfstate` and open the **Protection** tab. **Object versioning** should show as on.

Console alternative: **Cloud Storage > Buckets > Create**, Name: `<your project ID>-tfstate`, Location type: **Region**, `us-central1`, Access control: **Uniform**; then turn on **Object versioning** on the Protection tab.

## 2. Write the Terraform configuration

1. Create the folder:

```bash
mkdir -p ~/devops-lab/infra && cd ~/devops-lab/infra
```

2. Write `main.tf`. The backend block can't use variables, so the shell fills in your bucket name now (the heredoc is unquoted on purpose):

```bash
cat > main.tf <<EOF
terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 6.0"
    }
  }
  backend "gcs" {
    bucket = "$PROJECT_ID-tfstate"
    prefix = "devops-lab"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

variable "project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "us-central1"
}

resource "google_artifact_registry_repository" "devops_repo" {
  location      = var.region
  repository_id = "devops-repo"
  format        = "DOCKER"
  description   = "Container images for hello-devops"
}

resource "google_service_account" "ci_builder" {
  account_id   = "ci-builder"
  display_name = "CI builder for hello-devops"
}

output "repository" {
  value = google_artifact_registry_repository.devops_repo.id
}
EOF
```

3. Give Terraform your project ID:

```bash
echo "project_id = \"$PROJECT_ID\"" > terraform.tfvars
```

4. Run `cat main.tf | grep bucket` and check that the bucket line shows your real project ID, not `$PROJECT_ID`.

## 3. Initialise, plan and apply

1. Initialise:

```bash
terraform init
```

Expect "Successfully configured the backend "gcs"" and "Terraform has been successfully initialized". Terraform also writes `.terraform.lock.hcl`, which pins the provider version.

2. Plan:

```bash
terraform plan
```

Read it before you go on. You should see two resources marked `+` (create), the repository and the service account, and the line `Plan: 2 to add, 0 to change, 0 to destroy.`

3. Apply:

```bash
terraform apply
```

Terraform shows the same plan and asks for confirmation. Type `yes` only if it still says 2 to add. When it finishes you'll see `Apply complete! Resources: 2 added` and the `repository` output.

## 4. Make a small change

1. Change the description in place:

```bash
sed -i 's/Container images for hello-devops/Docker images for the hello-devops service/' main.tf
terraform plan
```

2. This time the plan shows the repository marked `~` (update in-place), with one line changing `description`, and `Plan: 0 to add, 1 to change, 0 to destroy.` Nothing is destroyed or replaced.
3. Apply it with `terraform apply` and type `yes`.

## 5. Look at the state

1. List the state objects:

```bash
gcloud storage ls -r gs://$PROJECT_ID-tfstate
```

You'll see `gs://<your project ID>-tfstate/devops-lab/default.tfstate`.

2. List all versions of it:

```bash
gcloud storage ls -a gs://$PROJECT_ID-tfstate/devops-lab/
```

Each apply wrote a new generation, so you see several entries with `#` and a generation number. These are the earlier copies versioning lets you recover.

3. In the console, open **Artifact Registry > Repositories** and confirm `devops-repo` (Format: Docker, Location: us-central1) with the new description. Open **IAM & Admin > Service Accounts** and find `ci-builder`.

## Check your work

You are done when:

- `gcloud artifacts repositories list --location us-central1` shows `devops-repo`.
- `gcloud iam service-accounts list --filter="email:ci-builder@"` shows `ci-builder`.
- `gcloud storage ls -r gs://$PROJECT_ID-tfstate` shows `devops-lab/default.tfstate`.

## Clean up

Keep `devops-repo`, `ci-builder` and the state bucket: the CI/CD labs build images into the repository as `ci-builder`. Never edit or delete the state file by hand.

At the end of the course, remove everything with:

```bash
cd ~/devops-lab/infra && terraform destroy
gcloud storage rm --recursive --all-versions gs://$PROJECT_ID-tfstate
```

The second command deletes the bucket and every state version in it.
