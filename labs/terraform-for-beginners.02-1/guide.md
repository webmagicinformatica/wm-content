# Lab: The core workflow with real containers

**Goal:** use the Docker provider to run a real nginx web server, and practise every step of the core workflow on it: format, validate, init, a saved plan, apply, a change that forces replacement, `-replace`, a destroy plan and destroy.

**Where and cost:** your `tf-lab` Codespace. Terraform talks to the Docker Engine inside the Codespace, so the "infrastructure" is real containers with no cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-lab` Codespace from the first lab (start it again from **Code > Codespaces** if it stopped).
- Check that Docker answers: `docker ps` prints a header line and no error.

## 1. Write the configuration

1. Create the lab folder and a deliberately untidy file:

   ```bash
   mkdir -p /workspaces/tf-lab/02-workflow && cd /workspaces/tf-lab/02-workflow
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.17"
     required_providers {
       docker = {
         source = "kreuzwerker/docker"
         version = "~> 4.7"
       }
     }
   }

   provider "docker" {}

   resource "docker_image" "nginx" {
   name = "nginx:1.29"
   keep_locally = true
   }

   resource "docker_container" "web" {
     name = "lab-web"
     image = docker_image.nginx.image_id
     ports {
       internal = 80
       external = 8080
     }
   }
   EOF
   ```

   `kreuzwerker/docker` is a community provider for the Docker Engine. `docker_image` pulls the image (and `keep_locally` leaves it on disk when you destroy). `docker_container` runs it and publishes container port 80 on port 8080 of the Codespace. The container refers to the image's ID, so Terraform pulls the image first.

## 2. Format, initialise and validate

2. Show what `terraform fmt` would change, then let it fix the file:

   ```bash
   terraform fmt -check -diff
   terraform fmt
   cat main.tf
   ```

   The first command prints a diff and exits with a non-zero code: that is how a pipeline fails on untidy code. The second prints `main.tf`. The file is now indented consistently, with the `=` signs aligned.
3. Initialise the folder and look at the lock file:

   ```bash
   terraform init
   cat .terraform.lock.hcl
   ```

   Init reports `Installed kreuzwerker/docker v4.7.x`. The lock file records that exact version and its hashes.
4. Validate the configuration:

   ```bash
   terraform validate
   ```

   It prints `Success! The configuration is valid.` Validate checks the syntax and references only; it doesn't contact Docker.

## 3. Save a plan, read it and apply it

5. Save the plan to a file:

   ```bash
   terraform plan -out=tfplan
   ```

   The plan shows `docker_container.web will be created` and `docker_image.nginx will be created`, then `Plan: 2 to add, 0 to change, 0 to destroy.` and `Saved the plan to: tfplan`.
6. Read the saved plan again, as a reviewer would:

   ```bash
   terraform show tfplan
   ```

   Values such as the container's `id` show `(known after apply)`: Docker assigns them when it creates the container.
7. Apply exactly that plan. A saved plan applies without asking for `yes`, because you already reviewed it:

   ```bash
   terraform apply tfplan
   ```

   It ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.`
8. Check the real infrastructure:

   ```bash
   docker ps --format '{{.Names}}  {{.ID}}  {{.Ports}}'
   curl -s localhost:8080 | grep '<title>'
   ```

   Docker lists `lab-web` with `0.0.0.0:8080->80/tcp`, and curl prints `<title>Welcome to nginx!</title>`. Codespaces may also offer to open port 8080 in the browser; you can open it to see the same page.

## 4. Change something that forces replacement

9. Change the published port from 8080 to 8081:

   ```bash
   sed -i 's/external = 8080/external = 8081/' main.tf
   terraform plan
   ```

   Read the plan: `docker_container.web must be replaced`, the line `~ external = 8080 -> 8081 # forces replacement`, and `Plan: 1 to add, 0 to change, 1 to destroy.` A running container's ports can't be changed, so the provider replaces it. The image is not touched.
10. Apply it with `terraform apply` and `yes`, then check: `curl -s localhost:8081 | grep '<title>'` prints the nginx title again.

## 5. Force a replacement with -replace

11. Note the container's ID, replace it on purpose, and compare:

    ```bash
    terraform state show docker_container.web | grep -E '^ +id '
    terraform apply -replace=docker_container.web
    terraform state show docker_container.web | grep -E '^ +id '
    ```

    The plan says `docker_container.web will be replaced, as requested`. Type `yes`. The second `id` is different: a new container, with no configuration change. This is how you recreate one broken object without touching the rest.

## 6. Destroy

12. Preview the destroy, then destroy (type `yes`):

    ```bash
    terraform plan -destroy
    terraform destroy
    ```

    The preview lists both resources `will be destroyed` and `Plan: 0 to add, 0 to change, 2 to destroy.` The destroy ends with `Destroy complete! Resources: 2 destroyed.`
13. Check that nothing is left and commit:

    ```bash
    docker ps --filter name=lab-web --format '{{.Names}}'
    rm -f tfplan
    cd /workspaces/tf-lab && git add 02-workflow && git commit -m "Lab 2: core workflow" && git push
    ```

    The `docker ps` command prints nothing. (The nginx image stays on disk because of `keep_locally`, which saves a download in later labs.)

## Check your work

- curl on the published port returned the nginx welcome page.
- Changing the port showed `-/+` with `# forces replacement`.
- `-replace` gave the container a new ID.
- After destroy, `docker ps` shows no `lab-web` container.

## Clean up

- Destroyed in the last step; the saved plan file is deleted (it can contain values from your configuration and should never be committed).
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
