# Lab: Create and destroy infrastructure with Terraform in Cloud Shell

**Goal**: describe a small network and a VM in Terraform, keep the state in a Cloud Storage bucket, apply it, change it in place, and destroy it again so nothing is left.

**Where and cost**: your lab project, in Cloud Shell and the Google Cloud console. About 30 minutes. **The VM costs money while it runs**: an e2-micro is a few cents a day at most, and one e2-micro in `us-central1` may fall within the Compute Engine free tier. The network, firewall rule and state bucket cost nothing or next to nothing. The lab ends with `terraform destroy`.

**Before you start**

- Continue in Cloud Shell with your lab project. Run `echo $PROJECT_ID $REGION $ZONE` to check your variables.
- Terraform is already installed in Cloud Shell. Run `terraform version`; it prints a version line.
- The Compute Engine API should be on from the first lab. If not, run `gcloud services enable compute.googleapis.com`.

## 1. Create a state bucket

Terraform records what it created in a **state** file. Keeping it in a bucket, with versioning, protects it and lets a team share it.

```bash
gcloud storage buckets create gs://$PROJECT_ID-tfstate --location=us-central1 \
  --uniform-bucket-level-access --public-access-prevention
gcloud storage buckets update gs://$PROJECT_ID-tfstate --versioning
```

Both commands print a line naming the bucket. In the console, the bucket appears under **Cloud Storage > Buckets**, and its **Protection** tab shows **Object versioning** on.

## 2. Write the configuration

```bash
mkdir -p ~/tf-lab && cd ~/tf-lab
cat > main.tf <<'TF'
terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 6.0"
    }
  }
  backend "gcs" {
    prefix = "tf-lab"
  }
}

variable "project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "us-central1"
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_compute_network" "lab" {
  name                    = "tf-lab-vpc"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "lab" {
  name          = "tf-lab-subnet"
  region        = var.region
  network       = google_compute_network.lab.id
  ip_cidr_range = "10.10.0.0/24"
}

resource "google_compute_firewall" "ssh_from_iap" {
  name          = "tf-lab-allow-iap-ssh"
  network       = google_compute_network.lab.id
  source_ranges = ["35.235.240.0/20"]
  target_tags   = ["tf-lab"]

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
}

resource "google_compute_instance" "vm" {
  name         = "tf-lab-vm"
  zone         = "${var.region}-a"
  machine_type = "e2-micro"
  tags         = ["tf-lab"]

  labels = {
    env = "lab"
  }

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.lab.id
  }
}
TF
echo "project_id = \"$PROJECT_ID\"" > terraform.tfvars
cat terraform.tfvars
```

What it describes:

- The `google` provider from `hashicorp/google`, and a **GCS backend** that stores state under the prefix `tf-lab`. The bucket name is passed at `init`, because a backend block can't use variables.
- A custom VPC with no automatic subnets, one subnet, and a firewall rule that allows SSH only from Identity-Aware Proxy's address range to VMs tagged `tf-lab`.
- An e2-micro VM. Its `network_interface` has no `access_config` block, so it gets **no external IP**.

`cat` prints `project_id = "gcf-lab-ab"` with your ID. Terraform reads `terraform.tfvars` automatically.

## 3. Init, plan and apply

1. Initialise, giving the backend its bucket:

   ```bash
   terraform init -backend-config="bucket=$PROJECT_ID-tfstate"
   ```

   Terraform downloads the Google provider, configures the `gcs` backend, and ends by saying it has been successfully initialised.
2. Preview the changes:

   ```bash
   terraform plan
   ```

   The plan lists four resources, each marked `+ create`, and ends with `Plan: 4 to add, 0 to change, 0 to destroy.` Nothing has been created yet.
3. Apply:

   ```bash
   terraform apply
   ```

   Terraform shows the plan again and asks `Do you want to perform these actions?`. Type `yes`. It creates the network first, then the subnet and firewall rule, then the VM, and finishes with a line saying the apply is complete with 4 added.
4. See the resources in the console: **VPC network > VPC networks** shows `tf-lab-vpc` with `tf-lab-subnet`; **VPC network > Firewall** shows `tf-lab-allow-iap-ssh`; **Compute Engine > VM instances** shows `tf-lab-vm` with an internal IP and no external IP. The state file is in the bucket under `tf-lab/default.tfstate`.

## 4. Change a label in place

1. Change the VM's label and add a second one:

   ```bash
   sed -i 's/    env = "lab"/    env  = "lab-updated"\n    team = "learning"/' main.tf
   grep -A3 "labels" main.tf
   terraform plan
   ```

   `grep` shows the two labels. The plan marks `google_compute_instance.vm` with `~ update in-place`, shows the label change, and ends with `Plan: 0 to add, 1 to change, 0 to destroy.` Labels can change without recreating the VM.
2. Apply it with `terraform apply` and type `yes`. It finishes with 1 changed. In the console, the VM's **Details** tab shows the new labels.

## 5. Destroy and confirm

```bash
terraform destroy
```

Terraform lists all four resources with `- destroy` and asks you to confirm. Type `yes`. It deletes the VM first, then the rest, and finishes with a line saying the destroy is complete with 4 destroyed. Then check with gcloud:

```bash
gcloud compute instances list
gcloud compute networks list --filter="name=tf-lab-vpc"
```

Both print `Listed 0 items.` (or nothing).

## Check your work

- `terraform apply` created the VPC, subnet, firewall rule and VM.
- The label change showed as `~ update in-place`.
- After `terraform destroy`, `gcloud compute instances list` is empty.

## Clean up

With the resources destroyed, delete the state bucket, including all versions of the state file, and the local folder:

```bash
gcloud storage rm --recursive gs://$PROJECT_ID-tfstate
cd ~ && rm -rf ~/tf-lab
```

Keep `app-sa` and the lab project for the next lab; the last lab deletes the project.
