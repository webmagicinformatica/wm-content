# Lab: Lifecycle rules and custom conditions

**Goal:** control how Terraform replaces and protects your fleet with the `lifecycle` block (`create_before_destroy`, `prevent_destroy`, `ignore_changes`, `replace_triggered_by`), and check assumptions with a precondition, a postcondition and a `check` block.

**Where and cost:** your `tf-lab` Codespace with Docker. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in `/workspaces/tf-lab/05-fleet` with the fleet from the previous lab applied (`docker ps` lists `fleet-web`, `fleet-api` and `fleet-docs`). If the Codespace was stopped, run `terraform apply` there first.

## 1. Add two providers and three variables

1. Replace `versions.tf` so it also requires the random and http providers:

   ```bash
   cd /workspaces/tf-lab/05-fleet
   cat > versions.tf <<'EOF'
   terraform {
     required_version = "~> 1.17"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
       random = {
         source  = "hashicorp/random"
         version = "~> 3.9"
       }
       http = {
         source  = "hashicorp/http"
         version = "~> 3.6"
       }
     }
   }

   provider "docker" {}
   EOF
   ```

2. Add the new variables to the end of `variables.tf`:

   ```bash
   cat >> variables.tf <<'EOF'

   variable "message" {
     description = "A message passed to every service. Changes made after creation are ignored."
     type        = string
     default     = "hello"
   }

   variable "release" {
     description = "Release label. Changing it replaces the web container."
     type        = string
     default     = "1.0.0"
   }

   variable "canary_image" {
     description = "Image for the canary container, replaced with create_before_destroy."
     type        = string
     default     = "nginx:1.29-alpine"
   }

   variable "check_path" {
     description = "Path the health check requests from the web service."
     type        = string
     default     = "/"
   }
   EOF
   ```

## 2. Write the lifecycle rules and conditions

3. Replace `main.tf` with this version:

   ```bash
   cat > main.tf <<'EOF'
   resource "docker_network" "fleet" {
     name = "fleet"

     lifecycle {
       prevent_destroy = true
     }
   }

   resource "docker_image" "svc" {
     for_each     = toset(concat([for s in values(var.services) : s.image], [var.canary_image]))
     name         = each.key
     keep_locally = true
   }

   # Changes whenever var.release changes
   resource "terraform_data" "release" {
     input = var.release
   }

   resource "docker_container" "svc" {
     for_each = var.services

     name  = "fleet-${each.key}"
     image = docker_image.svc[each.value.image].image_id
     env   = ["MESSAGE=${var.message}", "RELEASE=${var.release}"]

     networks_advanced {
       name    = docker_network.fleet.id
       aliases = [each.key]
     }

     dynamic "ports" {
       for_each = each.value.published
       content {
         internal = each.value.internal_port
         external = ports.value
       }
     }

     lifecycle {
       ignore_changes       = [env]
       replace_triggered_by = [terraform_data.release]

       precondition {
         condition     = length(split(":", each.value.image)) == 2 && !endswith(each.value.image, ":latest")
         error_message = "Service ${each.key}: pin the image to a version tag (not latest), for example nginx:1.29."
       }

       postcondition {
         condition     = contains(self.network_data[*].network_name, docker_network.fleet.name)
         error_message = "Service ${each.key} is not attached to the fleet network."
       }
     }
   }

   # A random suffix that changes with the canary image, so old and new names never clash
   resource "random_id" "canary" {
     byte_length = 2
     keepers = {
       image = var.canary_image
     }
   }

   resource "docker_container" "canary" {
     name  = "fleet-canary-${random_id.canary.hex}"
     image = docker_image.svc[var.canary_image].image_id

     networks_advanced {
       name = docker_network.fleet.id
     }

     lifecycle {
       create_before_destroy = true
     }
   }

   check "web_answers" {
     data "http" "web" {
       url = "http://localhost:8080${var.check_path}"
     }

     assert {
       condition     = data.http.web.status_code == 200
       error_message = "The web service at ${data.http.web.url} returned ${data.http.web.status_code}."
     }
   }
   EOF
   ```

   What is new:
   - The network has `prevent_destroy = true`.
   - Each service container now sets `env`, with `ignore_changes = [env]`, and `replace_triggered_by = [terraform_data.release]`.
   - A **precondition** rejects images without a version tag or tagged `latest`; a **postcondition** checks, after the container is created, that it is attached to the fleet network (`self` is the container itself).
   - A separate `canary` container has `create_before_destroy = true`. Its name ends in a `random_id` that changes whenever `canary_image` changes, so the old and new containers never have the same name.
   - The `check` block calls the web service with the `http` data source and asserts that it answers `200`.

4. Initialise and apply (type `yes`):

   ```bash
   terraform fmt
   terraform init -upgrade
   terraform apply
   ```

   The plan adds the canary, its random ID and `terraform_data.release`, and changes no existing container: the new `env` is ignored on containers that already exist. The apply ends with `Apply complete! Resources: 3 added, 0 changed, 0 destroyed.`

## 3. create_before_destroy

5. Change the canary's image and watch the order of operations:

   ```bash
   terraform apply -var canary_image=nginx:1.29
   ```

   The plan marks the canary `+/- create replacement and then destroy`. Type `yes` and read the log: `docker_container.canary: Creating...` and `Creation complete` come **before** `docker_container.canary (deposed object ...): Destroying...`. The new container was running before the old one was removed. The `random_id` was replaced too, which gave the new container a different name.

## 4. prevent_destroy

6. Try to destroy everything:

   ```bash
   terraform destroy
   ```

   Terraform refuses before asking for confirmation: `Error: Instance cannot be destroyed`, pointing at `resource "docker_network" "fleet"`, which has `lifecycle.prevent_destroy` set. Nothing was destroyed. (`docker ps` still lists the fleet.)

## 5. ignore_changes

7. Change the message that is passed to every service, and plan:

   ```bash
   terraform plan -var canary_image=nginx:1.29 -var message=bye
   ```

   The plan ends with `Plan: 0 to add, 0 to change, 0 to destroy.`: changes to `env` are ignored. Without `ignore_changes`, this would replace all three service containers.

## 6. Preconditions and check blocks

8. Plan with an image that isn't pinned to a version:

   ```bash
   terraform plan -var canary_image=nginx:1.29 -var 'services={web={image="nginx:latest",internal_port=80}}'
   ```

   The plan stops with `Error: Resource precondition failed` and your message: `Service web: pin the image to a version tag (not latest), for example nginx:1.29.`

9. Make the check block fail by asking for a page that doesn't exist:

   ```bash
   terraform plan -var canary_image=nginx:1.29 -var check_path=/healthz
   ```

   The plan still succeeds (`Plan: 0 to add, 0 to change, 0 to destroy.`) but shows `Warning: Check block assertion failed` with `data.http.web.status_code is 404`. A `check` block warns; it never blocks a run. Plan again without `-var check_path=/healthz` and the warning is gone.

## 7. replace_triggered_by

10. Change the release label and plan:

    ```bash
    terraform plan -var canary_image=nginx:1.29 -var release=1.1.0
    ```

    `terraform_data.release will be updated in-place`, and each service container `will be replaced due to changes in replace_triggered_by`. Apply it with `terraform apply -var canary_image=nginx:1.29 -var release=1.1.0` and `yes`.

## 8. Remove the protection and commit

11. The state labs continue with this fleet and end by destroying it, so remove the protection now, apply the defaults again, and commit:

    ```bash
    sed -i 's/prevent_destroy = true/prevent_destroy = false/' main.tf
    terraform apply
    cd /workspaces/tf-lab && git add 05-fleet && git commit -m "Lab 5b: lifecycle and conditions" && git push
    ```

    The apply puts the canary back on its default image (create before destroy again) and the release back to `1.0.0`. Because the release changed, `replace_triggered_by` also replaces the three service containers, so the plan shows several replacements: that is expected. The fleet is running again when the apply ends.

## Check your work

- `terraform destroy` was refused while `prevent_destroy` was `true`.
- `nginx:latest` failed the precondition with your message.
- The check block warned with `status_code is 404` for `/healthz` and passed for `/`.
- Changing `release` replaced the service containers; changing `message` changed nothing.

## Clean up

- **Keep the fleet running**: the state labs use it. If you stop the Codespace, run `terraform apply` in `05-fleet` when you come back.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
