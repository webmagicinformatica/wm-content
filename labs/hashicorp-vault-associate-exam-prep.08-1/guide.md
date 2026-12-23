# Lab: Encrypt and decrypt octo-app data with transit

**Goal:** Turn on Vault's transit engine for `octo-app`, encrypt a test card number, decrypt it again, and prove that a token with an encrypt-only policy can encrypt but cannot decrypt.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, using the Vault dev server in Docker, the `vault` CLI, the Vault UI and `curl`. Time: about 12 minutes. Cost: nothing.

**Before you start:**
- The dev server container `vault-lab` is running, and the `vault` CLI, `curl` and `jq` are installed. If you removed or restarted the container, start it again with the `docker run` command from "Start a Vault dev server in Docker and talk to it three ways". Nothing else from earlier labs is needed here.
- In your terminal, point the CLI at the dev server:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
cd ~/vault-lab
```

`4111 1111 1111 1111` is a well-known test card number, not a real one. The root token `root` is a lab-only value.

## Enable transit and create the key

1. Enable the transit secrets engine at its default path, `transit/`:

   ```bash
   vault secrets enable transit
   ```

   You should see `Success! Enabled the transit secrets engine at: transit/`.

2. Create the encryption key `octo-app`. The `-f` flag sends the write with no data, so the key gets the default settings:

   ```bash
   vault write -f transit/keys/octo-app
   ```

   Vault confirms the write. Newer versions also print the key's details.

3. Read the key:

   ```bash
   vault read transit/keys/octo-app
   ```

   Find `type` set to `aes256-gcm96` (the default), `exportable` set to `false` and `latest_version` set to `1`.

4. Look at it in the UI. Open http://127.0.0.1:8200/ui, choose the **Token** sign-in method and enter `root`. Choose **Secrets** > **Secrets engines** in the left menu (**Secrets Engines** in Vault 1.19), then `transit/`, then the key `octo-app`. The **Details** tab shows the key's type, and the **Versions** tab its versions. Menu labels can differ slightly between Vault versions.

## Encrypt the test card number

5. Encrypt the value. Transit needs the plaintext base64-encoded, and `echo -n` stops a newline being added:

   ```bash
   CIPHERTEXT=$(vault write -field=ciphertext transit/encrypt/octo-app \
     plaintext="$(echo -n '4111 1111 1111 1111' | base64)")
   echo "$CIPHERTEXT"
   ```

   You should see one line starting with `vault:v1:` followed by a string of base64 characters. `v1` is the key version that encrypted it.

6. Keep the ciphertext in a file, because the next lab needs this exact `vault:v1:` value:

   ```bash
   echo "$CIPHERTEXT" > ~/vault-lab/transit-v1.txt
   ```

## Decrypt and decode

7. Decrypt it and look at the raw result:

   ```bash
   vault write transit/decrypt/octo-app ciphertext="$CIPHERTEXT"
   ```

   The `plaintext` field shows `NDExMSAxMTExIDExMTEgMTExMQ==`. That is base64, not the card number.

8. Decode it:

   ```bash
   vault write -field=plaintext transit/decrypt/octo-app ciphertext="$CIPHERTEXT" | base64 --decode; echo
   ```

   You should see `4111 1111 1111 1111`. The final `echo` only adds a line break so your prompt starts on a new line.

## Allow encrypt but not decrypt

9. Write the policy `octo-encrypt`. It grants `update` on the encrypt path and nothing on the decrypt path:

   ```bash
   vault policy write octo-encrypt - <<'EOF'
   path "transit/encrypt/octo-app" {
     capabilities = ["update"]
   }
   EOF
   ```

   You should see `Success! Uploaded policy: octo-encrypt`.

10. Create a token with that policy and keep it in a variable:

    ```bash
    ENCRYPT_TOKEN=$(vault token create -policy=octo-encrypt -field=token)
    ```

11. Encrypt with the new token. Setting `VAULT_TOKEN` in front of the command uses it for this one command only:

    ```bash
    VAULT_TOKEN=$ENCRYPT_TOKEN vault write transit/encrypt/octo-app \
      plaintext="$(echo -n '4111 1111 1111 1111' | base64)"
    ```

    This works. You get a new `vault:v1:` ciphertext that differs from the first one, because each encryption uses a fresh random nonce.

12. Try to decrypt with the same token:

    ```bash
    VAULT_TOKEN=$ENCRYPT_TOKEN vault write transit/decrypt/octo-app ciphertext="$CIPHERTEXT"
    ```

    This fails with `Code: 403` and `permission denied`. The token can add new ciphertext but cannot read any data.

## Encrypt over the API with curl

13. Send the same encrypt request to the HTTP API. The root token is in the `X-Vault-Token` header:

    ```bash
    curl -s --header "X-Vault-Token: $VAULT_TOKEN" \
      --request POST \
      --data "{\"plaintext\": \"$(echo -n '4111 1111 1111 1111' | base64)\"}" \
      $VAULT_ADDR/v1/transit/encrypt/octo-app | jq
    ```

    The JSON reply has `data.ciphertext` starting with `vault:v1:`. Current versions also show `data.key_version` set to `1`.

## Check your work

You are done when both of these are true:
- `vault write -field=plaintext transit/decrypt/octo-app ciphertext="$(cat ~/vault-lab/transit-v1.txt)" | base64 --decode` prints `4111 1111 1111 1111`, and the file holds a `vault:v1:` ciphertext.
- The `octo-encrypt` token can encrypt, and its decrypt request returns `permission denied`.

## Clean up

Keep the transit engine, the `octo-app` key and `~/vault-lab/transit-v1.txt` for the next lab, "Rotate the key and rewrap the ciphertext". Keep the dev server running: it holds everything in memory, so removing or restarting the container would delete the key, and the saved ciphertext could never be decrypted. Optionally revoke the encrypt-only token:

```bash
vault token revoke "$ENCRYPT_TOKEN"
```

You should see `Success! Revoked token (if it existed)`.
