# Lab: Create service and batch tokens and read the lookup

**Goal:** Create a service token and a batch token with the same policy and TTL, compare them in `vault token lookup`, prove what a batch token can't do, and watch a use-limited token stop working after two requests.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, using the Vault dev server in Docker from the earlier labs. Time: about 12 minutes. Cost: nothing. Tokens have almost no UI in Vault, so this lab is mostly CLI, with one UI check.

**Before you start:**

- The dev server container `vault-lab` is running, and the `vault` CLI and `jq` are installed.
- In your terminal, point the CLI at the dev server as root:

  ```bash
  export VAULT_ADDR=http://127.0.0.1:8200
  export VAULT_TOKEN=root
  vault policy read octo-app
  vault kv get -mount=secret octo-app/hello
  ```

  You should see the policy with `read` on `secret/data/octo-app/*`, and the secret with `greeting` = `namaste`.
- If you restarted the dev server, everything in it is gone. Re-create the secret and the policy (the same ones as in "Lab: Start a Vault dev server in Docker and talk to it three ways" and "Lab: Write a least-privilege policy for octo-app"):

  ```bash
  vault kv put -mount=secret octo-app/hello greeting=namaste
  vault policy write octo-app - <<'EOF'
  path "secret/data/octo-app/*" {
    capabilities = ["read"]
  }
  EOF
  ```

## Create a service token and a batch token

1. Write a small policy that lets a token create other tokens. You need it to show that a batch token can't create children even when a policy allows it:

   ```bash
   vault policy write token-maker - <<'EOF'
   path "auth/token/create" {
     capabilities = ["create", "update"]
   }
   EOF
   ```

   Expected: `Success! Uploaded policy: token-maker`.

2. Create a service token with the `octo-app` policy and a 30 minute TTL, and keep it in a shell variable:

   ```bash
   SVC=$(vault token create -policy=octo-app -policy=token-maker -ttl=30m -field=token)
   ```

3. Create a batch token with the same policies and TTL:

   ```bash
   BATCH=$(vault token create -type=batch -policy=octo-app -policy=token-maker -ttl=30m -field=token)
   ```

   Both commands print nothing, because the token goes into the variable. These are lab-only tokens on a throwaway dev server; never paste real tokens into a shared terminal or a chat.

## Compare the two lookups

4. Look at the prefixes:

   ```bash
   echo "${SVC:0:4} ${BATCH:0:4}"
   ```

   Expected: `hvs. hvb.`: service, then batch. The batch token is also much longer, because everything about it is encrypted inside it.

5. Look up both tokens as root:

   ```bash
   vault token lookup "$SVC"
   vault token lookup "$BATCH"
   ```

   Compare these fields:

   | Field | Service token | Batch token |
   |---|---|---|
   | `type` | `service` | `batch` |
   | `renewable` | `true` | `false` |
   | `accessor` | a value | empty (shown as `n/a`) |
   | `ttl` | just under 30m | just under 30m |
   | `policies` | `[default octo-app token-maker]` | the same |

6. UI check: open http://127.0.0.1:8200/ui, sign in with **Method: Token** and **Token: `root`**, and choose **Access control**, then **ACL policies** (in Vault 1.19, the exam's version, choose **Policies**). Confirm that `octo-app` and `token-maker` are listed.

## Test what a batch token can't do

7. Read the secret with the batch token:

   ```bash
   VAULT_TOKEN=$BATCH vault kv get -mount=secret octo-app/hello
   ```

   Expected: `greeting` = `namaste`. A batch token works normally for reading.

8. Try to renew it:

   ```bash
   VAULT_TOKEN=$BATCH vault token renew
   ```

   Expected: an error saying that batch tokens cannot be renewed. For contrast, run `VAULT_TOKEN=$SVC vault token renew` and see the service token renewed, with `token_renewable` `true`.

9. Try to create a child token with the batch token:

   ```bash
   VAULT_TOKEN=$BATCH vault token create -policy=octo-app -ttl=5m
   ```

   Expected: an error saying that batch tokens cannot create more tokens (the exact wording can differ between versions). The `token-maker` policy allows the path, so the refusal comes from the token type, not from a policy. Run the same command with `VAULT_TOKEN=$SVC` and it succeeds; revoke that extra token with `vault token revoke <token>` using the `token` value it printed.

## Watch a use limit run out

10. Create a service token that may make only two requests:

    ```bash
    LIM=$(vault token create -policy=octo-app -use-limit=2 -ttl=10m -field=token)
    vault token lookup "$LIM" | grep num_uses
    ```

    Expected: `num_uses    2`. The lookup runs as root, so it doesn't spend one of the token's uses.

11. Use it twice. `vault read` on the API path makes exactly one request per command:

    ```bash
    VAULT_TOKEN=$LIM vault read secret/data/octo-app/hello
    VAULT_TOKEN=$LIM vault read secret/data/octo-app/hello
    ```

    Both succeed and show `greeting` inside the `data` field.

12. Try a third time:

    ```bash
    VAULT_TOKEN=$LIM vault read secret/data/octo-app/hello
    ```

    Expected: a `permission denied` error (code 403). Vault revoked the token after its last use. `vault token lookup "$LIM"` now fails too, because the token no longer exists.

## Check your work

You are done when:

- `vault token lookup` showed `type batch`, `renewable false` and no accessor for the batch token, and `type service` with an accessor for the service token.
- The batch token read `secret/octo-app/hello` but could not be renewed or create a child token.
- The use-limited token worked twice and failed on the third request.

## Clean up

Revoke the service token you created (the use-limited token is already revoked):

```bash
vault token revoke "$SVC"
```

Expected: `Success! Revoked token (if it existed)`. The batch token can't be revoked by hand; it expires on its own after 30 minutes. Keep the `vault-lab` container, the `octo-app` policy and the `token-maker` policy: the next token labs use them.
