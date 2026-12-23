# Lab: Initialise and unseal a server-mode Vault with Shamir key shares

**Goal:** Run a second HashiCorp Vault, this time in server mode with Integrated Storage. Initialise it with five Shamir key shares and a threshold of three, unseal it, log in with the initial root token, and see it come back sealed after a restart.

**Where and cost:** Your own computer or the same GitHub Codespace, with Docker and the `vault` CLI from the dev server lab. Time: about 15 minutes. Cost: nothing.

**Before you start:**
- Continue from the lab "Start a Vault dev server in Docker and talk to it three ways": the `vault-net` network exists and the `vault-lab` dev server can keep running.
- The CLI and `jq` are installed.
- This server uses TLS disabled only because it is a lab. A real server always uses TLS on its listener.

## Write the server configuration

1. Create the folder and the configuration file:

   ```bash
   mkdir -p ~/vault-lab/server
   cat > ~/vault-lab/server/vault-server.hcl <<'EOF'
   storage "raft" {
     path    = "/vault/file"
     node_id = "node1"
   }
   listener "tcp" {
     address     = "0.0.0.0:8200"
     tls_disable = true
   }
   api_addr      = "http://127.0.0.1:8200"
   cluster_addr  = "http://127.0.0.1:8201"
   disable_mlock = true
   ui            = true
   EOF
   ```

   `storage "raft"` is Integrated Storage, kept at `/vault/file` inside the container. The listener serves plain HTTP on port 8200 inside the container. `disable_mlock = true` is recommended with Integrated Storage, and `ui = true` turns on the web UI.

## Start the server-mode container

2. Start `vault-server` on the same network, with the config folder mounted and the container's port 8200 published as 8210 on your computer:

   ```bash
   docker run -d --name vault-server --network vault-net --cap-add=IPC_LOCK -p 8210:8200 \
     -v "$HOME/vault-lab/server:/vault/config" hashicorp/vault server
   ```

   The `server` argument makes the image run `vault server` with the files in `/vault/config`. The folder stays yours, so you can still write files such as the init output there.

3. Run `docker logs vault-server`. You see the configuration summary, with `Storage: raft (HA available)`, then a line saying that the Vault server started and that log data will stream in below, and a few `[INFO]` lines. Nothing else happens until you initialise it. If the container stopped, the logs show the configuration error.

## Point the CLI at it and initialise

4. In your terminal, point the CLI at port 8210 and stop sending the dev server's token:

   ```bash
   export VAULT_ADDR=http://127.0.0.1:8210
   unset VAULT_TOKEN
   vault status
   ```

   `Initialized` is `false` and `Sealed` is `true`. The command's exit code is 2 because Vault is sealed; you can check with `echo $?`.

5. Initialise with five shares and a threshold of three, saving the output to a file:

   ```bash
   vault operator init -key-shares=5 -key-threshold=3 > ~/vault-lab/server/init.txt
   chmod 600 ~/vault-lab/server/init.txt
   cat ~/vault-lab/server/init.txt
   ```

   The file holds `Unseal Key 1` to `Unseal Key 5` and an `Initial Root Token` starting with `hvs.`. Vault shows these once. Keeping them together in one file is acceptable only in a lab; in production each share goes to a different person. You delete this file at the end of the Integrated Storage lab.

## Unseal with three of the five keys

6. Enter the first key:

   ```bash
   vault operator unseal "$(grep 'Unseal Key 1:' ~/vault-lab/server/init.txt | awk '{print $NF}')"
   ```

   The output shows `Sealed` `true` and `Unseal Progress` `1/3`.

7. Enter two more, different keys:

   ```bash
   vault operator unseal "$(grep 'Unseal Key 2:' ~/vault-lab/server/init.txt | awk '{print $NF}')"
   vault operator unseal "$(grep 'Unseal Key 3:' ~/vault-lab/server/init.txt | awk '{print $NF}')"
   ```

   After the second command progress is `2/3`. After the third, `Sealed` is `false`.

8. Log in with the initial root token:

   ```bash
   vault login "$(grep 'Initial Root Token:' ~/vault-lab/server/init.txt | awk '{print $NF}')"
   ```

   The CLI prints `Success! You are now authenticated.`, a table with `token_policies` `["root"]`, and saves the token in `~/.vault-token`.

9. Run `vault status`. Now `Initialized` is `true`, `Sealed` is `false`, `Storage Type` is `raft` and `HA Enabled` is `true`. Optionally, open `http://127.0.0.1:8210/ui` and sign in with the Token method and the same root token.

## Restart and unseal again

10. Restart the container:

    ```bash
    docker restart vault-server
    ```

11. Wait a few seconds, then run `vault status`. `Sealed` is `true` again and `Unseal Progress` is `0/3`: the root key lived only in memory. Your data is still there, because the restart kept the container's storage.

12. Repeat step 6 and step 7 to unseal with three keys, and check that `vault status` shows `Sealed` `false`.

## Check your work

- `vault status` against `http://127.0.0.1:8210` shows `Initialized` `true`, `Sealed` `false` and `Storage Type` `raft`.
- You saw `Sealed` `true` after `docker restart vault-server`, and unsealed it again.

## Clean up

Keep `vault-server` and `~/vault-lab/server/init.txt` for the next lab and for the Integrated Storage lab later. Keep the dev server `vault-lab` as well. If you stop for the day, `docker stop vault-server` is safe: after `docker start vault-server` it comes back sealed with its data, and you unseal it with three keys. Do not run `docker rm` on it, or the initialised data is lost.
