# Lab: State surgery and drift

**Goal:** rename a resource with a `moved` block, stop managing an object with a `removed` block, bring it back with an `import` block, and then find and fix drift made outside Terraform with refresh-only plans.

**Where and cost:** your `tf-lab` Codespace with Docker, the fleet in `05-fleet` and its remote state in the local SeaweedFS bucket. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in `/workspaces/tf-lab/05-fleet` from the remote state lab: the state is in the bucket and `docker ps` lists the fleet and `tf-state-store`. If the Codespace was stopped, run `terraform apply` there first.
- Take a backup of the state before any surgery:

  ```bash
  cd /workspaces/tf-lab/05-fleet
  terraform state pull > /tmp/fleet-backup.tfstate
  ```

## 1. Rename a resource with a moved block

1. The `canary` container is really a preview environment, so rename it in the configuration:

   ```bash
   sed -i 's/resource "docker_container" "canary"/resource "docker_container" "preview"/' main.tf
   terraform plan
   ```

   Without help, Terraform sees a resource that disappeared and a new one: the plan says `docker_container.canary will be destroyed` and `docker_container.preview will be created`. Don't apply this.

2. Tell Terraform it is the same object with a `moved` block:

   ```bash
   cat > moves.tf <<'EOF'
   moved {
     from = docker_container.canary
     to   = docker_container.preview
   }
   EOF
   terraform plan
   ```

   Now the plan says `docker_container.canary has moved to docker_container.preview` and ends with `Plan: 0 to add, 0 to change, 0 to destroy.` Apply it (`terraform apply`, `yes`) and check with `terraform state list | grep preview`.

   In a shared module you would keep the `moved` block for a while, so every user's state is updated. Here you can delete `moves.tf` once applied: `rm moves.tf`.

## 2. Stop managing an object with a removed block

3. Add a volume to the fleet and apply (type `yes`):

   ```bash
   cat >> main.tf <<'EOF'

   resource "docker_volume" "shared" {
     name = "fleet-shared"
   }
   EOF
   terraform apply
   ```

   It ends with `Apply complete! Resources: 1 added`.

4. Suppose another team takes over this volume. Delete the resource block from `main.tf` (it is the last four lines) and add a `removed` block:

   ```bash
   python3 - <<'PY'
   s = open("main.tf").read()
   i = s.index('\nresource "docker_volume" "shared"')
   open("main.tf", "w").write(s[:i] + "\n")
   PY
   cat > moves.tf <<'EOF'
   removed {
     from = docker_volume.shared

     lifecycle {
       destroy = false
     }
   }
   EOF
   terraform plan
   ```

   The plan says `docker_volume.shared will no longer be managed by Terraform, but will not be destroyed`, followed by `Warning: Some objects will no longer be managed by Terraform`. Apply it (`yes`), then check both sides:

   ```bash
   terraform state list | grep shared
   docker volume ls --filter name=fleet-shared
   ```

   The first command prints nothing: the volume is gone from state. Docker still lists `fleet-shared`: the volume itself was not touched. (`terraform state rm` does the same in one step, without a reviewed plan.)

## 3. Bring it back with an import block

5. The volume comes back to your team. Write the resource block again and an `import` block with the volume's ID (for this resource type, the ID is the volume's name):

   ```bash
   cat >> main.tf <<'EOF'

   resource "docker_volume" "shared" {
     name = "fleet-shared"
   }
   EOF
   cat > moves.tf <<'EOF'
   import {
     to = docker_volume.shared
     id = "fleet-shared"
   }
   EOF
   terraform plan
   ```

   The plan says `docker_volume.shared will be imported` and ends with `Plan: 1 to import, 0 to add, 0 to change, 0 to destroy.` Apply it (`yes`): `Apply complete! Resources: 1 imported`. Run `terraform plan` again: it proposes no changes. Delete `moves.tf` (`rm moves.tf`).

## 4. Find and fix drift

6. Make a change outside Terraform, as someone fixing an incident by hand might:

   ```bash
   docker update --restart always fleet-api
   ```

7. Ask Terraform what changed outside it, without proposing any changes to the infrastructure:

   ```bash
   terraform plan -refresh-only
   ```

   You see `Note: Objects have changed outside of Terraform` and `docker_container.svc["api"] has changed` with `~ restart = "no" -> "always"`.

8. Decide how to reconcile. First, accept the real value into state (type `yes`):

   ```bash
   terraform apply -refresh-only
   terraform plan
   ```

   The refresh-only apply changes only the state. The normal plan that follows still wants `~ restart = "always" -> "no"`, because your configuration says `no`. Accepting drift into state doesn't change your code: to keep the hand-made value, you would also change the configuration. Here, revert reality to the configuration with `terraform apply` (`yes`): `1 changed`.

9. Now a bigger drift: delete a container by hand, and plan:

   ```bash
   docker rm -f fleet-docs
   terraform plan
   ```

   The refresh notices the container is gone, and the plan says `docker_container.svc["docs"] will be created`. Apply it (`yes`) to restore it, and confirm that `terraform plan` now ends with `Plan: 0 to add, 0 to change, 0 to destroy.`

## 5. Destroy the fleet and the object store

10. Destroy the fleet (type `yes`). `prevent_destroy` was turned off at the end of the lifecycle lab, so this works:

    ```bash
    terraform destroy
    ```

    It ends with `Destroy complete!`. The state object in the bucket now holds an empty state.

11. The next labs don't use the object store. Remove it and its data, and switch the folder back to local state so `05-fleet` stays usable on its own:

    ```bash
    docker rm -f tf-state-store
    docker volume rm tf-state-data fleet-shared 2>/dev/null
    rm -f backend.tf s3.tfbackend
    rm -rf .terraform
    terraform init
    ```

    Init finishes with `Terraform has been successfully initialized!` and the local backend. (The `fleet-shared` volume was already destroyed with the fleet, so its `docker volume rm` may print nothing.)

12. Commit:

    ```bash
    cd /workspaces/tf-lab && git add -A 05-fleet && git commit -m "Lab 6b: state surgery and drift" && git push
    ```

## Check your work

- The rename plan showed only `has moved to`, with no destroy.
- After the `removed` block, the volume was gone from state but still in `docker volume ls`; the import brought it back with no changes.
- `terraform plan -refresh-only` listed the hand-made change to `fleet-api`.
- After restoring `fleet-docs`, `terraform plan` showed no changes, before you destroyed everything.

## Clean up

- The fleet is destroyed, and the object store container and its volume are removed (step 11). `/tmp/fleet-backup.tfstate` disappears when the Codespace is rebuilt; delete it now if you like (`rm /tmp/fleet-backup.tfstate`).
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
