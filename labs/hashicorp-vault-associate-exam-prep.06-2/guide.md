# Lab: Version, patch, delete and undelete a secret

**Goal:** Build a version history for octo-app's configuration at `octo/app/config`, then patch it, soft-delete and restore a version, and destroy one for good. You will also compare KV version 2 with the version 1 store at `legacy/`, and read the secret through the API to find the values in `data.data`.

**Where and cost:** Your own computer or a free GitHub Codespace, using the Vault dev server `vault-lab` in Docker, the `vault` CLI, the UI and `curl`. About 12 minutes. No cost.

**Before you start:**

- Continue on the dev server from the previous lab, with `octo/` (KV version 2) and `legacy/` (KV version 1) enabled.
- Set the CLI variables in your terminal:
  ```bash
  export VAULT_ADDR=http://127.0.0.1:8200
  export VAULT_TOKEN=root
  ```
- If you restarted the dev server, re-create the two mounts first, as in "Lab: Enable KV v2 for octo-app with the CLI, UI and API":
  ```bash
  vault secrets enable -path=octo -description="octo-app secrets" kv-v2
  vault secrets enable -path=legacy -version=1 kv
  ```

All values below are lab-only examples, not real secrets.

## Write three versions and read an old one

1. Write the secret three times, changing a value each time:
   ```bash
   vault kv put -mount=octo app/config db_user=octo_app api_url=http://api.example.com
   vault kv put -mount=octo app/config db_user=octo_app api_url=https://api.example.com
   vault kv put -mount=octo app/config db_user=octo_admin api_url=https://api.example.com
   ```
   Each command prints the secret path `octo/data/app/config` and a metadata table. The `version` goes 1, 2, 3.
2. Read the latest version, then version 1:
   ```bash
   vault kv get -mount=octo app/config
   vault kv get -mount=octo -version=1 app/config
   ```
   The latest shows `db_user` as `octo_admin`. Version 1 still shows `api_url` as `http://api.example.com`.

## Patch one field

3. Change only `db_user` back, keeping `api_url` as it is:
   ```bash
   vault kv patch -mount=octo app/config db_user=octo_app
   ```
   The output shows `version` 4.
4. Read it with `vault kv get -mount=octo app/config`. Both keys are there: `patch` kept `api_url`. (A `put` with only `db_user` would have dropped it from the new version.)

## Soft-delete and undelete the latest version

5. Soft-delete the latest version:
   ```bash
   vault kv delete -mount=octo app/config
   ```
6. Try to read it with `vault kv get -mount=octo app/config`. You see the metadata, with a `deletion_time` filled in, but no data.
7. Read the full history:
   ```bash
   vault kv metadata get -mount=octo app/config
   ```
   Look at `current_version` (4) and the section for each version. Version 4 has a `deletion_time`; the others do not.
8. Bring version 4 back:
   ```bash
   vault kv undelete -mount=octo -versions=4 app/config
   vault kv get -mount=octo app/config
   ```
   The data is back, exactly as before.

## Destroy version 1

9. Destroy the oldest version for good:
   ```bash
   vault kv destroy -mount=octo -versions=1 app/config
   ```
10. Try to undelete it, then check:
    ```bash
    vault kv undelete -mount=octo -versions=1 app/config
    vault kv get -mount=octo -version=1 app/config
    ```
    The undelete command may still report success, but it cannot restore anything: the read returns no data, and `vault kv metadata get -mount=octo app/config` shows `destroyed` as `true` for version 1.
11. In the UI (http://127.0.0.1:8200/ui, token `root`), open **Secrets** > **Secrets engines** (**Secrets Engines** in Vault 1.19), then **octo > app > config**, and choose the **Version History** tab. Version 1 is marked as destroyed and version 4 is the current version. Tab names can differ slightly between Vault versions.

## Compare with KV version 1 and read through the API

12. Write the same kind of secret twice in the version 1 store:
    ```bash
    vault kv put -mount=legacy app/config db_user=octo_app api_url=http://api.example.com
    vault kv put -mount=legacy app/config db_user=octo_app api_url=https://api.example.com
    vault kv get -mount=legacy app/config
    ```
    The read shows only the latest values in a **Data** table. There is no version number and no metadata. Now read the same path with the generic command:
    ```bash
    vault read legacy/app/config
    ```
    This output adds `refresh_interval` (`768h`), which is only a hint about how often to read again, not a lease.
13. Ask for its history:
    ```bash
    vault kv metadata get -mount=legacy app/config
    ```
    Vault returns an error saying metadata is not supported on KV version 1. The first value is gone for good.
14. Read the version 2 secret with curl. Note `data/` in the path:
    ```bash
    curl -s --header "X-Vault-Token: $VAULT_TOKEN" $VAULT_ADDR/v1/octo/data/app/config | jq '.data'
    ```
    The answer has two parts: `data`, holding `db_user` and `api_url`, and `metadata`, showing `version` 4.
15. Take just the values:
    ```bash
    curl -s --header "X-Vault-Token: $VAULT_TOKEN" $VAULT_ADDR/v1/octo/data/app/config | jq '.data.data'
    ```

## Check your work

- `vault kv metadata get -mount=octo app/config` shows version 1 with `destroyed` true, and version 4 as the current version, with no `deletion_time`.
- `vault kv get -mount=octo app/config` returns `db_user=octo_app` and `api_url=https://api.example.com`.
- The curl read returns the values in `data.data`.

## Clean up

Keep both secrets. Later labs, including the transit and Vault Agent labs, read `octo/app/config` and its `db_user` and `api_url` fields. Keep the `vault-lab` container running.
