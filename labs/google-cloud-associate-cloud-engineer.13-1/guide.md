# Lab: Create and change resources with Terraform in Cloud Shell

**Goal:** create, change and destroy Google Cloud resources with Terraform, see how it handles resources it doesn't manage, and review an AI suggestion before using it.

**Where and cost:** your `ace-lab` project, in Cloud Shell (Terraform is installed there) and the console. About 25 minutes. An empty bucket and a VPC cost nothing; the hand-made VM costs a little until you delete it.

**Before you start:** use the project and region from the first lab. Choose a globally unique bucket name, for example `PROJECT_ID-ace-tf`.

## Write the configuration

1. Create a folder and the configuration:

   ```bash
   mkdir ace-tf && cd ace-tf
   cat > main.tf <<'TF'
   variable "project" {}
   variable "region" { default = "us-central1" }
   variable "bucket" {}

   provider "google" {
     project = var.project
     region  = var.region
   }

   resource "google_storage_bucket" "data" {
     name                        = var.bucket
     location                    = var.region
     uniform_bucket_level_access = true
     force_destroy               = true
   }

   resource "google_compute_network" "vpc" {
     name                    = "ace-tf-vpc"
     auto_create_subnetworks = false
   }

   resource "google_compute_subnetwork" "sub" {
     name          = "ace-tf-sub"
     network       = google_compute_network.vpc.id
     region        = var.region
     ip_cidr_range = "10.20.0.0/24"
   }
   TF
   cat > terraform.tfvars <<VARS
   project = "$(gcloud config get-value project)"
   bucket  = "$(gcloud config get-value project)-ace-tf"
   VARS
   ```

## Create the resources

2. Initialise, plan and apply:

   ```bash
   terraform init
   terraform plan
   terraform apply
   ```

   `init` downloads the Google provider. `plan` shows `3 to add`. Type `yes` at the apply prompt; it ends with `Apply complete! Resources: 3 added`. Check the bucket in **Cloud Storage > Buckets** and the network in **VPC network > VPC networks**.

## Change a resource

3. Add a label to the bucket. In `main.tf`, inside the `google_storage_bucket` block, add:

   ```hcl
   labels = { env = "lab" }
   ```

   Use `nano main.tf` or the Cloud Shell Editor.
4. Plan and apply again:

   ```bash
   terraform plan
   terraform apply
   ```

   The plan shows `1 to change` with `~ update in-place`. Nothing is recreated.

## Add something by hand

5. In the console, go to **Compute Engine > VM instances > Create instance**: name `ace-hand-vm`, region `us-central1`, zone `us-central1-a`, machine type `e2-micro`, and under **Networking**, network `ace-tf-vpc`, subnetwork `ace-tf-sub`, external IPv4 address **None**. Select **Create**.
6. Run `terraform plan` again. It reports `No changes`: Terraform only tracks resources in its state, so the VM is invisible to it. That's why mixing hand-made and Terraform-made resources causes drift.

## Review an AI suggestion

7. Ask an assistant about your file. Open the **Gemini** panel in the console, paste the file and ask: `Explain main.tf and suggest one improvement.` If you already use a coding agent in the terminal, such as Antigravity CLI (`agy`) or Gemini CLI, you can ask it instead; since June 2026 Gemini CLI no longer accepts the free sign-in with a personal Google account.
8. Read the suggestion critically: does it match the provider's documentation, and would it change or recreate anything? If you want to try it, apply it only after `terraform plan` shows exactly the change you expect.

## Check your work

- `terraform apply` created and then updated the bucket and the VPC.
- `terraform state list` shows `google_compute_network.vpc`, `google_compute_subnetwork.sub` and `google_storage_bucket.data`.

## Clean up

Delete the hand-made VM first, because Terraform can't delete a subnet that still has a VM in it:

```bash
gcloud compute instances delete ace-hand-vm --zone=us-central1-a --quiet
terraform destroy
```

Type `yes`. The output ends with `Destroy complete! Resources: 3 destroyed`. Check the console to confirm the bucket and VPC are gone.
