# Lab: Keep a secret out of state with Vault, ephemeral values and write-only arguments

**Goal:** read a database password from HashiCorp Vault three ways and check where it ends up each time: with a data source (it lands in state), with an ephemeral resource (it doesn't), and through a write-only argument. Then generate and rotate an API key that is never written to state or plan files.

**Where and cost:** your `tf-lab` Codespace with Docker. Vault runs as a **dev server** in a container: it keeps everything in memory, starts unsealed and uses a fixed root token, which is fine for learning and never for real use. No cloud account. About 35 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-lab` Codespace. Earlier stacks are destroyed.

## 1. Start Vault and store a secret

1. Start a Vault dev server with a known root token:

   ```bash
   docker run -d --name vault-dev --cap-add IPC_LOCK -p 8200:8200 \
     -e VAULT_DEV_ROOT_TOKEN_ID=lab-root-token hashicorp/vault:2.2.3
   sleep 5
   ```

2. Set the address and token for this terminal, and define a short helper that runs the Vault CLI inside the container:

   ```bash
   export VAULT_ADDR=http://localhost:8200
   export VAULT_TOKEN=lab-root-token
   vault() { docker exec -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN=lab-root-token vault-dev vault "$@"; }
   vault status | grep -E 'Sealed|Version'
   ```

   `Sealed` is `false`. The Terraform Vault provider reads `VAULT_ADDR` and `VAULT_TOKEN` from the environment, so no token goes into your `.tf` files. If you open a new terminal, run step 2 again.

3. Store the database password in the KV version 2 secrets engine, which the dev server mounts at `secret/`:

   ```bash
   vault kv put secret/shop/db password=S3cret-from-vault
   vault kv get -field=password secret/shop/db
   ```

   The second command prints `S3cret-from-vault`.

## 2. A data source puts the secret in state

4. Create the folder and the provider requirements:

   ```bash
   mkdir -p /workspaces/tf-lab/09-secrets && cd /workspaces/tf-lab/09-secrets
   cat > versions.tf <<'EOF'
   terraform {
     required_version = "~> 1.17"

     required_providers {
       vault = {
         source  = "hashicorp/vault"
         version = "~> 5.14"
       }
       random = {
         source  = "hashicorp/random"
         version = "~> 3.9"
       }
     }
   }

   # Reads VAULT_ADDR and VAULT_TOKEN from the environment
   provider "vault" {}
   EOF
   ```

5. Read the secret with a data source and output it, marked sensitive:

   ```bash
   cat > main.tf <<'EOF'
   data "vault_kv_secret_v2" "db" {
     mount = "secret"
     name  = "shop/db"
   }

   output "db_password" {
     value     = data.vault_kv_secret_v2.db.data["password"]
     sensitive = true
   }
   EOF
   terraform init
   terraform apply
   ```

   Type `yes`. The output shows `db_password = <sensitive>`. The apply also warns `Deprecated value used` with `Deprecated. Please use new Ephemeral KVV2 Secret resource`: the provider itself steers you away from this data source, and the next steps show why.

6. Now look for the password:

   ```bash
   terraform output -raw db_password; echo
   grep -c 'S3cret-from-vault' terraform.tfstate
   ```

   `-raw` prints the password, and `grep -c` counts several matches in the state file. `sensitive` only hides the value in plan and apply output; the data source stored it in state in plain text.

## 3. An ephemeral resource keeps it out of state

7. Replace the data source with an **ephemeral resource**, keeping the same output:

   ```bash
   cat > main.tf <<'EOF'
   ephemeral "vault_kv_secret_v2" "db" {
     mount = "secret"
     name  = "shop/db"
   }

   output "db_password" {
     value     = ephemeral.vault_kv_secret_v2.db.data["password"]
     sensitive = true
   }
   EOF
   terraform apply
   ```

   It fails with `Error: Ephemeral value not allowed`: the output is not declared as ephemeral, so it can't take a value derived from an ephemeral one. Ephemeral values may only flow into places that are never stored, such as provider configuration, other ephemeral values and write-only arguments. (A root module can't have ephemeral outputs at all.)

8. Use the value the allowed way: copy it to the app's own path in Vault through the **write-only** argument `data_json_wo`:

   ```bash
   cat > main.tf <<'EOF'
   # Read the secret for this run only: never stored in state or plan files
   ephemeral "vault_kv_secret_v2" "db" {
     mount = "secret"
     name  = "shop/db"
   }

   # Copy it to the app's own path through a write-only argument
   resource "vault_kv_secret_v2" "app_db" {
     mount = "secret"
     name  = "app/db"

     data_json_wo = jsonencode({
       password = ephemeral.vault_kv_secret_v2.db.data["password"]
     })
     data_json_wo_version = 1
   }
   EOF
   terraform apply
   ```

   The plan shows `data_json_wo = (write-only attribute)` instead of a value. Type `yes`.

9. Check all three places:

   ```bash
   vault kv get -field=password secret/app/db
   grep -c 'S3cret-from-vault' terraform.tfstate
   grep -n 'data_json_wo' terraform.tfstate
   ```

   Vault has the password at `secret/app/db`. The state has **0** matches: `data_json_wo` is stored as `null`, and only `data_json_wo_version` (1) is kept.

## 4. Generate and rotate a key that never touches state

10. Add an ephemeral random key and store it in Vault with a write-only argument. Its version number is a variable, so you can rotate it:

    ```bash
    cat >> main.tf <<'EOF'

    variable "api_key_version" {
      description = "Increase this number to rotate the API key."
      type        = number
      default     = 1
    }

    # A new random key, generated for this run only
    ephemeral "random_password" "api_key" {
      length  = 32
      special = false
    }

    resource "vault_kv_secret_v2" "api_key" {
      mount = "secret"
      name  = "app/api-key"

      data_json_wo = jsonencode({
        key = ephemeral.random_password.api_key.result
      })
      data_json_wo_version = var.api_key_version
    }
    EOF
    terraform apply
    K1=$(vault kv get -field=key secret/app/api-key); echo "${#K1} characters"
    ```

    Type `yes`. Vault holds a 32-character key. Run `terraform plan`: `No changes`. A new random value is generated on every run, but Terraform only sends a write-only value when its version changes.

11. Rotate the key by changing the version, and save the plan first so you can inspect it:

    ```bash
    terraform plan -var api_key_version=2 -out=tfplan
    terraform apply tfplan
    K2=$(vault kv get -field=key secret/app/api-key)
    [ "$K1" != "$K2" ] && echo "rotated"
    grep -c "$K2" terraform.tfstate
    terraform show -json tfplan | grep -c "$K2"
    vault kv metadata get secret/app/api-key | grep current_version
    ```

    The plan shows `~ data_json_wo_version = 1 -> 2`. After the apply, the script prints `rotated`, both `grep -c` counts are `0` (the new key is in neither the state nor the saved plan), and Vault's `current_version` is `2`.

## 5. Clean up and commit

12. Destroy (type `yes`), remove the plan file and Vault, and commit:

    ```bash
    terraform destroy
    rm -f tfplan
    docker rm -f vault-dev
    unset VAULT_ADDR VAULT_TOKEN K1 K2
    cd /workspaces/tf-lab && git add 09-secrets && git commit -m "Lab 9: secrets with Vault" && git push
    ```

    Destroy marks the latest versions of the two secrets Terraform wrote (`app/db` and `app/api-key`) as deleted. Removing the dev container deletes everything else, because the dev server keeps nothing on disk.

## Check your work

- With the data source, `grep -c` found the password in `terraform.tfstate`.
- With the ephemeral resource and the write-only argument, the count was `0`, and `secret/app/db` held the password.
- After rotation, the new key was in Vault (`current_version 2`) and in neither the state nor the saved plan.

## Clean up

- Destroyed, and the Vault container removed, in the last step.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
