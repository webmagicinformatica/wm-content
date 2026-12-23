# Lab: Configure the CLI with environment variables

**Goal:** Move the `vault` CLI between your two HashiCorp Vault servers with environment variables, read seal status as JSON, see how `VAULT_TOKEN` overrides the token helper file, and seal and unseal the server-mode Vault.

**Where and cost:** Your own computer or the same GitHub Codespace, with Docker, the `vault` CLI and `jq`. Time: about 10 minutes. Cost: nothing.

**Before you start:**
- Continue from the lab "Initialise and unseal a server-mode Vault with Shamir key shares": `vault-server` runs on port 8210 and `~/vault-lab/server/init.txt` holds its unseal keys and root token.
- The dev server `vault-lab` runs on port 8200. If you restarted it, start it again with the command from the dev server lab.
- If `vault-server` was restarted since the last lab, it is sealed: unseal it with three keys as in that lab.

## See the default address fail

1. Clear both variables and check what is left:

   ```bash
   unset VAULT_ADDR VAULT_TOKEN
   env | grep ^VAULT_
   ```

   `grep` prints nothing, because no `VAULT_` variable is set.

2. Run:

   ```bash
   vault status
   ```

   The command fails with an error about an HTTP response to an HTTPS client (the exact wording depends on the version). With no `VAULT_ADDR`, the CLI uses its default, `https://127.0.0.1:8200`, but the dev server on that port speaks plain HTTP. `echo $?` prints `1`, the exit code for an error.

## Point at the server-mode Vault and use JSON

3. Set the address and the output format:

   ```bash
   export VAULT_ADDR=http://127.0.0.1:8210
   export VAULT_FORMAT=json
   vault status
   ```

   The status now prints as JSON instead of a table.

4. Pick out the seal fields with `jq`:

   ```bash
   vault status | jq '{initialized, sealed, t, n, progress, storage_type}'
   ```

   You see `"initialized": true`, `"sealed": false`, `"t": 3` (the threshold), `"n": 5` (the number of shares), `"progress": 0` and `"storage_type": "raft"`.

## The token helper file and VAULT_TOKEN

5. Log in with the root token from the init file:

   ```bash
   vault login "$(grep 'Initial Root Token:' ~/vault-lab/server/init.txt | awk '{print $NF}')"
   ```

   Because `VAULT_FORMAT` is `json`, the login result prints as JSON, with the token under `auth`.

6. Find the token helper file and check whose token it is:

   ```bash
   ls -l ~/.vault-token
   vault token lookup | jq -r .data.display_name
   ```

   The file exists in your home directory and the lookup prints `root`.

7. Now set `VAULT_TOKEN` for one command only, to a value this server does not know:

   ```bash
   VAULT_TOKEN=root vault token lookup
   ```

   The request fails with a permission denied error (HTTP 403). The lab-only token `root` exists on the dev server, not on this one, and `VAULT_TOKEN` overrides `~/.vault-token`. Run `vault token lookup` without the prefix and it works again.

## Seal and unseal

8. Seal the server:

   ```bash
   vault operator seal
   ```

   The command succeeds because the root token has `sudo` on `sys/seal`.

9. Try a normal request:

   ```bash
   vault secrets list
   ```

   It fails with an error saying that Vault is sealed (HTTP 503). `vault status | jq .sealed` prints `true`.

10. Unseal with three keys:

    ```bash
    vault operator unseal "$(grep 'Unseal Key 1:' ~/vault-lab/server/init.txt | awk '{print $NF}')" | jq '{sealed, progress}'
    vault operator unseal "$(grep 'Unseal Key 2:' ~/vault-lab/server/init.txt | awk '{print $NF}')" | jq '{sealed, progress}'
    vault operator unseal "$(grep 'Unseal Key 3:' ~/vault-lab/server/init.txt | awk '{print $NF}')" | jq '{sealed, progress}'
    ```

    Progress goes 1, then 2, and the third result shows `"sealed": false`. `vault secrets list` works again.

## Switch back to the dev server

11. One export moves the CLI:

    ```bash
    export VAULT_ADDR=http://127.0.0.1:8200
    vault status | jq '{sealed, storage_type}'
    ```

    You see `"sealed": false` and `"storage_type": "inmem"`: this is the dev server. To work on it in the next labs, also run `export VAULT_TOKEN=root`.

## Check your work

- Changing only `VAULT_ADDR` moved the CLI between `raft` storage on 8210 and `inmem` storage on 8200.
- You sealed the server-mode Vault, saw a request refused, and unsealed it with three keys.

## Clean up

1. Return to the default table output:

   ```bash
   unset VAULT_FORMAT
   ```

2. Remove the copy of the server's root token from the token helper file:

   ```bash
   rm ~/.vault-token
   ```

Keep both containers, `vault-lab` and `vault-server`, and keep `~/vault-lab/server/init.txt` for the Integrated Storage lab later.
