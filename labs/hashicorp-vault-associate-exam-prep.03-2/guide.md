# Lab: Give octo-app an AppRole login

**Goal:** Give the sample app `octo-app` its own machine login. You will enable AppRole, create the role `octo-app`, log in with a role ID and a secret ID, see a single-use secret ID refused the second time, and deliver a secret ID inside a response-wrapping token.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with Docker, the `vault` CLI and `jq`. About 12 minutes. It costs nothing.

**Before you start:**

- Continue with the dev server `vault-lab` and the userpass setup from the userpass lab. This lab doesn't need the userpass user, so if you restarted the dev server, just start it again with the same `docker run` command.
- Set the CLI to use the dev server as root, and make sure the lab folder exists:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
mkdir -p ~/vault-lab
```

## Enable AppRole and create the role

1. Enable the AppRole auth method:

   ```bash
   vault auth enable approle
   ```

   You see `Success! Enabled approle auth method at: approle/`.

2. Create the role `octo-app`. Its tokens live 20 minutes and at most 1 hour; each secret ID is valid for 10 minutes and for one login:

   ```bash
   vault write auth/approle/role/octo-app \
       token_ttl=20m token_max_ttl=1h \
       secret_id_ttl=10m secret_id_num_uses=1
   ```

3. Read the role back:

   ```bash
   vault read auth/approle/role/octo-app
   ```

   Find `token_ttl` `20m`, `token_max_ttl` `1h`, `secret_id_ttl` `10m`, `secret_id_num_uses` `1` and `token_policies` empty (`[]`). You attach the `octo-app` policy when you write it in the policies lab.

## Save the role ID and a secret ID

4. Read the role ID and save it to a file. Later labs, including the Vault Agent lab, read it from here:

   ```bash
   vault read -field=role_id auth/approle/role/octo-app/role-id > ~/vault-lab/role-id
   cat ~/vault-lab/role-id
   ```

   You see one UUID-style value. It doesn't change unless you change it on the role.

5. Generate a secret ID and save it to its own file. `-f` sends the write with no data:

   ```bash
   vault write -f -field=secret_id auth/approle/role/octo-app/secret-id > ~/vault-lab/secret-id
   ```

   Run it again and you would get a different value: every write creates a new secret ID. You have 10 minutes to use this one.

## Log in as octo-app

6. Log in with both values and keep the token in a variable. `-field=token` prints only the token:

   ```bash
   OCTO_TOKEN=$(vault write -field=token auth/approle/login \
       role_id="$(cat ~/vault-lab/role-id)" \
       secret_id="$(cat ~/vault-lab/secret-id)")
   echo "$OCTO_TOKEN"
   ```

   You see one token starting with `hvs.`. (Without `-field`, the output is a table with `token_duration` `20m`, `token_policies` `["default"]` and `token_meta_role_name` `octo-app`.)

7. Look up the token:

   ```bash
   VAULT_TOKEN=$OCTO_TOKEN vault token lookup
   ```

   Find `creation_ttl` `20m`, `ttl` just under `20m`, `path` `auth/approle/login`, `display_name` `approle` and `policies` `[default]`. The role gave the token only the `default` policy, because no other policy is attached yet.

## Try the same secret ID again

8. Run exactly the same login a second time:

   ```bash
   vault write auth/approle/login \
       role_id="$(cat ~/vault-lab/role-id)" \
       secret_id="$(cat ~/vault-lab/secret-id)"
   ```

   It fails with `Code: 400` and the error `invalid role or secret ID`. The secret ID was used up by the first login, because the role sets `secret_id_num_uses=1`. Vault doesn't say which value was wrong, which is all an attacker would learn too.

## Deliver a wrapped secret ID

9. Act as a trusted orchestrator: ask for a secret ID wrapped in a response-wrapping token that lives 60 seconds, and save only the wrapping token:

   ```bash
   vault write -wrap-ttl=60s -f -field=wrapping_token auth/approle/role/octo-app/secret-id > ~/vault-lab/secret-id-wrapped
   ```

   Without `-field`, the output would show `wrapping_token`, `wrapping_token_ttl` `1m` and `wrapping_token_creation_path` `auth/approle/role/octo-app/secret-id`, but no secret ID.

10. Act as the app: unwrap it within 60 seconds to get the real secret ID:

    ```bash
    vault unwrap -field=secret_id "$(cat ~/vault-lab/secret-id-wrapped)" > ~/vault-lab/secret-id-2
    ```

    If you are too slow, the wrapping token has expired; repeat step 9.

11. Log in with the unwrapped secret ID, keeping only the token:

    ```bash
    OCTO_TOKEN=$(vault write -field=token auth/approle/login \
        role_id="$(cat ~/vault-lab/role-id)" \
        secret_id="$(cat ~/vault-lab/secret-id-2)")
    VAULT_TOKEN=$OCTO_TOKEN vault token lookup -format=json | jq '.data | {path, policies, ttl}'
    ```

    You see `path` `auth/approle/login`, `policies` `["default"]` and a `ttl` close to `1200` seconds.

12. Try to unwrap the same wrapping token a second time:

    ```bash
    vault unwrap "$(cat ~/vault-lab/secret-id-wrapped)"
    ```

    It fails with `wrapping token is not valid or does not exist`. A wrapping token works once; if the app ever sees this on its first try, someone else unwrapped it.

You can also look at the method in the UI: go to **Access control > Authentication methods** (**Access > Authentication Methods** in Vault 1.19) and open `approle/`. The UI shows the mount and its settings, with a note that roles are managed with the CLI or API; check the current documentation if your version differs.

## Check your work

- The logins in steps 6 and 11 returned tokens for the `octo-app` role.
- The second login with the same secret ID in step 8 was refused.
- `~/vault-lab/role-id` holds the role ID.

## Clean up

- Keep the AppRole method and the `octo-app` role: the policies lab and the Vault Agent lab use them.
- Keep `~/vault-lab/role-id`.
- Delete the secret ID files, which held credentials:

  ```bash
  rm ~/vault-lab/secret-id*
  unset OCTO_TOKEN
  ```

- The app tokens expire on their own within an hour.
