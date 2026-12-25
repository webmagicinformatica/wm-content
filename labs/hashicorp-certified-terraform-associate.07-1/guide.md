# Lab: Sensitive values, state and secrets from Vault

**Goal:** prove the facts behind objective 4h with your own eyes: a `sensitive` value is hidden in the plan but stored in plain text in state; a secret read from HashiCorp Vault with a data source lands in state too; and an `ephemeral` resource feeding a write-only argument keeps the secret out of state entirely.

**Where and cost:** your `tf-assoc-lab` Codespace with Terraform 1.12 and Docker; Vault runs as a dev server in a container. No cloud account and no cost within the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace from the previous lab.
- The Vault dev server keeps everything in memory and is for learning only. Never use dev mode or a fixed root token for real secrets.

## 1. Start Vault and store a secret

1. Start a Vault dev server with a known root token:

   ```bash
   docker run -d --name vault-dev --cap-add IPC_LOCK -p 8200:8200 \
     -e VAULT_DEV_ROOT_TOKEN_ID=lab-root-token hashicorp/vault:2.2.3
   sleep 3
   ```

2. Write a database password to the KV version 2 engine that dev mode mounts at `secret/`, using the `vault` CLI inside the container:

   ```bash
   docker exec -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN=lab-root-token \
     vault-dev vault kv put secret/exam/db password=Exam-S3cret-42
   ```

   The output starts with `=== Secret Path ===` and `secret/data/exam/db`.

3. Point the Terraform Vault provider at the server through environment variables, so no token appears in code:

   ```bash
   export VAULT_ADDR=http://127.0.0.1:8200
   export VAULT_TOKEN=lab-root-token
   ```

## 2. A sensitive variable is still in state

4. Create the folder, the provider requirements and a first configuration:

   ```bash
   cd /workspaces/tf-assoc-lab
   mkdir -p 07-secrets && cd 07-secrets
   cat > versions.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
       vault = {
         source  = "hashicorp/vault"
         version = "~> 5.0"
       }
     }
   }

   provider "vault" {}
   EOF
   cat > step1.tf <<'EOF'
   variable "admin_password" {
     type      = string
     sensitive = true
   }

   resource "docker_image" "app" {
     name         = "nginx:1.27-alpine"
     keep_locally = true
   }

   resource "docker_container" "app" {
     name  = "secrets-app"
     image = docker_image.app.image_id
     env   = ["ADMIN_PASSWORD=${var.admin_password}"]
   }
   EOF
   terraform init
   ```

   The empty `provider "vault" {}` block reads `VAULT_ADDR` and `VAULT_TOKEN` from the environment.

5. Set the variable from the environment and plan:

   ```bash
   export TF_VAR_admin_password='Pl4in-in-state'
   terraform plan
   ```

   The container's `env` shows as `(sensitive value)`: Terraform redacts anything derived from a sensitive variable.
6. Apply, typing `yes`, then search the state file:

   ```bash
   terraform apply
   grep -c 'Pl4in-in-state' terraform.tfstate
   ```

   The count is `1`. The value is in state, in plain text. `sensitive` only changes what is **shown**.

## 3. A secret from Vault with a data source

7. Read the Vault secret with a data source and pass it to a second container:

   ```bash
   cat > step2.tf <<'EOF'
   data "vault_kv_secret_v2" "db" {
     mount = "secret"
     name  = "exam/db"
   }

   resource "docker_container" "worker" {
     name  = "secrets-worker"
     image = docker_image.app.image_id
     env   = ["DB_PASSWORD=${data.vault_kv_secret_v2.db.data["password"]}"]
   }
   EOF
   terraform apply
   ```

   Type `yes`. It ends with `Apply complete! Resources: 1 added, 0 changed, 0 destroyed.`
8. Check the container and the state:

   ```bash
   docker exec secrets-worker printenv DB_PASSWORD
   grep -c 'Exam-S3cret-42' terraform.tfstate
   ```

   The container prints `Exam-S3cret-42`, and the count is `3`: the data source's `data` and `data_json` attributes and the container's `env` all hold the password. Vault keeps the secret out of your code, but a data source still copies it into state.

## 4. Ephemeral values and a write-only argument

9. Remove the data source and the worker, and read the secret with an **ephemeral** resource instead. Use it to write a copy for an app through the **write-only** argument `data_json_wo`:

   ```bash
   rm step2.tf
   cat > step3.tf <<'EOF'
   ephemeral "vault_kv_secret_v2" "db" {
     mount = "secret"
     name  = "exam/db"
   }

   resource "vault_kv_secret_v2" "app_copy" {
     mount = "secret"
     name  = "exam/app-db"
     data_json_wo = jsonencode({
       password = ephemeral.vault_kv_secret_v2.db.data["password"]
     })
     data_json_wo_version = 1
   }
   EOF
   terraform plan
   ```

   The plan destroys `secrets-worker` and creates `vault_kv_secret_v2.app_copy`, showing `data_json_wo = (write-only attribute)` instead of any value.
10. Apply, typing `yes`, and check Vault and the state:

    ```bash
    terraform apply
    docker exec -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN=lab-root-token \
      vault-dev vault kv get -field=password secret/exam/app-db; echo
    grep -c 'Exam-S3cret-42' terraform.tfstate
    grep -n '"data_json_wo"' terraform.tfstate
    ```

    Vault prints `Exam-S3cret-42` at the new path, but the count in state is `0`, and `data_json_wo` is stored as `null`. Ephemeral values are never written to state or plan files, and write-only arguments are sent to the provider without being stored. To send a new value later, you raise `data_json_wo_version`.
11. Try to output the ephemeral value:

    ```bash
    cat > out.tf <<'EOF'
    output "db_password" {
      value     = ephemeral.vault_kv_secret_v2.db.data["password"]
      sensitive = true
    }
    EOF
    terraform plan
    rm out.tf
    ```

    It fails with `Error: Ephemeral value not allowed`. Ephemeral values may only flow into places that are never stored, such as provider configuration, other ephemeral values and write-only arguments.

12. Exam check, answer before reading:
    - Does `sensitive = true` keep a value out of state? **No.**
    - A secret read with a Vault **data source**: is it in state? **Yes.** With an **ephemeral** resource? **No.**
    - What protects state that holds secrets? **A remote backend with encryption at rest and tight access control**, and never committing state to Git.

## Check your work

- The sensitive variable was redacted in the plan but counted `1` in `terraform.tfstate`.
- The Vault data source fed the worker container, and the password appeared in state.
- With the ephemeral resource and the write-only argument, the count in state was `0` while Vault held the copy.

## Clean up

- Destroy, typing `yes`, then stop Vault and clear the variables:

  ```bash
  terraform destroy
  docker rm -f vault-dev
  unset TF_VAR_admin_password VAULT_ADDR VAULT_TOKEN
  ```

  `destroy` ends with `Destroy complete! Resources: 3 destroyed.` Removing the dev container deletes every secret, because the dev server keeps nothing on disk.
- Commit the folder from `/workspaces/tf-assoc-lab` (`git add 07-secrets && git commit -m "Lab 7: secrets" && git push`); the `.gitignore` keeps the state file, with its secrets, out of Git.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
