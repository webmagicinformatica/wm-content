# Lab: Write a least-privilege policy for octo-app

**Goal:** Give octo-app a policy that lets it read its own secrets under `secret/data/octo-app/` and nothing else, attach it to the AppRole role `octo-app`, and prove that writes and every other path are denied.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) with Docker, or a free GitHub Codespace. It uses the Vault dev server `vault-lab` from the earlier labs. About 12 minutes. No cloud account and no cost.

**Before you start:**

- Continue with the dev server `vault-lab` from the earlier labs. It should still hold `secret/octo-app/hello`, the userpass user `asha` and the AppRole role `octo-app`, with its role ID in `~/vault-lab/role-id`.
- If you restarted the dev server, everything in it is gone: re-run the commands from "Lab: Start a Vault dev server in Docker and talk to it three ways" (the `hello` secret) and "Lab: Give octo-app an AppRole login" (AppRole, the role and the role ID file) first.
- The `vault` CLI is installed. In your terminal, point it at the dev server as root:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
cd ~/vault-lab
vault status
```

`vault status` should show `Sealed` as `false`.

## Write and upload the policy

1. Create the policy file. It allows only `read`, only under `secret/data/octo-app/`. The `data/` part is needed because KV version 2 keeps values under that API path, even though `vault kv` hides it.

```bash
cat > ~/vault-lab/octo-app.hcl <<'EOF'
# octo-app may read its own secrets and nothing else
path "secret/data/octo-app/*" {
    capabilities = ["read"]
}
EOF
```

2. Format the file. `vault policy fmt` checks the syntax and rewrites the file in the standard layout:

```bash
vault policy fmt ~/vault-lab/octo-app.hcl
cat ~/vault-lab/octo-app.hcl
```

You should see a short success message, and the file now uses two-space indentation.

3. Upload it as the policy `octo-app` and read it back:

```bash
vault policy write octo-app ~/vault-lab/octo-app.hcl
vault policy read octo-app
```

The first command reports that the policy `octo-app` was uploaded. The second prints the same rules.

## Attach it to the AppRole role

4. Add the policy to the role. Fields you don't name keep their values, so the TTL settings from the AppRole lab stay as they were:

```bash
vault write auth/approle/role/octo-app token_policies=octo-app
vault read auth/approle/role/octo-app
```

In the output, `token_policies` shows `[octo-app]`, and `token_ttl` (20m) and `secret_id_num_uses` (1) are unchanged.

## Log in as octo-app

5. Secret IDs from the AppRole lab were single-use and short-lived, so generate a new one, then log in. Keep the root token in `VAULT_TOKEN` and put the app's token in its own variable:

```bash
vault write -f -field=secret_id auth/approle/role/octo-app/secret-id > ~/vault-lab/secret-id
APP_TOKEN=$(vault write -field=token auth/approle/login \
  role_id="$(cat ~/vault-lab/role-id)" \
  secret_id="$(cat ~/vault-lab/secret-id)")
VAULT_TOKEN=$APP_TOKEN vault token lookup
```

In the lookup, `policies` shows `[default octo-app]`. The `default` policy is added automatically.

6. Read the secret as octo-app:

```bash
VAULT_TOKEN=$APP_TOKEN vault kv get -mount=secret octo-app/hello
```

It works: you see `greeting` with the value `namaste`.

## Prove what is denied

7. Try to write to the same secret:

```bash
VAULT_TOKEN=$APP_TOKEN vault kv put -mount=secret octo-app/hello greeting=hello
```

It fails with an error that shows `Code: 403` and `permission denied`. The policy grants `read` only, not `update`.

8. Try to read a path outside octo-app's folder. It doesn't matter that this secret doesn't exist: Vault checks the policy first.

```bash
VAULT_TOKEN=$APP_TOKEN vault kv get -mount=secret billing/db
curl --silent --header "X-Vault-Token: $APP_TOKEN" \
  http://127.0.0.1:8200/v1/secret/data/billing/db | jq
```

The CLI shows `Code: 403` and `permission denied`, with the URL `.../v1/secret/data/billing/db`. The curl response is JSON with `"errors"` containing `"permission denied"`.

9. Ask Vault directly what the token may do on each path:

```bash
vault token capabilities "$APP_TOKEN" secret/data/octo-app/hello
vault token capabilities "$APP_TOKEN" secret/data/billing/db
```

The first prints `read`; the second prints `deny`.

## Look at the policy in the UI

10. Open http://127.0.0.1:8200/ui in your browser. Sign in with **Method: Token** and **Token: `root`**.
11. In the left menu, choose **Access control**, then **ACL policies** (in Vault 1.19, the exam's version, choose **Policies**). The list includes `default`, `octo-app` and `root` (Vault 2.x also shows a built-in `default-ceiling` policy).
12. Choose **octo-app**. The page shows the same HCL you uploaded. Don't change it. (Menu labels can differ slightly between Vault versions.)

## Check your work

You are done when:

- `VAULT_TOKEN=$APP_TOKEN vault kv get -mount=secret octo-app/hello` returns `greeting=namaste`.
- The write to `octo-app/hello` and the read of `billing/db` both fail with `403 permission denied`.
- `vault token capabilities` prints `read` for `secret/data/octo-app/hello` and `deny` for `secret/data/billing/db`.

## Clean up

Keep the `octo-app` policy and the AppRole role: later labs use them. Revoke the app token, remove the used secret ID file and clear the variable:

```bash
vault token revoke "$APP_TOKEN"
rm ~/vault-lab/secret-id
unset APP_TOKEN
```

Keep `~/vault-lab/role-id` and `~/vault-lab/octo-app.hcl`. Leave `VAULT_TOKEN=root` set for the next lab.
