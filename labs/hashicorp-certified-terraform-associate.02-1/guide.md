# Lab: One workflow, many providers: containers, files and keys together

**Goal:** build one small stack from four providers published by different authors (Docker, random, local files and TLS keys), and see that Terraform plans, orders and destroys all of it with one workflow. This is what "service-agnostic" means for objective 1c.

**Where and cost:** your `tf-assoc-lab` Codespace with Terraform 1.12 and Docker. No cloud account and no cost within the free monthly Codespaces allowance. About 25 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace from the previous lab (open it from **Code > Codespaces** on the repository page if it is stopped).

## 1. Write a configuration with four providers

1. Create the lab folder:

   ```bash
   cd /workspaces/tf-assoc-lab
   mkdir -p 02-agnostic && cd 02-agnostic
   ```

2. Create `main.tf`:

   ```bash
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
       random = {
         source  = "hashicorp/random"
         version = "~> 3.7"
       }
       local = {
         source  = "hashicorp/local"
         version = "~> 2.5"
       }
       tls = {
         source  = "hashicorp/tls"
         version = "~> 4.0"
       }
     }
   }

   provider "docker" {}

   resource "random_string" "suffix" {
     length  = 4
     special = false
     upper   = false
   }

   resource "docker_network" "app" {
     name = "agnostic-${random_string.suffix.result}"
   }

   resource "docker_image" "nginx" {
     name         = "nginx:1.27-alpine"
     keep_locally = true
   }

   resource "docker_container" "web" {
     name  = "web-${random_string.suffix.result}"
     image = docker_image.nginx.image_id

     networks_advanced {
       name = docker_network.app.name
     }

     ports {
       internal = 80
       external = 8082
     }
   }

   resource "tls_private_key" "deploy" {
     algorithm = "ED25519"
   }

   resource "local_file" "inventory" {
     filename = "${path.module}/inventory.txt"
     content  = <<-EOT
       network:   ${docker_network.app.name}
       container: ${docker_container.web.name}
       ssh key:   ${tls_private_key.deploy.public_key_openssh}
     EOT
   }

   output "url" {
     value = "http://localhost:8082"
   }
   EOF
   ```

   Four providers, four sources: `kreuzwerker/docker` is a community provider from the Terraform Registry, while `random`, `local` and `tls` are published by HashiCorp. None of them knows about the others. Terraform core joins them up through references, such as `random_string.suffix.result` inside the network name.

3. Check the style and initialise:

   ```bash
   terraform fmt -check
   terraform init
   ```

   `fmt -check` prints nothing, because the file is already formatted. `init` installs all four providers and ends with `Terraform has been successfully initialized!`. The docker provider is marked `self-signed`, because community providers are signed by their own authors; HashiCorp's providers say `signed by HashiCorp`.

## 2. Read how Terraform orders work across providers

4. Show the providers this configuration needs:

   ```bash
   terraform providers
   ```

   The tree lists `hashicorp/random`, `hashicorp/local`, `hashicorp/tls` and `kreuzwerker/docker` with their version constraints.

5. Print the dependency edges from the graph:

   ```bash
   terraform graph | grep -- '->'
   ```

   Among the lines you find `"docker_network.app" -> "random_string.suffix"`, `"docker_container.web" -> "docker_network.app"` and `"local_file.inventory" -> "tls_private_key.deploy"`. Each arrow points from a resource to one it depends on, and every one of them comes from a reference in the code. You never wrote `depends_on`.

6. Plan:

   ```bash
   terraform plan
   ```

   Six resources `will be created`, from four providers, and the plan ends with `Plan: 6 to add, 0 to change, 0 to destroy.`

## 3. Apply, test and destroy

7. Apply, typing `yes` when asked:

   ```bash
   terraform apply
   ```

   Terraform starts everything that depends on nothing (the random suffix, the TLS key and the image) first, in parallel, then the network, then the container, and the file last. It ends with `Apply complete! Resources: 6 added, 0 changed, 0 destroyed.` and `url = "http://localhost:8082"`.

8. Check the result:

   ```bash
   curl -s localhost:8082 | grep title
   cat inventory.txt
   docker ps --format '{{.Names}} {{.Ports}}'
   ```

   `curl` prints `<title>Welcome to nginx!</title>`. `inventory.txt` lists the network, the container and an `ssh-ed25519` public key. `docker ps` shows `web-xxxx` with `0.0.0.0:8082->80/tcp`, where `xxxx` is your random suffix.

9. Answer these before reading on:
   - Which part of Terraform knows how to create a Docker network? **The docker provider.** Terraform core only builds the graph and calls providers.
   - Why did the container wait for the network? **Because its `networks_advanced` block refers to `docker_network.app.name`**, an implicit dependency.
   - Could the same workflow manage a cloud network and an on-premises firewall together? **Yes**, with a provider for each: that is how Terraform supports multi-cloud and hybrid workflows.

10. Remove everything with one command, typing `yes`:

    ```bash
    terraform destroy
    ```

    It ends with `Destroy complete! Resources: 6 destroyed.` Terraform destroys in reverse order: the file and the container before the network.

11. Commit the configuration and the lock file:

    ```bash
    cd /workspaces/tf-assoc-lab
    git add 02-agnostic
    git commit -m "Lab 2: one workflow, four providers"
    git push
    ```

## Check your work

- One apply built objects from four providers, and `curl` showed the nginx welcome page.
- `terraform providers` listed all four providers.
- One `terraform destroy` removed all six resources.

## Clean up

- `terraform destroy` in `02-agnostic/` already removed every object; `docker ps` shows no `web-` container.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
