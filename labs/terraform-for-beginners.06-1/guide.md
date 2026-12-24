# Lab: Remote state with locking in an S3-compatible bucket

**Goal:** run a small S3-compatible object store, move the fleet's state from a local file into a bucket with `terraform init -migrate-state`, and watch state locking stop a second run while the first one holds the lock.

**Where and cost:** your `tf-lab` Codespace with Docker. The object store is SeaweedFS, an open source storage server with an Amazon S3-compatible API, running in a container, so Terraform's real `s3` backend works without an AWS account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in `/workspaces/tf-lab/05-fleet` with the fleet applied (`docker ps` lists `fleet-web`, `fleet-api`, `fleet-docs` and a `fleet-canary-...` container). If the Codespace was stopped, run `terraform apply` there first.

## 1. Look at the local state first

1. Inspect what the local backend holds:

   ```bash
   cd /workspaces/tf-lab/05-fleet
   ls -l terraform.tfstate*
   terraform state list
   terraform state pull | head -8
   ```

   `terraform.tfstate` is the current state and `terraform.tfstate.backup` the one before the last change. `state list` shows every managed resource and data source. `state pull` prints the state as JSON: its first lines show `version`, `terraform_version`, `serial` (it goes up with every change) and `lineage` (the identity of this state).

## 2. Start the object store and create a bucket

2. Start SeaweedFS with its S3 API on port 8333 and a named volume for its data:

   ```bash
   docker run -d --name tf-state-store --restart unless-stopped \
     -p 8333:8333 -v tf-state-data:/data \
     chrislusf/seaweedfs:4.59 server -s3 -dir=/data
   sleep 10
   curl -s -o /dev/null -w '%{http_code}\n' localhost:8333
   ```

   The last command prints `200` once the server is ready (wait a few more seconds and repeat if it doesn't).

3. Create a bucket for state and list the buckets:

   ```bash
   curl -s -X PUT localhost:8333/tf-state -o /dev/null -w '%{http_code}\n'
   curl -s localhost:8333/ | grep -o '<Name>[^<]*</Name>'
   ```

   The first command prints `200`, the second `<Name>tf-state</Name>`. This lab store has no access control. A real state bucket needs versioning, encryption and tight access rules, because state can contain secrets.

## 3. Configure the s3 backend and migrate

4. Add a `backend "s3"` block. It holds only values that are the same for everyone:

   ```bash
   cat > backend.tf <<'EOF'
   terraform {
     backend "s3" {
       bucket       = "tf-state"
       key          = "fleet/terraform.tfstate"
       region       = "us-east-1"
       use_lockfile = true
     }
   }
   EOF
   ```

   `key` is the object's path inside the bucket. `use_lockfile = true` turns on S3 native locking: Terraform writes a `.tflock` object next to the state while a run works on it.

5. Put the settings that point at this local store into a separate **partial configuration** file. A backend block can't use variables, so values that change per environment, or are secret, go into files like this or `-backend-config` options:

   ```bash
   cat > s3.tfbackend <<'EOF'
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

   The `skip_*` settings turn off checks that only make sense against AWS itself. The keys are dummy values for this lab store; never commit real keys (for AWS you would use your normal credentials instead of these two lines).

6. Migrate the state:

   ```bash
   terraform init -migrate-state -backend-config=s3.tfbackend
   ```

   Terraform asks `Do you want to copy existing state to the new backend?`. Type `yes`. It ends with `Successfully configured the backend "s3"!` and `Terraform has been successfully initialized!`.

7. Check where the state lives now:

   ```bash
   curl -s "localhost:8333/tf-state?list-type=2" | grep -o '<Key>[^<]*</Key>'
   ls -l terraform.tfstate*
   terraform plan
   ```

   - The bucket holds `<Key>fleet/terraform.tfstate</Key>`.
   - The local `terraform.tfstate` is now empty (0 bytes); Terraform no longer uses it.
   - The plan ends with `Plan: 0 to add, 0 to change, 0 to destroy.`: the same state, in a new place.

8. Remove the old local files so nobody uses them by mistake:

   ```bash
   rm -f terraform.tfstate terraform.tfstate.backup
   ```

## 4. See the lock

9. In the terminal, start an apply that changes the release label, and **leave it waiting** at the `Enter a value:` question. A run holds the lock until it ends, including while it waits for you:

   ```bash
   terraform apply -var release=2.0.0
   ```

10. Open a second terminal (the **+** in the terminal panel) and run:

    ```bash
    cd /workspaces/tf-lab/05-fleet
    curl -s "localhost:8333/tf-state?list-type=2" | grep -o '<Key>[^<]*</Key>'
    terraform plan
    ```

    The bucket now also holds `fleet/terraform.tfstate.tflock`. The plan fails with `Error: Error acquiring the state lock` and a `Lock Info` box: the lock `ID`, `Operation: OperationTypeApply`, who holds it, the Terraform version and when it was created.

11. Still in the second terminal, wait for the lock instead of failing:

    ```bash
    terraform plan -lock-timeout=120s
    ```

    It prints `Acquiring state lock. This may take a few moments...` and waits. Now go back to the first terminal and type `no`. The apply ends with `Apply cancelled.` and releases the lock, and the waiting plan in the second terminal continues and finishes.

    If a run ever crashes and leaves a lock behind, `terraform force-unlock <LOCK_ID>` removes it. Use it only when you are certain no run is still working.

## 5. Commit

12. Commit the backend files. `s3.tfbackend` holds only dummy lab values here; for a real backend, keep secret values out of Git:

    ```bash
    cd /workspaces/tf-lab && git add 05-fleet && git commit -m "Lab 6: remote state with locking" && git push
    ```

## Check your work

- The bucket holds `fleet/terraform.tfstate`, and there is no local state file.
- The second terminal reported `Error acquiring the state lock` while the first run waited.
- After the migration, `terraform plan` proposed no changes.

## Clean up

- **Keep the object store and the fleet** for the next lab. The store restarts with the Codespace (`--restart unless-stopped`); the fleet containers don't, so run `terraform apply` in `05-fleet` after a restart.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
