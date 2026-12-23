# Lab: Hand over a secret with response wrapping

**Goal:** Hand octo-app's configuration to Asha without the values ever passing through your terminal output. You will wrap a read of `octo/app/config`, look up the wrapping token, let Asha unwrap it once, see a second unwrap fail, and prove that a cubbyhole is private to its own token.

**Where and cost:** Your own computer or a free GitHub Codespace, using the Vault dev server `vault-lab` in Docker, the `vault` CLI, the UI and `curl`. About 10 minutes. No cost.

**Before you start:**

- Continue on the dev server from the previous lab, with the secret `octo/app/config` and the userpass user `asha`.
- Set the CLI variables:
  ```bash
  export VAULT_ADDR=http://127.0.0.1:8200
  export VAULT_TOKEN=root
  ```
- If you restarted the dev server, re-create the user from "Lab: Enable userpass and log in with the CLI, UI and API", and the mount and secret from "Lab: Version, patch, delete and undelete a secret":
  ```bash
  vault auth enable userpass
  vault write auth/userpass/users/asha password=training123 token_policies=default
  vault secrets enable -path=octo kv-v2
  vault kv put -mount=octo app/config db_user=octo_app api_url=https://api.example.com
  ```

The password `training123` is a lab-only value.

## Wrap a read

1. As root, read the secret with a two-minute wrapping TTL and keep only the wrapping token in a shell variable:
   ```bash
   WRAP=$(vault kv get -wrap-ttl=120s -format=json -mount=octo app/config | jq -r '.wrap_info.token')
   echo "$WRAP"
   ```
   You see one token that starts with `hvs.`. In the JSON, the response holds only `wrap_info`; nothing in it is a secret value.
2. To see the whole wrapped answer as a table, wrap a second read without `-format=json`:
   ```bash
   vault kv get -wrap-ttl=120s -mount=octo app/config
   ```
   The table has only `wrapping_token`, `wrapping_accessor`, `wrapping_token_ttl` (2m), `wrapping_token_creation_time` and `wrapping_token_creation_path`. There is no `db_user` or `api_url`. You won't use this second token; it expires on its own.

You have two minutes from step 1 to finish step 5. If the time runs out, repeat step 1.

## Look up the wrapping token

3. Look it up without using it:
   ```bash
   vault write sys/wrapping/lookup token="$WRAP"
   ```
   The output shows `creation_path` as `octo/data/app/config`, plus `creation_time` and `creation_ttl` (`2m`). The creation path tells the receiver the token really holds the octo-app config.

   UI alternative: sign in at http://127.0.0.1:8200/ui with the token `root`, open **Operational tools** in the sidebar (**Tools** in Vault 1.19), choose **Lookup**, paste the token and choose **Lookup token**. Labels can differ slightly between Vault versions.

## Unwrap it as Asha

4. Log in as Asha in a way that doesn't replace your root session, and keep her token in a variable:
   ```bash
   ASHA_TOKEN=$(vault login -method=userpass -token-only username=asha password=training123)
   ```
   `-token-only` prints just the token and doesn't store it.
5. Unwrap with Asha's token:
   ```bash
   VAULT_TOKEN=$ASHA_TOKEN vault unwrap "$WRAP"
   ```
   The output shows the original response: a `data` map with `db_user` and `api_url`, and a `metadata` map with the version. Asha could unwrap it even though her policies don't allow reading `octo/` directly: the response was already inside the wrapping token.

## Try a second unwrap

6. Run exactly the same command again:
   ```bash
   VAULT_TOKEN=$ASHA_TOKEN vault unwrap "$WRAP"
   ```
   It fails with an error saying the wrapping token is not valid or does not exist. A wrapping token works once. If this happened on your first try, someone else would have unwrapped it before you, and you would treat it as a security incident.

## Prove the cubbyhole is private

7. Write a note into Asha's own cubbyhole and read it back with her token:
   ```bash
   VAULT_TOKEN=$ASHA_TOKEN vault write cubbyhole/note text="lab-only note from asha"
   VAULT_TOKEN=$ASHA_TOKEN vault read cubbyhole/note
   ```
   The read shows the `text` field.
8. Now try with the root token:
   ```bash
   vault read cubbyhole/note
   ```
   Vault reports that no value was found at `cubbyhole/note`. Root reads its own cubbyhole, not Asha's, and there is no path that reaches another token's cubbyhole.

## Check your work

- The first unwrap in step 5 returned `db_user` and `api_url`.
- The second unwrap in step 6 failed.
- Asha's token reads `cubbyhole/note`; the root token gets no value at the same path.

## Clean up

Nothing to clean up: wrapping tokens expire, and the cubbyhole goes with its token, so Asha's note disappears when her token expires. You can also revoke her token now with `vault token revoke "$ASHA_TOKEN"`. Keep `octo/app/config`, the user `asha` and the `vault-lab` container for the next labs.
