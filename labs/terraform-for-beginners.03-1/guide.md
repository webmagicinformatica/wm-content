# Lab: Providers, versions, data sources and aliases

**Goal:** declare four providers with version constraints, read existing objects with data sources, combine providers through references, create a resource through an aliased provider configuration, and see what happens when a constraint and the lock file disagree.

**Where and cost:** your `tf-lab` Codespace with Docker. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-lab` Codespace (start it again from **Code > Codespaces** if it stopped).
- The previous lab's stack is destroyed; `docker ps` shows no lab containers.

## 1. Declare the providers

1. Create the folder and a `versions.tf` file with the Terraform and provider requirements:

   ```bash
   mkdir -p /workspaces/tf-lab/03-providers && cd /workspaces/tf-lab/03-providers
   cat > versions.tf <<'EOF'
   terraform {
     required_version = ">= 1.17.0, < 2.0.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
       random = {
         source  = "hashicorp/random"
         version = "~> 3.9"
       }
       tls = {
         source  = "hashicorp/tls"
         version = "~> 4.4"
       }
       local = {
         source  = "hashicorp/local"
         version = ">= 2.9.0"
       }
     }
   }
   EOF
   ```

   Four providers from two namespaces: `hashicorp/*` (official) and `kreuzwerker/docker` (community). Three use the pessimistic operator `~>` ("this minor version or newer, within the same major version"); `local` only sets a minimum.

2. Create `providers.tf` with a default Docker configuration and a second, aliased one:

   ```bash
   cat > providers.tf <<'EOF'
   # The default Docker provider configuration
   provider "docker" {}

   # A second, aliased configuration. Here it points at the same Docker Engine;
   # in a cloud it would be another region or account.
   provider "docker" {
     alias = "edge"
     host  = "unix:///var/run/docker.sock"
   }
   EOF
   ```

   In a cloud, the alias would usually point at another region or account. Here both point at the same Docker Engine, so you can practise the syntax without a second machine.

## 2. Read existing objects and combine providers

3. Create `main.tf`:

   ```bash
   cat > main.tf <<'EOF'
   # Read things that already exist: Docker's default bridge network and the nginx image
   data "docker_network" "bridge" {
     name = "bridge"
   }

   resource "docker_image" "nginx" {
     name         = "nginx:1.29"
     keep_locally = true
   }

   data "docker_image" "nginx" {
     name = docker_image.nginx.name
   }

   resource "random_id" "suffix" {
     byte_length = 2
   }

   resource "docker_container" "web" {
     name  = "web-${random_id.suffix.hex}"
     image = data.docker_image.nginx.repo_digest

     networks_advanced {
       name = data.docker_network.bridge.name
     }

     labels {
       label = "lab.bridge-subnet"
       value = one(data.docker_network.bridge.ipam_config).subnet
     }
   }

   # A container created through the aliased provider configuration
   resource "docker_container" "edge" {
     provider = docker.edge
     name     = "edge-${random_id.suffix.hex}"
     image    = docker_image.nginx.image_id
   }

   # tls makes a key and a self-signed certificate; local writes the certificate to disk
   resource "tls_private_key" "site" {
     algorithm   = "ECDSA"
     ecdsa_curve = "P256"
   }

   resource "tls_self_signed_cert" "site" {
     private_key_pem       = tls_private_key.site.private_key_pem
     validity_period_hours = 24
     allowed_uses          = ["digital_signature", "server_auth"]

     subject {
       common_name = "web-${random_id.suffix.hex}.example.com"
     }
   }

   resource "local_file" "cert" {
     filename = "${path.module}/site.crt"
     content  = tls_self_signed_cert.site.cert_pem
   }
   EOF
   ```

   Read the file before you run it:
   - `data "docker_network" "bridge"` reads the network Docker creates by itself. Terraform reads it but never manages it.
   - `data "docker_image" "nginx"` reads the pulled image, and the container uses its `repo_digest` attribute (the exact image digest).
   - `random_id`, `tls_*` and `local_file` come from three more providers, joined by references: the certificate's name uses the random suffix, and the file's content is the certificate.
   - `docker_container.edge` sets `provider = docker.edge`, so it is created through the aliased configuration.

4. Initialise and read the lock file:

   ```bash
   terraform fmt
   terraform init
   grep -E '^provider|version' .terraform.lock.hcl
   ```

   Init installs `hashicorp/random`, `hashicorp/tls`, `hashicorp/local` (signed by HashiCorp) and `kreuzwerker/docker` (self-signed by its publisher). The lock file has one `provider` block per provider with the exact version chosen.

5. Apply (type `yes`):

   ```bash
   terraform apply
   ```

   It ends with `Apply complete! Resources: 7 added, 0 changed, 0 destroyed.` The two data sources are read, not added.

6. Check the results:

   ```bash
   terraform providers
   terraform state list
   docker ps --format '{{.Names}}  {{.Label "lab.bridge-subnet"}}'
   openssl x509 -in site.crt -noout -subject
   ```

   - `terraform providers` lists the four providers with their constraints.
   - `terraform state list` shows `data.docker_image.nginx` and `data.docker_network.bridge` next to the managed resources.
   - Docker lists `web-xxxx` with the bridge network's subnet as a label (read by the data source), and `edge-xxxx`.
   - The certificate's subject is `CN = web-xxxx.example.com`, with the same random suffix.

## 3. When a constraint and the lock file disagree

7. Change the random provider's constraint to an older major version, then run init:

   ```bash
   sed -i 's/version = "~> 3.9"/version = "~> 2.3"/' versions.tf
   terraform init
   ```

   Init fails with `Error: Failed to query available provider packages` and explains that the locked version `3.9.x does not match configured version constraint ~> 2.3`, so you must use `terraform init -upgrade` to allow a different version. The lock file protects you from an accidental change of provider version.

8. Put the constraint back and ask for the newest versions allowed:

   ```bash
   sed -i 's/version = "~> 2.3"/version = "~> 3.9"/' versions.tf
   terraform init -upgrade
   ```

   Init prints `Finding ... versions matching ...` for each provider, then `Using previously-installed ...` because the versions you have are already the newest that match. In a real project, you would read the provider's changelog, run `init -upgrade`, run a plan, and commit the updated lock file in a pull request.

## 4. Clean up and commit

9. Destroy (type `yes`) and commit:

   ```bash
   terraform destroy
   rm -f site.crt
   cd /workspaces/tf-lab && git add 03-providers && git commit -m "Lab 3: providers" && git push
   ```

   Destroy ends with `Destroy complete! Resources: 7 destroyed.` The certificate file was deleted by the destroy; `rm -f` just makes sure.

## Check your work

- `terraform providers` listed four providers with the constraints from `versions.tf`, and `.terraform.lock.hcl` records the exact version chosen for each.
- The `web` container's label holds the subnet read by the `docker_network` data source.
- The `edge` container was created through `provider = docker.edge`.
- Destroy left no `web-` or `edge-` containers (`docker ps` shows none).

## Clean up

- Destroyed in the last step.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
