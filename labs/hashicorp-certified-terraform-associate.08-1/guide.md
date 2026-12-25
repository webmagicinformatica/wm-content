# Lab: Build a module, call it twice and pin a registry module

**Goal:** write a small child module that runs an nginx container, call it twice from the root module with different ports, prove that the root module can only read a module's outputs, then add a pinned module from the public Terraform Registry and the same module from Git with a `?ref=` tag.

**Where and cost:** your `tf-assoc-lab` GitHub Codespace with Terraform 1.12.2 and Docker. No cloud account and no card. About 30 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace. `docker ps` shows no containers from earlier labs.

## 1. Write the child module

1. Create the folders and the module's version requirements. A reusable module sets only a **minimum** provider version and has no `provider` block: the root module configures providers.

   ```bash
   mkdir -p /workspaces/tf-assoc-lab/08-modules/modules/web
   cd /workspaces/tf-assoc-lab/08-modules
   cat > modules/web/versions.tf <<'EOF'
   terraform {
     required_version = ">= 1.12.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = ">= 4.7.0"
       }
     }
   }
   EOF
   ```

2. The module's inputs, resources and outputs:

   ```bash
   cat > modules/web/variables.tf <<'EOF'
   variable "name" {
     description = "Container name."
     type        = string
   }

   variable "external_port" {
     description = "Host port that forwards to port 80 in the container."
     type        = number
   }

   variable "image" {
     description = "nginx image with a version tag."
     type        = string
     default     = "nginx:1.27-alpine"
   }
   EOF
   cat > modules/web/main.tf <<'EOF'
   resource "docker_image" "this" {
     name         = var.image
     keep_locally = true
   }

   resource "docker_container" "this" {
     name  = var.name
     image = docker_image.this.image_id

     ports {
       internal = 80
       external = var.external_port
     }
   }
   EOF
   cat > modules/web/outputs.tf <<'EOF'
   output "container_name" {
     description = "Name of the container."
     value       = docker_container.this.name
   }

   output "url" {
     description = "URL of the site on the host."
     value       = "http://localhost:${var.external_port}"
   }
   EOF
   ```

   `name` and `external_port` have no default, so every caller must set them. `image` has a default, so it is optional.

## 2. Call the module twice

3. Write the root module with two `module` blocks that use the same local source:

   ```bash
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

   module "web_blue" {
     source = "./modules/web"

     name          = "mod-blue"
     external_port = 8181
   }

   module "web_green" {
     source = "./modules/web"

     name          = "mod-green"
     external_port = 8182
   }

   output "urls" {
     value = [module.web_blue.url, module.web_green.url]
   }
   EOF
   terraform init
   ```

   Under `Initializing modules...` init prints `- web_blue in modules/web` and `- web_green in modules/web`. Local paths are not downloaded or copied: Terraform reads them in place.
4. Apply (type `yes`) and test both sites:

   ```bash
   terraform apply
   curl -s localhost:8181 | grep '<title>'
   curl -s localhost:8182 | grep '<title>'
   ```

   The apply ends with `Apply complete! Resources: 4 added, 0 changed, 0 destroyed.` (an image and a container per module instance) and prints both URLs. Each curl prints `<title>Welcome to nginx!</title>`.

## 3. Test the module boundary

5. Try to read a module's input variable from the root module:

   ```bash
   cat > scope.tf <<'EOF'
   output "blue_port" {
     value = module.web_blue.external_port
   }
   EOF
   terraform plan
   ```

   The plan fails with `Error: Unsupported attribute` and `This object does not have an attribute named "external_port".` A module call exposes only the module's outputs.
6. Now try `var.external_port` in the root module:

   ```bash
   sed -i 's/module.web_blue.external_port/var.external_port/' scope.tf
   terraform plan
   ```

   It fails with `Error: Reference to undeclared input variable`. Variables belong to the module that declares them: the child's `var.external_port` does not exist in the root. Remove the file:

   ```bash
   rm scope.tf
   ```

   Exam check: how does a parent module get a value out of a child module? **Only through an `output` block in the child**, read as `module.<name>.<output>`.

## 4. Pin a registry module

7. Add a module from the public Terraform Registry. `cloudposse/label/null` builds consistent names and needs no provider and no credentials. A registry source has three parts, `<namespace>/<name>/<provider>`, and accepts a `version` constraint:

   ```bash
   cat > labels.tf <<'EOF'
   module "label" {
     source  = "cloudposse/label/null"
     version = "0.25.0"

     namespace = "lab"
     stage     = "exam"
     name      = "web"
   }

   output "label_id" {
     value = module.label.id
   }
   EOF
   terraform plan
   ```

   The plan fails with `Error: Module not installed` and asks you to run `terraform init`. Adding or changing a module source always needs a fresh download.
8. Download the module, then look where it went:

   ```bash
   terraform get
   ls .terraform/modules
   cat .terraform/modules/modules.json
   ```

   `terraform get` prints `Downloading registry.terraform.io/cloudposse/label/null 0.25.0 for label...`. The folder lists `label` and `modules.json`; `modules.json` is one line of JSON that records the source and `"Version": "0.25.0"` for `label`, and the local `./modules/web` entries with their own folder. `terraform get` downloads only modules; `terraform init` does modules, providers and the backend together.
9. Run init and apply (type `yes`):

   ```bash
   terraform init
   terraform apply
   ```

   The plan changes no resources, only outputs, and the apply prints `label_id = "lab-exam-web"`. To move to a newer version, you would change the constraint and run `terraform init -upgrade`.

## 5. Use the same module from Git

10. The registry module comes from the GitHub repository `cloudposse/terraform-null-label`, and each registry version is a Git tag there. Add a second call that reads the tag straight from Git, with a deliberate mistake:

    ```bash
    cat >> labels.tf <<'EOF'

    module "label_git" {
      source  = "git::https://github.com/cloudposse/terraform-null-label.git?ref=0.25.0"
      version = "0.25.0" # wrong on purpose

      namespace = "lab"
      stage     = "exam"
      name      = "git"
    }

    output "label_git_id" {
      value = module.label_git.id
    }
    EOF
    terraform init
    ```

    Init fails with `Error: Invalid registry module source address`: Terraform explains that `version` applies only to registry modules. For a Git source, the `?ref=` (a tag, branch or commit) is the version.
11. Remove the wrong line and initialise again:

    ```bash
    sed -i '/# wrong on purpose/d' labels.tf
    terraform init
    terraform apply
    ```

    Init prints `Downloading git::https://github.com/cloudposse/terraform-null-label.git?ref=0.25.0 for label_git...` and `.terraform/modules` now also holds `label_git`. Type `yes`; the apply prints `label_git_id = "lab-exam-git"`.

    Exam check: which sources accept the `version` argument? **Only registry sources** (the public registry or a private one such as HCP Terraform's). Git sources pin with `ref`, local paths have no version at all.

## 6. Module addresses in state

12. List the state:

    ```bash
    terraform state list
    ```

    You see four addresses: `module.web_blue.docker_container.this`, `module.web_blue.docker_image.this` and the same two under `module.web_green`. Resources inside a module are addressed as `module.<call name>.<type>.<name>`. The label modules create no resources, so they add nothing to state.
13. Commit the folder. The root `.gitignore` from the first lab keeps `.terraform/` and the state out:

    ```bash
    cd /workspaces/tf-assoc-lab
    git add 08-modules
    git status --short
    git commit -m "Lab: local, registry and Git modules"
    git push
    ```

    `git status --short` lists `main.tf`, `labels.tf`, `.terraform.lock.hcl` and the four module files, and nothing from `.terraform/`.

## Check your work

- Two module instances run with different ports (8181 and 8182), and both return the nginx page.
- The root module read only outputs; `module.web_blue.external_port` and `var.external_port` both failed.
- The registry module is pinned to `0.25.0` and was downloaded under `.terraform/modules/label`.
- `terraform state list` shows the `module.web_blue` and `module.web_green` addresses.

## Clean up

- Destroy (type `yes`):

  ```bash
  cd /workspaces/tf-assoc-lab/08-modules
  terraform destroy
  ```

  It ends with `Destroy complete! Resources: 4 destroyed.` The nginx image stays in Docker's cache because of `keep_locally = true`.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
