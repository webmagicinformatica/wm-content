# Lab: Inspect and refactor state, and debug with TF_LOG

**Goal:** read state with the `state` and `show` commands, rename resources with a `moved` block and with `terraform state mv` without replacing anything, stop managing a container with a `removed` block while it keeps running, and use `TF_LOG` to tell whether an error came from Terraform core or from the provider.

**Where and cost:** your `tf-assoc-lab` GitHub Codespace with Terraform 1.12.2 and Docker. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-assoc-lab` Codespace. `docker ps` shows no containers from earlier labs.

## 1. Apply and inspect

1. Create the folder and a configuration with an image and three containers:

   ```bash
   mkdir -p /workspaces/tf-assoc-lab/10-state-cli && cd /workspaces/tf-assoc-lab/10-state-cli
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

   resource "docker_image" "nginx" {
     name         = "nginx:1.27-alpine"
     keep_locally = true
   }

   resource "docker_container" "api" {
     name  = "sc-api"
     image = docker_image.nginx.image_id
   }

   resource "docker_container" "worker" {
     name  = "sc-worker"
     image = docker_image.nginx.image_id
   }

   resource "docker_container" "legacy" {
     name  = "sc-legacy"
     image = docker_image.nginx.image_id
   }
   EOF
   terraform init
   terraform apply
   ```

   Type `yes`. The apply ends with `Apply complete! Resources: 4 added, 0 changed, 0 destroyed.`
2. Inspect the state four ways:

   ```bash
   terraform state list
   terraform state show docker_container.api
   terraform show
   terraform show -json | grep -o '"address":"[^"]*"'
   ```

   - `state list` prints the four addresses, one per line.
   - `state show` prints every attribute of one resource, such as `name = "sc-api"` and its `id`.
   - `show` prints the whole state in the same readable form.
   - `show -json` prints the state as one line of JSON for scripts; the `grep` pulls out the four addresses.

## 2. Rename with a moved block

3. Rename `api` to `backend` in the configuration only, and plan:

   ```bash
   sed -i 's/resource "docker_container" "api"/resource "docker_container" "backend"/' main.tf
   terraform plan
   ```

   The plan says `docker_container.api will be destroyed` and `docker_container.backend will be created`: `Plan: 1 to add, 0 to change, 1 to destroy.` Terraform tracks objects by address, so a new name looks like a new object. Don't apply.
4. Record the rename in a `moved` block:

   ```bash
   cat > moved.tf <<'EOF'
   moved {
     from = docker_container.api
     to   = docker_container.backend
   }
   EOF
   terraform plan
   terraform apply
   ```

   The plan now says `# docker_container.api has moved to docker_container.backend` and `Plan: 0 to add, 0 to change, 0 to destroy.` Type `yes`: the apply ends with `Apply complete! Resources: 0 added, 0 changed, 0 destroyed.` and the state now uses the new address.

## 3. Rename with terraform state mv

5. Rename `worker` to `jobs` in state first, with a dry run before the real move:

   ```bash
   terraform state mv -dry-run docker_container.worker docker_container.jobs
   terraform state mv docker_container.worker docker_container.jobs
   ```

   The dry run prints `Would move "docker_container.worker" to "docker_container.jobs"`, the real one `Successfully moved 1 object(s).` It changes state at once, with no plan, and leaves a timestamped `terraform.tfstate.<number>.backup`.
6. Plan before you change the code:

   ```bash
   terraform plan
   ```

   The plan wants to destroy `docker_container.jobs` and create `docker_container.worker`: state and code now disagree. Rename the block too, and plan again:

   ```bash
   sed -i 's/resource "docker_container" "worker"/resource "docker_container" "jobs"/' main.tf
   terraform plan
   ```

   It says `No changes. Your infrastructure matches the configuration.`

   Exam check: why prefer a `moved` block? **It goes through review in a plan and travels with the code**, so every copy of the state (other workspaces, other users of a module) is updated on its next apply. `terraform state mv` changes one state immediately.

## 4. Stop managing a container with a removed block

7. Delete the `legacy` resource block and declare its removal:

   ```bash
   sed -i '/resource "docker_container" "legacy"/,/^}/d' main.tf
   cat > removed.tf <<'EOF'
   removed {
     from = docker_container.legacy

     lifecycle {
       destroy = false
     }
   }
   EOF
   terraform plan
   ```

   The plan says `docker_container.legacy will no longer be managed by Terraform, but will not be destroyed` with `(destroy = false is set in the configuration)`, `Plan: 0 to add, 0 to change, 0 to destroy.` and `Warning: Some objects will no longer be managed by Terraform`. (Without the `removed` block, deleting the resource block would plan `1 to destroy`.)
8. Apply (type `yes`) and check both sides:

   ```bash
   terraform apply
   terraform state list
   docker ps --filter name=sc-legacy --format '{{.Names}} {{.Status}}'
   ```

   `state list` no longer shows `docker_container.legacy`, but Docker still prints `sc-legacy Up ...`. `terraform state rm docker_container.legacy` would do the same in one step, without a plan.

## 5. Debug with TF_LOG

9. Write a debug log for a plan:

   ```bash
   TF_LOG=DEBUG TF_LOG_PATH=debug.log terraform plan
   grep -c '\[DEBUG\]' debug.log
   grep -m 3 'ReferenceTransformer' debug.log
   grep -m 1 'New client with' debug.log
   grep -m 1 'Docker container inspect' debug.log
   ```

   The plan output looks normal and says `No changes.`; the log goes to the file. The count is several hundred lines. `ReferenceTransformer` lines come from Terraform core building the dependency graph. The last two greps find lines prefixed `provider.terraform-provider-docker_v4.7.0`: the provider connecting to `unix:///var/run/docker.sock` and dumping the container data Docker returned.
10. Log only the provider, at the most detailed level:

    ```bash
    TF_LOG_PROVIDER=TRACE TF_LOG_PATH=provider.log terraform plan
    grep -c '\[TRACE\]' provider.log
    grep -c 'ReferenceTransformer' provider.log
    grep -c 'tf_rpc=ReadResource' provider.log
    ```

    You see a few hundred `TRACE` lines, `0` core graph lines, and a number of `ReadResource` lines: the requests Terraform core sent to the provider plugin to refresh each resource. `TF_LOG_CORE` does the same for core alone. Log levels, from most to least detail, are `TRACE`, `DEBUG`, `INFO`, `WARN` and `ERROR`. Terraform adds to an existing log file rather than replacing it, so use a new file name for each test.

## 6. Core error or provider error?

11. Add a container whose name clashes with the container you stopped managing:

    ```bash
    cat > errors.tf <<'EOF'
    resource "docker_container" "clash" {
      name  = "sc-legacy"
      image = docker_image.nginx.image_id
    }
    EOF
    TF_LOG=DEBUG TF_LOG_PATH=error.log terraform apply -auto-approve
    grep '\[ERROR\]' error.log | cut -c1-160
    ```

    The plan succeeds, then the apply fails with `Error: Unable to create container: Error response from daemon: Conflict. The container name "/sc-legacy" is already in use`. The log's first `[ERROR]` line starts with `provider.terraform-provider-docker_v4.7.0`: **the provider** raised it, from the Docker API's answer. The second, `vertex "docker_container.clash" error`, is core passing the provider's error on.
12. Now make a typing mistake:

    ```bash
    sed -i 's/docker_image.nginx.image_id/docker_image.ngnix.image_id/' errors.tf
    TF_LOG=DEBUG TF_LOG_PATH=core-error.log terraform plan
    grep '\[ERROR\]' core-error.log
    ```

    It fails with `Error: Reference to undeclared resource` before anything is sent to Docker, and the only `[ERROR]` line, `vertex "docker_container.clash" error: Reference to undeclared resource`, has no provider prefix: **Terraform core** raised it while reading the configuration. Remove the test file and the logs (logs can contain secrets, so never commit them):

    ```bash
    rm errors.tf debug.log provider.log error.log core-error.log
    terraform plan
    ```

    The plan says `No changes.`
13. Commit the configuration:

    ```bash
    cd /workspaces/tf-assoc-lab
    git add 10-state-cli
    git commit -m "Lab: moved, state mv, removed and TF_LOG"
    git push
    ```

## Check your work

- Both renames ended with a plan of `0 to add, 0 to change, 0 to destroy` or `No changes`: no replacement.
- `sc-legacy` still runs although `terraform state list` no longer shows it.
- `debug.log` held `DEBUG` lines from Terraform core (`ReferenceTransformer`) and from the provider (`provider.terraform-provider-docker`).

## Clean up

- Destroy (type `yes`) and remove the container you removed from state:

  ```bash
  cd /workspaces/tf-assoc-lab/10-state-cli
  terraform destroy
  docker rm -f sc-legacy
  ```

  The destroy ends with `Destroy complete! Resources: 3 destroyed.`; Terraform no longer knows `sc-legacy`, so you remove it with Docker, which prints `sc-legacy`.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
