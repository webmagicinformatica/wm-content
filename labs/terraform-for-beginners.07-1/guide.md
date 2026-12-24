# Lab: Write a module and use it for two environments

**Goal:** turn the web container into a reusable child module with inputs, locals and outputs, call it from separate `dev` and `prod` root configurations (each with its own state), run two copies in prod with `for_each`, and see that a root module can't reach inside a child module.

**Where and cost:** your `tf-lab` Codespace with Docker. No cloud account. About 35 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-lab` Codespace. Earlier stacks are destroyed; `docker ps` shows no lab containers.

## 1. Write the module

1. Create the folders:

   ```bash
   mkdir -p /workspaces/tf-lab/07-modules/modules/web /workspaces/tf-lab/07-modules/envs/dev /workspaces/tf-lab/07-modules/envs/prod
   cd /workspaces/tf-lab/07-modules/modules/web
   ```

2. The module's requirements. A reusable module sets only **minimum** versions and has **no provider block**: the caller configures the provider.

   ```bash
   cat > versions.tf <<'EOF'
   terraform {
     required_version = ">= 1.17.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = ">= 4.7.0"
       }
     }
   }
   EOF
   ```

3. The module's inputs:

   ```bash
   cat > variables.tf <<'EOF'
   variable "name" {
     description = "Name of the web service, used for the container name."
     type        = string
   }

   variable "environment" {
     description = "Environment name shown on the page, such as dev or prod."
     type        = string
   }

   variable "network_name" {
     description = "Docker network to attach the container to."
     type        = string
   }

   variable "image" {
     description = "nginx image to run, pinned to a version tag."
     type        = string
     default     = "nginx:1.29-alpine"
   }

   variable "external_port" {
     description = "Port to publish on the host, or null to publish none."
     type        = number
     default     = null
   }

   variable "message" {
     description = "Text shown on the home page."
     type        = string
     default     = "Hello from a Terraform module"
   }
   EOF
   ```

4. The resources. A dynamic block publishes a port only when `external_port` is set:

   ```bash
   cat > main.tf <<'EOF'
   locals {
     container_name = "${var.environment}-${var.name}"
   }

   resource "docker_image" "this" {
     name         = var.image
     keep_locally = true
   }

   resource "docker_container" "this" {
     name  = local.container_name
     image = docker_image.this.image_id

     networks_advanced {
       name    = var.network_name
       aliases = [var.name]
     }

     dynamic "ports" {
       for_each = var.external_port == null ? [] : [var.external_port]
       content {
         internal = 80
         external = ports.value
       }
     }

     upload {
       file    = "/usr/share/nginx/html/index.html"
       content = "<h1>${var.message}</h1><p>${local.container_name}</p>\n"
     }
   }
   EOF
   ```

5. The outputs, which are all a caller can read:

   ```bash
   cat > outputs.tf <<'EOF'
   output "container_name" {
     description = "Name of the container."
     value       = docker_container.this.name
   }

   output "url" {
     description = "URL on the host, or null when no port is published."
     value       = var.external_port == null ? null : "http://localhost:${var.external_port}"
   }
   EOF
   ```

6. Create `README.md` in the module folder (in the editor: right-click `modules/web` in the Explorer, **New File...**, `README.md`) with this content, so others know how to use it:

   ````markdown
   # web module

   Runs one nginx container on an existing Docker network, with a generated home page.

   ## Usage

   ```hcl
   module "web" {
     source = "../../modules/web"

     name          = "web"
     environment   = "dev"
     network_name  = docker_network.env.name
     external_port = 8080
   }
   ```

   ## Inputs

   | Name | Type | Default | Description |
   |---|---|---|---|
   | `name` | string | (required) | Name of the web service, used for the container name |
   | `environment` | string | (required) | Environment name shown on the page |
   | `network_name` | string | (required) | Docker network to attach the container to |
   | `image` | string | `nginx:1.29-alpine` | nginx image, pinned to a version tag |
   | `external_port` | number | `null` | Port to publish on the host, or null for none |
   | `message` | string | `Hello from a Terraform module` | Text shown on the home page |

   ## Outputs

   | Name | Description |
   |---|---|
   | `container_name` | Name of the container |
   | `container_id` | ID of the container |
   | `url` | URL on the host, or null when no port is published |
   ````

   Leave the `container_id` output row in the table: you add that output in step 11.

## 2. Call it from dev

7. Write the dev root module. It configures the provider, creates the environment's network, and calls the module with a relative `source` path:

   ```bash
   cd /workspaces/tf-lab/07-modules/envs/dev
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.17"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
     }
   }

   provider "docker" {}

   resource "docker_network" "env" {
     name = "dev-net"
   }

   module "web" {
     source = "../../modules/web"

     name          = "web"
     environment   = "dev"
     network_name  = docker_network.env.name
     external_port = 8080
     message       = "Shop (development)"
   }

   output "url" {
     value = module.web.url
   }
   EOF
   terraform fmt -recursive ../..
   terraform init
   ```

   Init reports `Initializing modules...` and `- web in ../../modules/web` before installing the provider. Every time you add a module or change its `source`, run `terraform init` again.

8. Apply (type `yes`) and check:

   ```bash
   terraform apply
   terraform state list
   curl -s "$(terraform output -raw url)"
   ```

   The state lists `docker_network.env`, `module.web.docker_container.this` and `module.web.docker_image.this`: resources inside a module carry the `module.web.` prefix. curl prints `<h1>Shop (development)</h1><p>dev-web</p>`.

## 3. Call it twice from prod

9. Write the prod root module. It calls the same module once per entry in a map, with `for_each` on the `module` block:

   ```bash
   cd /workspaces/tf-lab/07-modules/envs/prod
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.17"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
     }
   }

   provider "docker" {}

   resource "docker_network" "env" {
     name = "prod-net"
   }

   locals {
     sites = {
       web-a = 8090
       web-b = 8091
     }
   }

   module "web" {
     source   = "../../modules/web"
     for_each = local.sites

     name          = each.key
     environment   = "prod"
     network_name  = docker_network.env.name
     image         = "nginx:1.29"
     external_port = each.value
     message       = "Shop"
   }

   output "urls" {
     value = { for k, m in module.web : k => m.url }
   }
   EOF
   terraform init
   terraform apply
   ```

   The plan creates `module.web["web-a"]...` and `module.web["web-b"]...`, and the output `urls` maps each copy to its URL (8090 and 8091). Type `yes`.

10. Check that each environment has its own state and only its own resources:

    ```bash
    ls ../dev/terraform.tfstate ./terraform.tfstate
    terraform state list
    curl -s localhost:8091
    ```

    Each folder has its own `terraform.tfstate`. The prod state lists only prod's network and the two module instances. curl prints `<h1>Shop</h1><p>prod-web-b</p>`.

## 4. Variable scope: you can't reach inside a module

11. In dev, try to output the container's ID straight from the module's resource:

    ```bash
    cd /workspaces/tf-lab/07-modules/envs/dev
    printf '\noutput "container_id" {\n  value = module.web.docker_container.this.id\n}\n' >> main.tf
    terraform plan
    ```

    It fails with `Error: Unsupported attribute` and explains that `module.web is object with 2 attributes`: the two outputs. A child module's resources, variables and locals are private.

    Fix it the right way: expose the value as a module output, and read the output.

    ```bash
    cat >> ../../modules/web/outputs.tf <<'EOF'

    output "container_id" {
      description = "ID of the container."
      value       = docker_container.this.id
    }
    EOF
    sed -i 's/module.web.docker_container.this.id/module.web.container_id/' main.tf
    terraform apply
    ```

    The plan only adds the `container_id` output (no infrastructure changes). Type `yes`.

12. Plan both environments once more to confirm nothing else is pending, then commit:

    ```bash
    terraform plan
    (cd ../prod && terraform plan)
    cd /workspaces/tf-lab && git add 07-modules && git commit -m "Lab 7: web module for dev and prod" && git push
    ```

    Both plans report `No changes. Your infrastructure matches the configuration.`

## Check your work

- dev and prod each applied their own module instances with separate state files.
- The root outputs show each environment's URL, and curl returns the page for every instance (8080, 8090 and 8091).
- Reading `module.web.docker_container.this.id` failed, and `module.web.container_id` worked.

## Clean up

- **Keep both environments** for the next lab, which versions the module.
- If you stop the Codespace, the containers stop; run `terraform apply` in `envs/dev` and `envs/prod` when you come back.
- Delete the Codespace only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
