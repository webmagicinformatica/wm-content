# Lab: Variables, outputs, locals and tfvars for two environments

**Goal:** replace hard-coded values with typed input variables (one with a validation rule), add locals and outputs, set values per environment with `dev.tfvars` and `prod.tfvars`, and see which value wins when several sources set the same variable.

**Where and cost:** your `tf-lab` Codespace with Docker. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-lab` Codespace (start it again from **Code > Codespaces** if it stopped).
- No lab containers are running: `docker ps` shows none from earlier labs.

## 1. Split the configuration into files

1. Create the folder and the provider requirements:

   ```bash
   mkdir -p /workspaces/tf-lab/04-config && cd /workspaces/tf-lab/04-config
   cat > versions.tf <<'EOF'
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
   EOF
   ```

2. Declare the input variables in `variables.tf`:

   ```bash
   cat > variables.tf <<'EOF'
   variable "environment" {
     description = "Name of the environment, used in names and settings."
     type        = string
   }

   variable "name_prefix" {
     description = "Prefix for every resource name."
     type        = string
     default     = "shop"
   }

   variable "image" {
     description = "Container image for the web server."
     type        = string
     default     = "nginx:1.29"
   }

   variable "port" {
     description = "Port published on the Codespace for the web server."
     type        = number
     default     = 8080

     validation {
       condition     = var.port >= 1024 && var.port <= 65535
       error_message = "The port must be between 1024 and 65535."
     }
   }
   EOF
   ```

   `environment` has no default, so it is **required**. The others have defaults. `port` has a `validation` block that rejects ports below 1024.

3. Use the variables, with locals for values you compute once, in `main.tf`:

   ```bash
   cat > main.tf <<'EOF'
   locals {
     name = "${var.name_prefix}-${var.environment}"

     env_vars = {
       APP_ENV  = var.environment
       APP_NAME = local.name
     }
   }

   resource "docker_image" "web" {
     name         = var.image
     keep_locally = true
   }

   resource "docker_container" "web" {
     name  = "${local.name}-web"
     image = docker_image.web.image_id
     env   = [for k, v in local.env_vars : "${k}=${v}"]

     ports {
       internal = 80
       external = var.port
     }
   }
   EOF
   ```

   `local.name` builds a naming convention (`shop-dev`) from two variables. `local.env_vars` is a map, and a `for` expression turns it into the list of `KEY=value` strings the container's `env` argument expects.

4. Add outputs in `outputs.tf`:

   ```bash
   cat > outputs.tf <<'EOF'
   output "container_name" {
     description = "Name of the web container."
     value       = docker_container.web.name
   }

   output "url" {
     description = "Address of the web server inside the Codespace."
     value       = "http://localhost:${var.port}"
   }
   EOF
   ```

5. Create one variable file per environment:

   ```bash
   printf 'environment = "dev"\nport        = 8080\n' > dev.tfvars
   printf 'environment = "prod"\nport        = 8090\nimage       = "nginx:1.29-alpine"\n' > prod.tfvars
   cat dev.tfvars prod.tfvars
   ```

   These files hold no secrets, so they can be committed. (Terraform loads `terraform.tfvars` and `*.auto.tfvars` automatically; files with other names, like these, load only with `-var-file`.)

## 2. Plan each environment

6. Initialise, then plan with each file:

   ```bash
   terraform fmt
   terraform init
   terraform plan -var-file=dev.tfvars
   terraform plan -var-file=prod.tfvars
   ```

   The dev plan creates `shop-dev-web` with `external = 8080`, `APP_ENV=dev` and the `nginx:1.29` image. The prod plan creates `shop-prod-web` with `external = 8090`, `APP_ENV=prod` and `nginx:1.29-alpine`. Same code, different values. Both end with `Plan: 2 to add` and show the `container_name` output that will be set.

7. Try a plan with no values at all:

   ```bash
   terraform plan -input=false
   ```

   It fails with `Error: No value for required variable` and points at `variable "environment"`. Without `-input=false`, Terraform would stop and ask you to type a value; pipelines always use `-input=false` so they fail instead of waiting.

## 3. Which value wins

8. Set the port in an environment variable as well, and compare:

   ```bash
   export TF_VAR_port=9000
   terraform plan -input=false -var environment=test | grep external
   terraform plan -input=false -var-file=dev.tfvars | grep external
   terraform plan -input=false -var-file=dev.tfvars -var port=8085 | grep external
   unset TF_VAR_port
   ```

   The results are `9000`, then `8080`, then `8085`. Environment variables (`TF_VAR_port`) have the lowest precedence; a `-var-file` overrides them; `-var` and `-var-file` options are applied in the order you type them, so the later `-var port=8085` wins.

## 4. Break the validation rule

9. Pass a port that the rule rejects:

   ```bash
   terraform plan -input=false -var-file=dev.tfvars -var port=80
   ```

   It fails with `Error: Invalid value for variable` and your own message: `The port must be between 1024 and 65535.` The bad value is stopped before anything is planned.

## 5. Apply dev and use the outputs

10. Apply the dev environment (type `yes`):

    ```bash
    terraform apply -var-file=dev.tfvars
    ```

    It ends with the outputs: `container_name = "shop-dev-web"` and `url = "http://localhost:8080"`.

11. Use an output in a shell command, the way scripts do:

    ```bash
    terraform output
    terraform output -raw url
    curl -s "$(terraform output -raw url)" | grep '<title>'
    docker inspect shop-dev-web --format '{{range .Config.Env}}{{println .}}{{end}}' | grep APP_
    ```

    `-raw` prints the value with no quotes, so it works inside `$( )`. curl prints `<title>Welcome to nginx!</title>`, and the container has `APP_ENV=dev` and `APP_NAME=shop-dev`.

12. Commit (the tfvars files included; the state is ignored by `.gitignore`):

    ```bash
    cd /workspaces/tf-lab && git add 04-config && git commit -m "Lab 4: variables, locals and outputs" && git push
    ```

## Check your work

- `-var port=80` was rejected with your validation message.
- The dev and prod plans differ only in the name, port, environment value and image.
- `curl -s "$(terraform output -raw url)"` returned the nginx page.

## Clean up

- **Keep the dev stack**: the next lab continues in `04-config` and changes it. If you stop the Codespace, the container stops too; run `terraform apply -var-file=dev.tfvars` again when you come back and Terraform starts a new one.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
