# Lab: Start a Vault dev server in Docker and talk to it three ways

**Goal:** Run a HashiCorp Vault dev server in Docker, write your first secret for `octo-app`, and read it back three ways: with the `vault` CLI, in the web UI and with `curl` against the HTTP API.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) with Docker, or a free GitHub Codespace, which already has Docker. Time: about 15 minutes. Cost: nothing. No cloud account is needed.

**Before you start:**
- Docker is installed and running (`docker version` prints both a Client and a Server section). In a Codespace it is ready.
- You have a terminal open. On Windows, use your WSL 2 Ubuntu terminal for every command.
- This dev server is for learning only: it keeps everything in memory, starts unsealed and uses the lab-only root token `root`.

## Install the vault CLI, curl and jq

1. On Ubuntu, Debian, WSL 2 or a Codespace, add HashiCorp's apt repository and install the tools:

   ```bash
   wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
   echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
   sudo apt update && sudo apt install -y vault jq
   ```

   On macOS with Homebrew, run instead:

   ```bash
   brew tap hashicorp/tap && brew install hashicorp/tap/vault jq
   ```

2. Check the tools:

   ```bash
   vault version
   curl --version
   jq --version
   ```

   Each prints a version line. The exact numbers depend on when you install.

## Start the dev server

3. Create the lab folder and the Docker network that every later lab uses:

   ```bash
   mkdir -p ~/vault-lab && cd ~/vault-lab
   docker network create vault-net
   ```

   Docker prints the new network's ID.

4. Start the dev server as the container `vault-lab`:

   ```bash
   docker run -d --name vault-lab --network vault-net --cap-add=IPC_LOCK -p 8200:8200 \
     -e VAULT_DEV_ROOT_TOKEN_ID=root -e VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200 hashicorp/vault
   ```

   Docker pulls the `hashicorp/vault` image the first time and prints a long container ID. `VAULT_DEV_ROOT_TOKEN_ID` sets the lab-only root token, and `VAULT_DEV_LISTEN_ADDRESS` makes the server listen on every interface inside the container so the published port works.

5. Check that it started: `docker logs vault-lab`. Near the end you see a warning that dev mode is enabled, the unseal key and the root token `root`.

## Check the status with the CLI

6. Tell the CLI where the server is and which token to use:

   ```bash
   export VAULT_ADDR=http://127.0.0.1:8200
   export VAULT_TOKEN=root
   ```

7. Run:

   ```bash
   vault status
   ```

   Find `Initialized` `true`, `Sealed` `false` and `Storage Type` `inmem`: in-memory storage, which is why everything disappears when the container is removed. `Total Shares` and `Threshold` are both 1 on a dev server.

## Write and read a secret with the CLI

8. The dev server already has a KV version 2 engine at `secret/`. Write a lab-only value:

   ```bash
   vault kv put -mount=secret octo-app/hello greeting=namaste
   ```

   The CLI prints a `Secret Path` of `secret/data/octo-app/hello` and metadata with `version` 1.

9. Read it back:

   ```bash
   vault kv get -mount=secret octo-app/hello
   ```

   A metadata table is followed by a `Data` table with the key `greeting` and the value `namaste`.

## Find the secret in the UI

10. Open `http://127.0.0.1:8200/ui` in your browser. In a Codespace, open the **Ports** tab, find port **8200** and choose **Open in Browser** (the globe icon), then add `/ui` to the address if it is not there.
11. On the sign-in page, set **Method** to **Token**, type `root` in **Token** and choose **Sign in**.
12. In the left menu, choose **Secrets**, then **Secrets engines** (in Vault 1.19, the exam's version, it is a single **Secrets Engines** item). Then choose `secret/`, then `octo-app/`, then `hello`. The secret opens on an **Overview** tab; choose the **Secret** tab.
13. The key `greeting` is listed with its value hidden. Choose the eye icon next to it to show `namaste`. Menu names change a little between versions; if one is missing, look in the sidebar or check the current documentation.

## Read it with curl

14. Call the API with the token in the `X-Vault-Token` header:

    ```bash
    curl --silent --header "X-Vault-Token: $VAULT_TOKEN" \
      $VAULT_ADDR/v1/secret/data/octo-app/hello | jq .data.data
    ```

    `jq` prints a small JSON object with `"greeting": "namaste"`. Note the `data/` in the path: the KV version 2 API needs it, and `vault kv` adds it for you.

15. Ask the CLI for the call it makes:

    ```bash
    vault kv get -output-curl-string -mount=secret octo-app/hello
    ```

    The CLI prints a `curl` command instead of running the request. It calls the same `/v1/secret/data/octo-app/hello` path with an `X-Vault-Token` header, so the CLI and your `curl` call are the same API request.

## Check your work

- `vault status` shows `Sealed` `false` and `Storage Type` `inmem`.
- `vault kv get -mount=secret octo-app/hello`, the UI page for `secret/octo-app/hello` and the `curl` call all show `greeting=namaste`.

## Clean up

Keep the `vault-lab` container and the `vault-net` network for the next labs. A dev server loses everything when the container stops, which is expected. If you stop for the day, remove it with:

```bash
docker rm -f vault-lab
```

and start it again with the same `docker run` command from step 4, then re-run step 8 to recreate the `octo-app/hello` secret. In each new terminal, export `VAULT_ADDR` and `VAULT_TOKEN` again.
