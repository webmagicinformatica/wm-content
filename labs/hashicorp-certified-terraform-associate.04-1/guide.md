# Lab: Core workflow drill: fmt, validate, saved plans, replace and destroy

**Goal:** run every command of objective 3 on a real container: fix style with `terraform fmt`, read the errors `terraform validate` reports, save a plan and apply exactly that plan, see a stale plan refused, force a replacement with `-replace`, and preview a destroy.

**Where and cost:** your `tf-assoc-lab` Codespace with Terraform 1.12 and Docker. No cloud account and no cost within the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace from the previous lab.

## 1. Format a messy file

1. Create the folder and a configuration with deliberately bad formatting and two mistakes:

   ```bash
   cd /workspaces/tf-assoc-lab
   mkdir -p 04-workflow && cd 04-workflow
   cat > main.tf <<'EOF'
   terraform {
   required_version = "~> 1.12.0"
     required_providers {
       docker = {
       source = "kreuzwerker/docker"
         version = "~> 4.7"
       }
     }
   }

   resource "docker_image" "nginx" {
   name = "nginx:1.27-alpine"
         keep_locally = true
   }

   resource "docker_container" "web" {
     name = "workflow-web"
     imagee = docker_image.nginx.image_id
     ports {
       internal = 80
       external = var.web_port
     }
   }
   EOF
   ```

2. Check the style the way a CI pipeline would:

   ```bash
   terraform fmt -check
   echo "exit code: $?"
   ```

   It prints `main.tf` (the file that needs formatting) and `exit code: 3`. Any non-zero exit code fails a pipeline step.
3. See what would change, then fix it:

   ```bash
   terraform fmt -check -diff
   terraform fmt
   terraform fmt -check && echo "formatted"
   ```

   The diff shows indentation fixed and the `=` signs lined up. `terraform fmt` rewrites the file and prints its name; the last command prints `formatted`. `fmt` changes style only: the typo and the missing variable are still there.

## 2. Let validate find the mistakes

4. Initialise and validate:

   ```bash
   terraform init
   terraform validate
   ```

   It reports `Error: Reference to undeclared input variable` and `An input variable with the name "web_port" has not been declared.`
5. Declare the variable and validate again:

   ```bash
   cat >> main.tf <<'EOF'

   variable "web_port" {
     type    = number
     default = 8084
   }
   EOF
   terraform validate
   ```

   Now it reports two errors about the container: `Missing required argument` (`The argument "image" is required`) and `Unsupported argument` for `imagee`, with the hint `Did you mean "image"?`. `validate` checks syntax, argument names, types and references against the provider's schema, without touching any infrastructure.
6. Fix the typo and validate:

   ```bash
   sed -i 's/imagee =/image =/' main.tf
   terraform fmt
   terraform validate
   ```

   It prints `Success! The configuration is valid.`

## 3. Save a plan and apply exactly that plan

7. Save the plan to a file, and read it back:

   ```bash
   terraform plan -out=tfplan
   terraform show tfplan
   ```

   The plan ends with a note telling you to run `terraform apply "tfplan"` to perform exactly these actions. `terraform show tfplan` shows the same two resources `will be created` and `Plan: 2 to add, 0 to change, 0 to destroy.`
8. Apply the saved plan:

   ```bash
   terraform apply tfplan
   ```

   There is **no** confirmation prompt: a saved plan was already reviewed. It ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.` Check with `curl -s localhost:8084 | grep title`.

## 4. Replacements and a stale plan

9. Change the published port and plan:

   ```bash
   sed -i 's/default = 8084/default = 8085/' main.tf
   terraform plan
   ```

   The plan says `docker_container.web must be replaced`, marks `external = 8084 -> 8085 # forces replacement`, and ends with `Plan: 1 to add, 0 to change, 1 to destroy.` Apply it with `terraform apply` and `yes`.
10. Replace the container without changing any code:

    ```bash
    terraform apply -replace=docker_container.web
    ```

    The plan says `docker_container.web will be replaced, as requested`. Type `yes`. This is the current way to do what `terraform taint` used to do.
11. Save a destroy plan, then change the state before applying it:

    ```bash
    terraform plan -destroy -out=tfplan
    terraform apply -replace=docker_container.web -auto-approve
    terraform apply tfplan
    ```

    The `plan -destroy` shows `Plan: 0 to add, 0 to change, 2 to destroy.` without destroying anything. After the second command changed the state, the last one fails with `Error: Saved plan is stale`: Terraform refuses a plan made against an older state.

12. Exam check, answer before reading:
    - Does `terraform validate` need access to your infrastructure? **No.**
    - Does `terraform apply tfplan` ask for confirmation? **No.**
    - Which command previews a destroy without destroying? **`terraform plan -destroy`.**

## Check your work

- `terraform fmt -check` passes and `terraform validate` prints `Success!`.
- The saved plan applied without a prompt, and the stale saved plan was refused.
- `-replace` replaced only the container.

## Clean up

- Destroy everything, typing `yes`, and delete the plan file:

  ```bash
  terraform destroy
  rm -f tfplan
  ```

  `destroy` ends with `Destroy complete! Resources: 2 destroyed.`, and `docker ps` shows no `workflow-web` container.
- Commit the folder from `/workspaces/tf-assoc-lab` (`git add 04-workflow && git commit -m "Lab 4: workflow drill" && git push`); the `.gitignore` keeps `tfplan` out.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
