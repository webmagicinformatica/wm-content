# Lab: Enable KV v2 for octo-app with the CLI, UI and API

**Goal:** Give octo-app its own KV version 2 secrets engine at `octo/`, add a KV version 1 engine at `legacy/` from the UI, and create and remove a third engine with the HTTP API. You will see all three ways to manage a mount and finish with exactly the mounts the next labs need.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, using the Vault dev server in Docker, the `vault` CLI, the UI and `curl`. About 12 minutes. No cloud account and no cost.

**Before you start:**

- Continue with the dev server `vault-lab` from the earlier labs. The `vault` CLI, `curl` and `jq` are installed.
- In your terminal, point the CLI at the dev server:
  ```bash
  export VAULT_ADDR=http://127.0.0.1:8200
  export VAULT_TOKEN=root
  vault status
  ```
  `vault status` should show `Sealed` as `false`. If the container is not running, start it again with the command from "Lab: Start a Vault dev server in Docker and talk to it three ways". A restarted dev server starts empty, which is fine for this lab.

## Enable `octo/` with the CLI

1. Look at the mounts you have now:
   ```bash
   vault secrets list
   ```
   You should see `cubbyhole/`, `identity/`, `secret/` and `sys/`. Vault 2.x also lists an `agent-registry/` mount; leave it alone.
2. Enable a KV version 2 engine at `octo/` with a description:
   ```bash
   vault secrets enable -path=octo -description="octo-app secrets" kv-v2
   ```
   Vault answers with a success message that names the path `octo/`.
3. Run `vault secrets list` again. `octo/` now appears with the type `kv` and your description.

## Enable `legacy/` from the UI

4. Open http://127.0.0.1:8200/ui in your browser (in a Codespace, open the forwarded port 8200 from the **Ports** tab).
5. On the sign-in page, set **Method** to **Token**, type `root` in **Token** and choose **Sign in**.
6. In the left sidebar, choose **Secrets** > **Secrets engines**, then **Enable new engine**. (In Vault 1.19 the sidebar item is **Secrets Engines**.)
7. Under the generic engines, choose **KV**, then **Next**.
8. Fill in the form:
   - **Path**: `legacy`
   - Choose **View additional settings** (**Method Options** in Vault 1.19) and set **Version** to `1`.
   - **Description**, in the same settings: `Old-style KV store`
9. Choose **Enable engine**. The UI opens the new, empty `legacy/` engine.

Field names can differ slightly between Vault versions. If you cannot find the version setting, disable the engine you just made and use the CLI instead:

```bash
vault secrets enable -path=legacy -version=1 -description="Old-style KV store" kv
```

## Enable `api-test/` with curl and list every mount

10. Enable a third engine, a KV version 2 store, by calling the API directly:
    ```bash
    curl --header "X-Vault-Token: $VAULT_TOKEN" --request POST \
      --data '{"type":"kv","description":"API test","options":{"version":"2"}}' \
      $VAULT_ADDR/v1/sys/mounts/api-test
    ```
    A successful call prints nothing: Vault returns HTTP status 204 with an empty body. To see the status, add `--write-out '%{http_code}\n'` to the command.
11. List the mounts through the API:
    ```bash
    curl -s --header "X-Vault-Token: $VAULT_TOKEN" $VAULT_ADDR/v1/sys/mounts | jq '.data | keys'
    ```
    The list includes `api-test/`, `legacy/` and `octo/` with the default mounts.
12. List them with the CLI in detail:
    ```bash
    vault secrets list -detailed
    ```
    The table is wide. Find the **Options** column: `octo/` and `api-test/` show `map[version:2]`. `legacy/` shows `map[version:1]`, or an empty map if no version was set, which also means version 1. The **Description** column shows the descriptions you typed.

## Disable `api-test/` with curl

13. Remove the test engine:
    ```bash
    curl --header "X-Vault-Token: $VAULT_TOKEN" --request DELETE \
      $VAULT_ADDR/v1/sys/mounts/api-test
    ```
    Again, success prints nothing (HTTP 204). Disabling an engine deletes everything stored in it, with no undo. That is fine here, because `api-test/` is empty.
14. Confirm it is gone:
    ```bash
    vault secrets list
    ```

## Check your work

- `vault secrets list` shows `octo/` and `legacy/`, and no `api-test/`.
- In `vault secrets list -detailed`, `octo/` is kv version 2 (`map[version:2]`) and `legacy/` is kv version 1.
- In the UI, **Secrets engines** shows `octo/` and `legacy/` next to `secret/` and `cubbyhole/`.

## Clean up

Keep `octo/` and `legacy/`: the next lab writes secrets into both. `api-test/` is already removed. Keep the `vault-lab` container running. If you stop for the day, remember that a dev server loses everything when the container is removed or restarted; you would then re-run steps 2 and 8 (or its CLI fallback) of this lab.
