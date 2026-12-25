# Lab: Remote state with locking and migrating state

**Goal:** apply a small configuration with the default local backend, move its state into an S3-compatible bucket with `terraform init -migrate-state` and a partial backend configuration, then watch the state lock stop a second run.

**Where and cost:** your `tf-assoc-lab` GitHub Codespace with Terraform 1.12.2 and Docker. The bucket lives in SeaweedFS, an open source storage server with an Amazon S3-compatible API, running in a container, so Terraform's real `s3` backend works without an AWS account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-assoc-lab` Codespace. You need two terminals later; the **+** in the terminal panel opens a second one.

## 1. Start an S3-compatible store

1. Start SeaweedFS with its S3 API on port 8333. Its data lives in memory (`--tmpfs`), which is enough for a lab:

   ```bash
   docker run -d --name seaweedfs --tmpfs /data -p 8333:8333 \
     chrislusf/seaweedfs:4.59 server -s3 -dir=/data
   sleep 10
   curl -s -o /dev/null -w '%{http_code}\n' localhost:8333
   ```

   The last command prints `200` when the server is ready. If it prints `000`, wait a few seconds and run it again.
2. Create a bucket named `tf-state` and list the buckets:

   ```bash
   curl -s -X PUT localhost:8333/tf-state -o /dev/null -w '%{http_code}\n'
   curl -s localhost:8333/ | grep -o '<Name>[^<]*</Name>'
   ```

   The first command prints `200`, the second `<Name>tf-state</Name>`. This lab store has no access control. A real state bucket needs versioning, encryption and strict access, because state can hold secrets in plain text.

## 2. Apply with the local backend

3. Create the configuration. It has no `backend` block, so Terraform uses the **local** backend:

   ```bash
   mkdir -p /workspaces/tf-assoc-lab/09-state && cd /workspaces/tf-assoc-lab/09-state
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
     }
   }

   provider "docker" {}

   variable "release" {
     description = "Release label on the container."
     type        = string
     default     = "1.0"
   }

   resource "docker_image" "nginx" {
     name         = "nginx:1.27-alpine"
     keep_locally = true
   }

   resource "docker_container" "web" {
     name  = "state-web"
     image = docker_image.nginx.image_id

     ports {
       internal = 80
       external = 8191
     }

     labels {
       label = "release"
       value = var.release
     }
   }
   EOF
   terraform init
   terraform apply
   ```

   Type `yes`. The apply ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.`
4. Look at the local state:

   ```bash
   ls -l terraform.tfstate
   terraform state pull | head -6
   ```

   `terraform.tfstate` is a few kilobytes. `state pull` prints it as JSON, starting with `"version": 4`, `"terraform_version": "1.12.2"`, a `serial` (it goes up with every change) and a `lineage` (the identity of this state).

## 3. Add the s3 backend and migrate

5. Add a `backend "s3"` block with the values that are the same for everyone. `use_lockfile = true` turns on S3 native locking: a `.tflock` object next to the state while a run holds the lock.

   ```bash
   cat > backend.tf <<'EOF'
   terraform {
     backend "s3" {
       bucket       = "tf-state"
       key          = "09-state/terraform.tfstate"
       region       = "us-east-1"
       use_lockfile = true
     }
   }
   EOF
   ```

6. Put the rest in a **partial configuration** file. A `backend` block cannot use variables, so settings that change per environment, or credentials, are passed at init time with `-backend-config`:

   ```bash
   cat > backend.hcl <<'EOF'
   endpoints = {
     s3 = "http://localhost:8333"
   }
   use_path_style              = true
   skip_credentials_validation = true
   skip_requesting_account_id  = true
   skip_metadata_api_check     = true
   skip_region_validation      = true
   skip_s3_checksum            = true
   access_key                  = "lab"
   secret_key                  = "lab-secret"
   EOF
   ```

   The `skip_*` settings switch off checks that only make sense against AWS. The keys are dummy values for this store.
7. Run a plan before migrating:

   ```bash
   terraform plan
   ```

   It fails with `Error: Backend initialization required, please run "terraform init"` and the reason `Initial configuration of the requested backend "s3"`. Any change to the backend needs `init`.
8. Migrate:

   ```bash
   terraform init -backend-config=backend.hcl -migrate-state
   ```

   Terraform asks `Do you want to copy existing state to the new backend?`. Type `yes`. It prints `Successfully configured the backend "s3"!` and `Terraform has been successfully initialized!`.
9. Check where the state lives now:

   ```bash
   curl -s "localhost:8333/tf-state?list-type=2" | grep -o '<Key>[^<]*</Key>'
   ls -l terraform.tfstate*
   terraform plan
   ```

   The bucket holds `<Key>09-state/terraform.tfstate</Key>`. The local `terraform.tfstate` is now 0 bytes and `terraform.tfstate.backup` holds the old copy. The plan says `No changes. Your infrastructure matches the configuration.`: the same state, in a new place. Delete the old local files so nobody uses them by mistake:

   ```bash
   rm -f terraform.tfstate terraform.tfstate.backup
   ```

## 4. Hold the lock and read it

10. In the first terminal, start an apply and **leave it waiting** at `Enter a value:`. A run holds the lock until it ends, including while it waits for you:

    ```bash
    terraform apply -var release=2.0
    ```

11. In the second terminal:

    ```bash
    cd /workspaces/tf-assoc-lab/09-state
    curl -s "localhost:8333/tf-state?list-type=2" | grep -o '<Key>[^<]*</Key>'
    terraform plan
    ```

    The bucket now also holds `09-state/terraform.tfstate.tflock`. The plan fails with `Error: Error acquiring the state lock` and a `Lock Info` box: `ID` (a UUID), `Path: tf-state/09-state/terraform.tfstate`, `Operation: OperationTypeApply`, `Who`, `Version: 1.12.2` and `Created`.
12. Wait for the lock instead of failing:

    ```bash
    terraform plan -lock-timeout=60s
    ```

    It prints `Acquiring state lock. This may take a few moments...` and waits. Go back to the first terminal and type `no`: the apply prints `Apply cancelled.` and releases the lock, and the plan in the second terminal finishes with `No changes.`

    Exam check: when is `terraform force-unlock <LOCK_ID>` safe? **Only when you are sure no run holds the lock**, for example after a run crashed or its machine was lost. It takes the lock ID from the `Lock Info` box and only removes the lock; it never changes state. `-lock=false` skips locking altogether and is not recommended.

## 5. Compare the state with the bucket object

13. Read the state through Terraform and straight from the bucket:

    ```bash
    terraform state pull | grep -E '"(serial|lineage)"'
    curl -s localhost:8333/tf-state/09-state/terraform.tfstate | grep -E '"(serial|lineage)"'
    ```

    Both print the same `serial` and `lineage`: `state pull` downloads the object from the backend. Notice that `.terraform/terraform.tfstate` holds the backend settings from `backend.hcl`, keys included, which is another reason never to commit `.terraform/`.
14. Commit the configuration but not `backend.hcl`, which would hold real credentials outside a lab:

    ```bash
    cd /workspaces/tf-assoc-lab
    git add 09-state/main.tf 09-state/backend.tf 09-state/.terraform.lock.hcl
    git commit -m "Lab: s3 backend with locking"
    git push
    ```

## Check your work

- The bucket holds `09-state/terraform.tfstate`, and the plan after migration said `No changes`.
- The second terminal reported `Error acquiring the state lock` while the first apply waited, and `-lock-timeout` waited for it.
- The local `terraform.tfstate` was empty after the migration, and you deleted it.

## Clean up

- Destroy (type `yes`), then remove the store:

  ```bash
  cd /workspaces/tf-assoc-lab/09-state
  terraform destroy
  docker rm -f seaweedfs
  ```

  The destroy ends with `Destroy complete! Resources: 2 destroyed.` and Docker prints `seaweedfs`. The store kept its data in memory, so the bucket goes with it.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
