# Lab: Run Vault Agent with AppRole auto-auth and a template

**Goal:** run Vault Agent on your computer so that it logs in to Vault as `octo-app` with AppRole, writes its token to a sink file, and renders the secret `octo/app/config` into a `config.env` file that updates when the secret changes.

**Where and cost:** your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with the Vault dev server `vault-lab` in Docker. About 15 minutes. No cloud account, no cost.

**Before you start**

- The dev server `vault-lab` is running, and the `vault` CLI and `jq` are installed.
- You have the AppRole role `octo-app`, the `octo-app` policy and the KV v2 secret `octo/app/config` with the fields `db_user` and `api_url` from earlier labs. If you restarted the dev server, first re-run the AppRole commands from "Lab: Give octo-app an AppRole login", the policy commands from "Lab: Write a least-privilege policy for octo-app", and the `octo/` commands from "Lab: Enable KV v2 for octo-app with the CLI, UI and API".
- In your first terminal:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
```

## Let octo-app read its config

1. Create the agent folder:

   ```bash
   mkdir -p ~/vault-lab/agent && cd ~/vault-lab/agent
   ```

2. Update the `octo-app` policy so it can also read the KV v2 secrets under `octo/app/`. The API path has `data/` in it:

   ```bash
   vault policy write octo-app - <<'EOF'
   path "secret/data/octo-app/*" {
     capabilities = ["read"]
   }

   path "octo/data/app/*" {
     capabilities = ["read"]
   }
   EOF
   ```

   Vault replies `Success! Uploaded policy: octo-app`.

3. Check that the role still uses the policy:

   ```bash
   vault read -field=token_policies auth/approle/role/octo-app
   ```

   The output lists `octo-app`.

4. Write the role ID and a new secret ID to files:

   ```bash
   vault read -field=role_id auth/approle/role/octo-app/role-id > ~/vault-lab/agent/role-id
   vault write -f -field=secret_id auth/approle/role/octo-app/secret-id > ~/vault-lab/agent/secret-id
   chmod 600 ~/vault-lab/agent/role-id ~/vault-lab/agent/secret-id
   ```

   Each file holds one value. The role issues single-use secret IDs that expire after 10 minutes, so start the agent soon. If it expires, run the second command again.

## Write the agent configuration

5. Create `agent.hcl`. The outer heredoc is unquoted so the shell fills in your home folder; the template is written inline in `contents`:

   ```bash
   cat > ~/vault-lab/agent/agent.hcl <<EOF
   vault {
     address = "http://127.0.0.1:8200"
   }

   auto_auth {
     method "approle" {
       mount_path = "auth/approle"
       config = {
         role_id_file_path                   = "$HOME/vault-lab/agent/role-id"
         secret_id_file_path                 = "$HOME/vault-lab/agent/secret-id"
         remove_secret_id_file_after_reading = false
       }
     }

     sink "file" {
       config = {
         path = "$HOME/vault-lab/agent/token"
       }
     }
   }

   template_config {
     static_secret_render_interval = "10s"
   }

   template {
     destination = "$HOME/vault-lab/agent/config.env"
     contents    = <<EOT
   {{ with secret "octo/data/app/config" }}DB_USER={{ .Data.data.db_user }}
   API_URL={{ .Data.data.api_url }}{{ end }}
   EOT
   }
   EOF
   ```

   `remove_secret_id_file_after_reading = false` keeps the secret ID file (by default the agent deletes it). The KV v2 values are under `.Data.data`. The 10-second render interval is for the lab only; the default is five minutes.

6. Check that the paths were filled in:

   ```bash
   grep path ~/vault-lab/agent/agent.hcl
   ```

   You see full paths that start with your home folder, not `$HOME`.

## Run the agent

7. Open a **second terminal** and start the agent. It doesn't need `VAULT_TOKEN`:

   ```bash
   cd ~/vault-lab/agent && vault agent -config=agent.hcl
   ```

   The agent stays in the foreground. Its log says that authentication succeeded, that the token was written to the file sink, and that the template was rendered to `config.env`.

8. Back in the first terminal, look at the token and its policies:

   ```bash
   cat ~/vault-lab/agent/token; echo
   VAULT_TOKEN=$(cat ~/vault-lab/agent/token) vault token lookup -format=json | jq '.data.policies'
   ```

   The token starts with `hvs.`, and the policies are `default` and `octo-app`.

9. Read the rendered file:

   ```bash
   cat ~/vault-lab/agent/config.env
   ```

   You see two lines, `DB_USER=` and `API_URL=`, with the current values of `octo/app/config`.

## Change the secret and watch the file

10. Write a new version of the secret (lab-only values):

    ```bash
    vault kv put -mount=octo app/config db_user=octo_v2 api_url=https://api.example.com/v2
    ```

    Or in the UI: open http://127.0.0.1:8200/ui, sign in with **Method: Token** and **Token: `root`**, go to **Secrets** > **Secrets engines** (**Secrets Engines** in Vault 1.19), then **octo > app > config**, open the **Secret** tab, choose **Create new version**, change both values and select **Save**.

11. Wait about 10 seconds, then read the file again:

    ```bash
    cat ~/vault-lab/agent/config.env
    ```

    The file now shows the new `DB_USER` and `API_URL` values. The agent log in the second terminal shows another render.

12. Stop the agent in the second terminal with **Ctrl+C**.

## Check your work

- `config.env` holds the current values of `octo/app/config`.
- It changed after you updated the secret, without restarting the agent.
- The sink token carries the `octo-app` policy.

The role's tokens have a 1-hour max TTL and the secret ID is single-use, so an agent left running longer than that cannot log in again. In real use you would give the agent a secret ID it can reuse, or use a platform method such as Kubernetes auth.

## Clean up

1. Make sure the agent is stopped (Ctrl+C in the second terminal).
2. Delete the agent folder, because it holds a token and a secret ID:

   ```bash
   rm -rf ~/vault-lab/agent
   ```

3. These labs end here. When you have finished with them, remove the dev server and the network:

   ```bash
   docker rm -f vault-lab
   docker network rm vault-net
   ```

   The dev server keeps everything in memory, so this deletes all the lab data.
