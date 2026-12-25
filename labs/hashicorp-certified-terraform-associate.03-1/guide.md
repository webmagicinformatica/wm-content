# Lab: Provider versions, the lock file, upgrades and aliases

**Goal:** see exactly how version constraints, `terraform init`, `init -upgrade` and the dependency lock file work together, read the error for a constraint nothing can meet, and use two configurations of one provider with `alias`. These are objectives 2a, 2b and 2c.

**Where and cost:** your `tf-assoc-lab` Codespace with Terraform 1.12 and Docker. No cloud account and no cost within the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace from the previous lab.

## 1. Pin an exact provider version

1. Create the folder and a configuration that pins one exact, older version of the random provider:

   ```bash
   cd /workspaces/tf-assoc-lab
   mkdir -p 03-providers && cd 03-providers
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       random = {
         source  = "hashicorp/random"
         version = "= 3.7.2"
       }
     }
   }

   resource "random_id" "build" {
     byte_length = 4
   }
   EOF
   terraform init
   ```

   `init` prints `Finding hashicorp/random versions matching "3.7.2"...` and `Installed hashicorp/random v3.7.2`.

2. Read the lock file:

   ```bash
   cat .terraform.lock.hcl
   ```

   The `provider "registry.terraform.io/hashicorp/random"` block shows `version = "3.7.2"`, `constraints = "3.7.2"` and a list of `hashes`. The lock file records the provider version actually selected and its checksums. It never records module versions.

## 2. Loosen the constraint, then upgrade

3. Change the constraint to the pessimistic operator and run `init` again:

   ```bash
   sed -i 's/= 3.7.2/~> 3.7/' main.tf
   terraform init
   ```

   `init` says `Reusing previous version of hashicorp/random from the dependency lock file` and `Using previously-installed hashicorp/random v3.7.2`. A newer 3.x exists and would satisfy `~> 3.7`, but the lock file wins: plain `init` never upgrades a locked provider.

4. Upgrade on purpose:

   ```bash
   terraform init -upgrade
   grep -A2 'hashicorp/random' .terraform.lock.hcl
   ```

   `init -upgrade` prints `Finding hashicorp/random versions matching "~> 3.7"...` and installs the newest 3.x release (3.9.1 when this was written). The lock file now shows that version and `constraints = "~> 3.7"`. `~> 3.7` allows any 3.x from 3.7 up, but never 4.0.

5. Try a constraint that no release can meet:

   ```bash
   sed -i 's/~> 3.7/>= 9.0/' main.tf
   terraform init -upgrade
   ```

   It fails with `Error: Failed to query available provider packages` and `no available releases match the given constraints >= 9.0.0`. Put the constraint back:

   ```bash
   sed -i 's/>= 9.0/~> 3.7/' main.tf
   ```

## 3. Two configurations of one provider

6. Add the docker provider to the existing `required_providers` block. A module may have only **one** `required_providers` block, so edit `main.tf` rather than adding another `terraform` block in a new file:

   ```bash
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       random = {
         source  = "hashicorp/random"
         version = "~> 3.7"
       }
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
     }
   }

   resource "random_id" "build" {
     byte_length = 4
   }
   EOF
   ```

7. Create `docker.tf` with a default provider configuration and a second one with an alias:

   ```bash
   cat > docker.tf <<'EOF'
   # The default configuration of the docker provider
   provider "docker" {
     host = "unix:///var/run/docker.sock"
   }

   # A second configuration of the same provider, with an alias
   provider "docker" {
     alias = "lab"
     host  = "unix:///var/run/docker.sock"
   }

   resource "docker_network" "default_cfg" {
     name = "net-default-${random_id.build.hex}"
   }

   resource "docker_network" "aliased" {
     provider = docker.lab
     name     = "net-aliased-${random_id.build.hex}"
   }
   EOF
   terraform init
   terraform apply
   ```

   Type `yes` when asked. Both configurations talk to the same Docker daemon here; in real work the alias would point at another region, account or host, such as `provider "aws" { alias = "west" ... }` used with `provider = aws.west`. The apply ends with `Apply complete! Resources: 3 added, 0 changed, 0 destroyed.`

8. See which configuration each network used:

   ```bash
   grep '"provider"' terraform.tfstate
   ```

   One line shows `…kreuzwerker/docker\"].lab` (the aliased network), another `…kreuzwerker/docker\"]` (the default configuration), and a third the random provider. A resource without a `provider` argument always uses the default, un-aliased configuration.

## 4. Lock checksums for other platforms

9. Teammates on a Mac would need checksums for their platform too. Add them:

   ```bash
   terraform providers lock -platform=linux_amd64 -platform=darwin_arm64
   grep -c 'h1:' .terraform.lock.hcl
   ```

   The command asks you to review the changes in `.terraform.lock.hcl` and commit them. The count of `h1:` checksums is now 4: one per provider per platform.

10. Exam check, answer before reading:
    - Does plain `terraform init` move a locked provider to a newer version? **No**, only `init -upgrade` does.
    - Which operator allows 3.8 and 3.9 but not 4.0? **`~> 3.7`**.
    - How does a resource choose a non-default provider configuration? **With `provider = <name>.<alias>`**.

## Check your work

- The lock file showed 3.7.2 first, then a newer 3.x after `terraform init -upgrade`.
- The `>= 9.0` constraint failed at `init`.
- `terraform.tfstate` shows one network created through `docker.lab`.

## Clean up

- Destroy the networks and the random ID, typing `yes`:

  ```bash
  terraform destroy
  ```

  It ends with `Destroy complete! Resources: 3 destroyed.`
- Commit the folder (`git add 03-providers && git commit -m "Lab 3: providers" && git push` from `/workspaces/tf-assoc-lab`).
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
