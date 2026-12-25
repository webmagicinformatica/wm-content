# Lab: Dependencies, lifecycle rules and custom conditions

**Goal:** see implicit and explicit dependencies in the graph, then try every `lifecycle` argument and every kind of custom condition on real objects: `prevent_destroy`, `ignore_changes`, `replace_triggered_by`, `create_before_destroy`, variable `validation`, `precondition`, `postcondition` and a `check` block. These are objectives 4f and 4g, both new in 004.

**Where and cost:** your `tf-assoc-lab` Codespace with Terraform 1.12 and Docker. No cloud account and no cost within the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace from the previous lab.

## 1. Write the configuration

1. Create the folder and `main.tf`:

   ```bash
   cd /workspaces/tf-assoc-lab
   mkdir -p 06-lifecycle && cd 06-lifecycle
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

   variable "app_version" {
     type    = string
     default = "1.0"
   }

   variable "image_tag" {
     type    = string
     default = "1.27-alpine"

     validation {
       condition     = endswith(var.image_tag, "-alpine")
       error_message = "Use an -alpine image tag to keep the lab small."
     }
   }

   resource "docker_image" "nginx" {
     name         = "nginx:${var.image_tag}"
     keep_locally = true
   }

   resource "docker_volume" "data" {
     name = "lifecycle-data"

     lifecycle {
       prevent_destroy = true
     }
   }

   resource "docker_network" "logs" {
     name = "lifecycle-logs"
   }

   resource "terraform_data" "release" {
     input = var.app_version
   }

   resource "docker_container" "app" {
     name  = "lifecycle-app"
     image = docker_image.nginx.image_id
     env   = ["APP_VERSION=${var.app_version}"]

     volumes {
       volume_name    = docker_volume.data.name
       container_path = "/data"
     }

     # No reference to the network, so say it explicitly
     depends_on = [docker_network.logs]

     lifecycle {
       ignore_changes       = [env]
       replace_triggered_by = [terraform_data.release]

       precondition {
         condition     = var.app_version != "0.0"
         error_message = "Version 0.0 is a placeholder: set a real app_version."
       }

       postcondition {
         condition     = self.must_run
         error_message = "The app container should be running."
       }
     }
   }

   check "restart_policy" {
     assert {
       condition     = docker_container.app.restart == "always"
       error_message = "lifecycle-app has restart policy ${docker_container.app.restart}; production containers should use always."
     }
   }
   EOF
   terraform init
   ```

   The container refers to the image and the volume, so those are implicit dependencies. It has no reference to the `logs` network, so `depends_on` states that one. `terraform_data.release` holds the app version, and the container is replaced whenever it changes.

## 2. Dependencies and the check block

2. Print the container's edges in the dependency graph:

   ```bash
   terraform graph | grep -- '->' | grep app
   ```

   You see four arrows from `docker_container.app`: to `docker_image.nginx` and `docker_volume.data` (from references), to `docker_network.logs` (from `depends_on`) and to `terraform_data.release` (from `replace_triggered_by`).
3. Apply, typing `yes`:

   ```bash
   terraform apply
   ```

   During the apply you see `Warning: Check block assertion failed` with your message about the restart policy, and then `Apply complete! Resources: 5 added, 0 changed, 0 destroyed.` A failed `check` assertion only warns: it never stops a run. The precondition and postcondition passed silently.

## 3. Validation and a precondition stop bad values

4. Plan with an image tag the validation rule rejects:

   ```bash
   terraform plan -var image_tag=1.27
   ```

   It fails with `Error: Invalid value for variable` and `Use an -alpine image tag to keep the lab small.` Nothing runs.

5. Now plan with an app version the container's precondition rejects:

   ```bash
   terraform plan -var app_version=0.0
   ```

   It fails with `Error: Resource precondition failed` and `Version 0.0 is a placeholder: set a real app_version.` A precondition is checked before Terraform plans that resource. Validation, preconditions and postconditions are errors; check blocks are warnings.

## 4. ignore_changes and replace_triggered_by

6. Change the container's `env` in the configuration, then plan:

   ```bash
   sed -i 's/env   = \["APP_VERSION=${var.app_version}"\]/env   = ["APP_VERSION=${var.app_version}", "MODE=lab"]/' main.tf
   grep -n 'MODE=lab' main.tf
   terraform plan
   ```

   `grep` shows the changed line, and the plan reports `No changes.` (the check block warning appears on every plan until you fix the restart policy; that is expected) because `ignore_changes = [env]` tells Terraform not to act on differences in `env`. Teams use it for attributes that another system changes after creation.
7. Plan a new app version:

   ```bash
   terraform plan -var app_version=2.0
   ```

   `terraform_data.release will be updated in-place`, and `docker_container.app will be replaced due to changes in replace_triggered_by`, shown with `-/+ destroy and then create replacement`. Don't apply yet.

## 5. create_before_destroy

8. Add `create_before_destroy` and make the container name unique per version. Two containers can't share one name, and with this setting both exist for a moment:

   ```bash
   sed -i 's/    ignore_changes       = \[env\]/    ignore_changes       = [env]\n    create_before_destroy = true/' main.tf
   sed -i 's/name  = "lifecycle-app"/name  = "lifecycle-app-${var.app_version}"/' main.tf
   terraform fmt
   terraform apply -var app_version=2.0
   ```

   The plan now shows `+/- create replacement and then destroy`. Type `yes`. It ends with `Apply complete! Resources: 1 added, 1 changed, 1 destroyed.` and `docker ps` shows `lifecycle-app-2.0`. If you keep a fixed name with `create_before_destroy`, the apply fails with a name conflict: a classic reason the setting needs unique names.

## 6. prevent_destroy

9. Try to destroy:

   ```bash
   terraform destroy -var app_version=2.0
   ```

   It fails before asking with `Error: Instance cannot be destroyed` for `docker_volume.data`. `prevent_destroy` protects an object for as long as the setting stays in the code.

10. Exam check, answer before reading:
    - Which fails the run: a `check` assertion or a `postcondition`? **The postcondition.**
    - Which plan symbol shows `create_before_destroy`? **`+/-`.**
    - When do you need `depends_on`? **Only when there is no reference that shows the dependency.**

## Check your work

- `prevent_destroy` blocked the destroy, and `create_before_destroy` showed `+/-`.
- The validation failure stopped the plan, while the check block only warned.
- `replace_triggered_by` replaced the container when the version changed.

## Clean up

- Remove the `prevent_destroy` line, then destroy, typing `yes`:

  ```bash
  sed -i '/prevent_destroy = true/d' main.tf
  terraform destroy -var app_version=2.0
  ```

  It ends with `Destroy complete! Resources: 5 destroyed.`
- Commit the folder from `/workspaces/tf-assoc-lab` (`git add 06-lifecycle && git commit -m "Lab 6b: lifecycle and conditions" && git push`).
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
