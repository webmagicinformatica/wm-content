# Lab: Variable precedence, outputs and complex types

**Goal:** declare variables of every common type, set one variable five different ways and record which value wins, feed a resource from a data source, and read normal and sensitive outputs. These are objectives 4a, 4c and 4d.

**Where and cost:** your `tf-assoc-lab` Codespace with Terraform 1.12 and Docker. No cloud account and no cost within the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace from the previous lab.

## 1. Declare variables of each type

1. Create the folder and `variables.tf`:

   ```bash
   cd /workspaces/tf-assoc-lab
   mkdir -p 05-variables && cd 05-variables
   cat > variables.tf <<'EOF'
   variable "env" {
     description = "Environment name"
     type        = string
     default     = "default"
   }

   variable "web_port" {
     description = "Host port for the web container"
     type        = number
     default     = 8086

     validation {
       condition     = var.web_port >= 8000 && var.web_port <= 8999
       error_message = "web_port must be between 8000 and 8999."
     }
   }

   variable "labels" {
     type = map(string)
     default = {
       team = "platform"
       exam = "terraform-associate"
     }
   }

   variable "extra_ports" {
     type    = list(number)
     default = [9001, 9002]
   }

   variable "settings" {
     type = object({
       image    = string
       replicas = number
     })
     default = {
       image    = "nginx:1.27-alpine"
       replicas = 1
     }
   }

   variable "admin_password" {
     type      = string
     sensitive = true
     default   = "change-me-123"
   }
   EOF
   ```

   You have a `string`, a `number` with a `validation` rule, a `map(string)`, a `list(number)`, an `object` with two typed attributes, and a `sensitive` string. (A real password never belongs in a default; it is here only to show how sensitive values behave.)

2. Create `main.tf`, which reads the existing Docker `bridge` network with a **data** block and creates an image and a container with **resource** blocks:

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

   data "docker_network" "bridge" {
     name = "bridge"
   }

   resource "docker_image" "web" {
     name         = var.settings.image
     keep_locally = true
   }

   resource "docker_container" "web" {
     name  = "vars-${var.env}"
     image = docker_image.web.image_id

     networks_advanced {
       name = data.docker_network.bridge.name
     }

     ports {
       internal = 80
       external = var.web_port
     }

     dynamic "labels" {
       for_each = var.labels
       content {
         label = labels.key
         value = labels.value
       }
     }
   }
   EOF
   ```

   `data.docker_network.bridge` only reads an object Terraform does not manage; `docker_container.web` creates one. The `dynamic "labels"` block turns each map entry into a label.

3. Create `outputs.tf`:

   ```bash
   cat > outputs.tf <<'EOF'
   output "container_name" {
     value = docker_container.web.name
   }

   output "bridge_driver" {
     value = data.docker_network.bridge.driver
   }

   output "admin_password" {
     value     = var.admin_password
     sensitive = true
   }
   EOF
   terraform init
   ```

## 2. Five ways to set one variable

4. Ask `terraform console` for the value of `var.env` after each change, and write down what you see. Start with the default:

   ```bash
   echo 'var.env' | terraform console
   ```

   It prints `"default"`.
5. Add a `terraform.tfvars` file, which Terraform loads automatically:

   ```bash
   echo 'env = "from-tfvars"' > terraform.tfvars
   echo 'var.env' | terraform console
   ```

   It prints `"from-tfvars"`.
6. Add a `*.auto.tfvars` file, also loaded automatically, after `terraform.tfvars`:

   ```bash
   echo 'env = "from-auto-tfvars"' > dev.auto.tfvars
   echo 'var.env' | terraform console
   ```

   It prints `"from-auto-tfvars"`.
7. Set an environment variable as well:

   ```bash
   export TF_VAR_env=from-env-var
   echo 'var.env' | terraform console
   ```

   It still prints `"from-auto-tfvars"`: `TF_VAR_` environment variables have the **lowest** precedence of the ways you set a value. (Remove both files with `mv terraform.tfvars t.bak; mv dev.auto.tfvars a.bak`, run the command again, and you see `"from-env-var"`; then move them back with `mv t.bak terraform.tfvars; mv a.bak dev.auto.tfvars`.)
8. Finally, pass `-var` on the command line:

   ```bash
   echo 'var.env' | terraform console -var env=from-cli
   unset TF_VAR_env
   ```

   It prints `"from-cli"`. The order, lowest to highest: default, `TF_VAR_` environment variable, `terraform.tfvars`, `*.auto.tfvars`, then `-var` and `-var-file` options (if several are given, the last one wins).

## 3. Validation, apply and outputs

9. Try a value the validation rule rejects:

   ```bash
   terraform plan -var web_port=80
   ```

   It fails with `Error: Invalid value for variable` and your message `web_port must be between 8000 and 8999.`
10. Apply with the valid default, typing `yes`:

    ```bash
    terraform apply
    ```

    The plan shows `admin_password = (sensitive value)`, `bridge_driver = "bridge"` and `container_name = "vars-from-auto-tfvars"`. It ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.`
11. Read the outputs:

    ```bash
    terraform output
    terraform output -raw admin_password; echo
    terraform output -json
    ```

    `terraform output` hides the password as `<sensitive>`. Asking for it by name with `-raw` prints it, and `-json` shows it with `"sensitive": true`. Marking a value sensitive hides it on screen; it does not encrypt it or remove it from state.

## 4. Index complex types

12. Try these one at a time:

    ```bash
    echo 'var.labels["team"]' | terraform console
    echo 'var.extra_ports[1]' | terraform console
    echo 'var.settings.image' | terraform console
    echo 'keys(var.labels)' | terraform console
    ```

    They print `"platform"` (a map by key), `9002` (a list by index from 0), `"nginx:1.27-alpine"` (an object attribute) and the list of map keys, sorted.

13. Exam check, answer before reading:
    - `TF_VAR_env` and `terraform.tfvars` both set `env`. Which wins? **`terraform.tfvars`.**
    - How do you read a single value from a map variable? **`var.name["key"]`.**
    - Does `sensitive = true` keep a value out of state? **No.**

## Check your work

- You recorded the precedence order, and `-var` won over every other source.
- The data source's `bridge` network was used by the container, and `bridge_driver` printed `"bridge"`.
- The sensitive output showed only when you asked for it by name.

## Clean up

- Destroy, typing `yes`, then remove the practice variable files:

  ```bash
  terraform destroy
  rm -f terraform.tfvars dev.auto.tfvars
  ```

  `destroy` ends with `Destroy complete! Resources: 2 destroyed.`
- Commit the folder from `/workspaces/tf-assoc-lab` (`git add 05-variables && git commit -m "Lab 5: variables" && git push`).
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
