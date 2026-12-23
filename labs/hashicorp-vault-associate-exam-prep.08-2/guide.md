# Lab: Rotate the key and rewrap the ciphertext

**Goal:** Rotate the `octo-app` transit key twice, see new data encrypted as `vault:v3:` while old `vault:v1:` data still decrypts, rewrap the old ciphertext to the latest version, and then stop version 1 from decrypting with `min_decryption_version`.

**Where and cost:** Your own computer or a free GitHub Codespace, using the Vault dev server `vault-lab` in Docker, the `vault` CLI, the Vault UI and `curl`. Time: about 10 minutes. Cost: nothing.

**Before you start:**
- Continue in the same terminal setup as the lab "Encrypt and decrypt octo-app data with transit". You need the transit engine, the `octo-app` key and the file `~/vault-lab/transit-v1.txt`.
- If you restarted the dev server since then, the key is gone and the saved ciphertext can't be decrypted any more. Re-run steps 1, 2, 5 and 6 of that lab first (enable transit, create the key, encrypt and save the ciphertext).
- Set the environment and load the saved ciphertext:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
OLD_CT=$(cat ~/vault-lab/transit-v1.txt)
echo "$OLD_CT"
```

You should see one line starting with `vault:v1:`. The root token `root` and the test card numbers are lab-only values.

## Rotate the key twice

1. Rotate the key two times. Each rotation adds a new key version:

   ```bash
   vault write -f transit/keys/octo-app/rotate
   vault write -f transit/keys/octo-app/rotate
   ```

   Each command succeeds. Newer Vault versions print the key's details after each rotation.

2. Read only the latest version:

   ```bash
   vault read -field=latest_version transit/keys/octo-app; echo
   ```

   You should see `3`.

3. Read the whole key:

   ```bash
   vault read transit/keys/octo-app
   ```

   `keys` now lists versions 1, 2 and 3, each with its creation time as a Unix timestamp. `min_decryption_version` is still `1`, so every version can decrypt.

4. Check the same field over the API:

   ```bash
   curl -s --header "X-Vault-Token: $VAULT_TOKEN" \
     $VAULT_ADDR/v1/transit/keys/octo-app | jq '.data.latest_version'
   ```

   The reply is `3`.

5. In the UI at http://127.0.0.1:8200/ui (sign in with the **Token** method and `root`), choose **Secrets** > **Secrets engines** (**Secrets Engines** in Vault 1.19), then `transit/`, then `octo-app`. Open the **Versions** tab: it now shows three versions. Labels can differ slightly between Vault versions.

## Encrypt new data and decrypt old data

6. Encrypt a new value. `5555 5555 5555 4444` is a well-known test card number:

   ```bash
   vault write transit/encrypt/octo-app \
     plaintext="$(echo -n '5555 5555 5555 4444' | base64)"
   ```

   The `ciphertext` now starts with `vault:v3:`, because new encryptions always use the latest version.

7. Decrypt the old value from the previous lab:

   ```bash
   vault write -field=plaintext transit/decrypt/octo-app ciphertext="$OLD_CT" | base64 --decode; echo
   ```

   You should see `4111 1111 1111 1111`. Rotation did not break old data, and it did not re-encrypt it either: the saved value still starts with `vault:v1:`.

## Rewrap the old ciphertext

8. Rewrap the v1 ciphertext to the latest key version and keep the result:

   ```bash
   NEW_CT=$(vault write -field=ciphertext transit/rewrap/octo-app ciphertext="$OLD_CT")
   echo "$NEW_CT"
   ```

   The new value starts with `vault:v3:`. Rewrap decrypted and re-encrypted the value inside Vault and returned only ciphertext: the card number never appeared.

9. Check that the rewrapped value decrypts to the same card number:

   ```bash
   vault write -field=plaintext transit/decrypt/octo-app ciphertext="$NEW_CT" | base64 --decode; echo
   ```

   You should see `4111 1111 1111 1111`.

## Retire the old key versions

10. Now that the data has been rewrapped, stop versions 1 and 2 from decrypting:

    ```bash
    vault write transit/keys/octo-app/config min_decryption_version=3
    ```

    The command succeeds (newer versions print the key's details).

11. Read the key again:

    ```bash
    vault read transit/keys/octo-app
    ```

    `min_decryption_version` is `3`, and `keys` lists only version 3. Versions 1 and 2 are not deleted, only blocked; you could lower the setting again.

12. Try the old v1 ciphertext:

    ```bash
    vault write transit/decrypt/octo-app ciphertext="$OLD_CT"
    ```

    This fails with `Code: 400` and an error saying the ciphertext version is disallowed by policy because it is too old.

13. Try the rewrapped ciphertext:

    ```bash
    vault write -field=plaintext transit/decrypt/octo-app ciphertext="$NEW_CT" | base64 --decode; echo
    ```

    It still prints `4111 1111 1111 1111`.

## Check your work

You are done when all of these are true:
- `echo "$NEW_CT"` shows a value starting with `vault:v3:`, and it decrypts to `4111 1111 1111 1111`.
- After the config change, decrypting `$OLD_CT` (the `vault:v1:` value) is refused as too old.
- `vault read transit/keys/octo-app` shows `latest_version` `3` and `min_decryption_version` `3`.

## Clean up

The next lab, "Run Vault with Integrated Storage and take a snapshot", and the Vault Agent lab don't need transit. Disable the engine, which deletes the `octo-app` key and all its versions, and remove the saved ciphertext:

```bash
vault secrets disable transit
rm ~/vault-lab/transit-v1.txt
```

You should see `Success! Disabled the secrets engine (if it existed) at: transit/`. Keep the `vault-lab` dev server and everything else from earlier labs.
