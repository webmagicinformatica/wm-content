# Lab: Enable userpass and log in with the CLI, UI and API

**Goal:** Enable the userpass auth method on your dev server, create the user `asha`, and log in as her three ways: with the CLI, in the web UI and with curl against the HTTP API. You will also find the accessor of the new mount, which a later lab uses.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with Docker, the `vault` CLI, `curl` and `jq`. About 12 minutes. It costs nothing.

**Before you start:**

- Continue with the dev server `vault-lab` from the lab where you started Vault in Docker. The CLI is already installed.
- If you restarted or removed the dev server, start it again with the same `docker run` command from that lab. It starts empty, which is fine here.
- In your terminal, point the CLI at the dev server as root:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
vault status
```

`vault status` shows `Sealed` as `false` and `Storage Type` as `inmem`.

## Enable userpass and create asha

1. Enable the userpass auth method at its default path:

   ```bash
   vault auth enable userpass
   ```

   You see `Success! Enabled userpass auth method at: userpass/`.

2. Create the user `asha` with the password `training123` (a lab-only value; never reuse it) and the `default` policy:

   ```bash
   vault write auth/userpass/users/asha password=training123 token_policies=default
   ```

   You see `Success! Data written to: auth/userpass/users/asha`.

## Log in with the CLI

3. Log in as asha without saving her token over your root token. `-no-store` keeps the token helper file untouched:

   ```bash
   vault login -no-store -method=userpass username=asha
   ```

   Type `training123` at the `Password (will be hidden):` prompt. The output starts with a note that the token was not stored, then a table with `token` (starting with `hvs.`), `token_accessor`, `token_duration` of `768h` (the dev server's default of 32 days), and `token_policies` and `policies` both `["default"]`. The table's heading text may still say the token is stored in the token helper; with `-no-store` it isn't.

4. Capture a token in a variable and look it up. `-token-only` prints only the token and doesn't store it:

   ```bash
   ASHA_TOKEN=$(vault login -token-only -method=userpass username=asha password=training123)
   VAULT_TOKEN=$ASHA_TOKEN vault token lookup
   ```

   In the lookup, find `display_name` (`userpass-asha`), `path` (`auth/userpass/login/asha`), `policies` (`[default]`), `type` (`service`) and `entity_id`. The entity was created automatically at asha's first login.

## Sign in to the UI as asha

5. Open `http://127.0.0.1:8200/ui` in your browser. In a Codespace, open the forwarded port 8200 from the **Ports** tab and add `/ui` to the address.
6. If you are signed in as root from the first lab, sign out from the user menu at the top right.
7. On the sign-in page, set **Method** to **Userpass** (called **Username** in Vault 1.19, the exam's version). Enter **Username:** `asha` and **Password:** `training123`, then choose **Sign in**.
8. Look around. With only the `default` policy, asha can see her own token details and her cubbyhole, but the secrets engines list is empty or shows nothing she can open, and `secret/octo-app/hello` is not readable. This is deny by default at work.
9. Sign out again.

Menu and field names can differ slightly between Vault versions. If you don't see **Userpass** or **Username**, look for the userpass method in the method list, or check the current documentation.

## Log in with the API

10. Send the password to the login endpoint. The login call itself needs no token:

    ```bash
    curl --silent --request POST \
      --data '{"password": "training123"}' \
      $VAULT_ADDR/v1/auth/userpass/login/asha | jq '.auth | {client_token, policies, lease_duration}'
    ```

    You get a JSON object with `client_token` (an `hvs.` token), `policies` (`["default"]`) and `lease_duration` (`2764800`, which is 768 hours in seconds). The login response has no `.data`; everything is under `.auth`.

11. Pull out only the token and policies:

    ```bash
    curl --silent --request POST --data '{"password": "training123"}' \
      $VAULT_ADDR/v1/auth/userpass/login/asha | jq -r '.auth.client_token, .auth.policies[]'
    ```

    Two lines: the token, then `default`.

## List auth methods and note the accessor

12. List the enabled auth methods:

    ```bash
    vault auth list
    ```

    You see two rows: `token/` (type `token`) and `userpass/` (type `userpass`), each with an accessor such as `auth_userpass_1a2b3c4d`. Your values will differ.

13. Print only the userpass accessor:

    ```bash
    vault auth list -format=json | jq -r '."userpass/".accessor'
    ```

    Note it down. When you link two logins to one entity, an entity alias names this mount by its accessor.

## Check your work

- asha logged in with the CLI, the UI and curl, and each time got a token with the `default` policy.
- `vault auth list` shows `token/` and `userpass/`.

## Clean up

- Keep the userpass method and the user `asha`: the next labs use them.
- Clear the variable that holds asha's token: `unset ASHA_TOKEN`.
- Make sure your shell still uses root for the next lab: `export VAULT_TOKEN=root`.
- Asha's tokens expire on their own; there is nothing else to remove.
