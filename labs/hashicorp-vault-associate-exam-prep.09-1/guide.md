# Lab: Run Vault with Integrated Storage and take a snapshot

**Goal:** look inside the Integrated Storage (Raft) cluster of your server-mode Vault, then back it up with a Raft snapshot and prove the backup works by restoring a deleted secret.

**Where and cost:** your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with Docker, the `vault` CLI, `curl` and `jq`. About 15 minutes. No cloud account and no cost.

## Before you start

- Continue with the server-mode Vault `vault-server` from the lab "Initialise and unseal a server-mode Vault with Shamir key shares": port 8210 on your computer, Integrated Storage (`raft`), config in `~/vault-lab/server/`, and the init output (five unseal keys and the initial root token) in `~/vault-lab/server/init.txt`. If you removed it, repeat that lab first.
- The `vault` CLI and `jq` are installed. All commands in this lab run on your computer, not inside the container; the snapshot file is saved on your computer too.
- TLS is disabled on this server only because it is a lab. A real cluster always uses TLS.

## 1. Point the CLI at the server and unseal it

1. Make sure the container is running, then point the CLI at it. The `unset` matters: if `VAULT_TOKEN` still holds the dev server's `root` token, every request to this server is denied.

```bash
docker start vault-server
export VAULT_ADDR=http://127.0.0.1:8210
unset VAULT_TOKEN
vault status
```

`docker start` prints `vault-server`. `vault status` shows `Initialized true` and `Storage Type raft`. If it shows `Sealed true` (it does after any restart), go on to step 2; otherwise skip to step 3.

2. Show the init output with `cat ~/vault-lab/server/init.txt`, then run this command three times, pasting a different unseal key each time:

```bash
vault operator unseal
```

`Unseal Progress` counts 1/3, then 2/3, and after the third key `Sealed` changes to `false`.

3. Log in with the initial root token from the same file (paste it at the prompt):

```bash
vault login
```

The output says `Success! You are now authenticated` and that the token was stored in the token helper (`~/.vault-token`).

## 2. Read the Raft peers

1. List the cluster members:

```bash
vault operator raft list-peers
```

You see a table with one row: Node `node1`, an address ending in `:8201` (the `cluster_addr` from your config), State `leader` and Voter `true`. A single voting node is its own leader and its own quorum of one, so it survives no failures. A production cluster would show three or five rows, one leader and the rest followers.

2. The same information over the HTTP API:

```bash
curl -s --header "X-Vault-Token: $(cat ~/.vault-token)" \
  $VAULT_ADDR/v1/sys/storage/raft/configuration | jq '.data.config.servers'
```

The output is a list with one object: `node_id` `node1`, `leader` `true`, `voter` `true`.

## 3. Write a secret and save a snapshot

1. A KV v2 engine may not exist on this server yet. Enable one at `secret/`:

```bash
vault secrets enable -path=secret kv-v2
```

It prints `Success! Enabled the kv-v2 secrets engine at: secret/`. If it says the path is already in use, the engine is already there: continue.

2. Write a secret with a lab-only value:

```bash
vault kv put -mount=secret octo-app/backup-test note=lab-only-value
vault kv get -mount=secret octo-app/backup-test
```

`kv put` prints the secret path and `version 1`; `kv get` shows the `note` field with `lab-only-value`.

3. Save a snapshot of all of Vault's data to a file on your computer:

```bash
vault operator raft snapshot save ~/vault-lab/octo-backup.snap
ls -l ~/vault-lab/octo-backup.snap
```

The save command prints nothing on success; `ls` shows the file with a size of some kilobytes. The data inside is still encrypted by Vault, but treat the file as sensitive.

## 4. Delete the secret and restore the snapshot

1. Delete the secret completely, all versions and metadata, and confirm it is gone:

```bash
vault kv metadata delete -mount=secret octo-app/backup-test
vault kv get -mount=secret octo-app/backup-test
```

The `get` reports that no value was found at `secret/data/octo-app/backup-test`.

2. Restore the snapshot. This replaces all of the server's current data with the data in the file:

```bash
vault operator raft snapshot restore ~/vault-lab/octo-backup.snap
```

It prints nothing on success. The server stays unsealed, because the snapshot came from this same cluster and uses the same keys. (A snapshot from a different cluster would need `-force`.)

3. Read the secret again:

```bash
vault kv get -mount=secret octo-app/backup-test
```

The `note` field shows `lab-only-value` again.

4. Optional, in the UI: open http://127.0.0.1:8210/ui, sign in with the method **Token** and the root token, choose **Secrets** > **Secrets engines** (**Secrets Engines** in Vault 1.19), then `secret/` and `octo-app/backup-test` to see the restored secret.

## Check your work

- `vault kv get -mount=secret octo-app/backup-test` shows `lab-only-value` after the restore.
- `vault operator raft list-peers` shows one node, `node1`, with State `leader`.

## Clean up

This is the last lab that uses the server-mode Vault. Remove it, its init output and the snapshot, and point the CLI back at the dev server:

```bash
docker rm -f -v vault-server
rm ~/vault-lab/server/init.txt ~/vault-lab/octo-backup.snap ~/.vault-token
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
vault status
```

`docker rm -f -v` stops and removes the container and its anonymous data volume. The last command shows the dev server, unsealed. Keep the dev server `vault-lab`; later labs use it.
