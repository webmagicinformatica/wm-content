# Storage backends: Integrated Storage, Consul and the rest

When Vault writes a secret, it has to put it somewhere durable. That somewhere is the **storage backend**. The surprising part is that Vault doesn't trust its own storage at all, and that design choice explains a lot about how Vault works. This topic covers what the storage backend does, which backends to choose, and how to back up Integrated Storage.

## What the storage backend does

The storage backend holds all of Vault's persistent data: secrets, policies, tokens, leases, auth method and secrets engine configuration, and Vault's own keyring.

Vault never writes plaintext to it. Everything passes through Vault's **cryptographic barrier** first, where it is encrypted with Vault's encryption key (AES-256 in GCM mode). The backend only ever sees ciphertext.

That is why the **storage backend is not trusted**:

- Someone who copies the raw storage files gets encrypted data they can't read.
- A sealed Vault can read its storage but can't decrypt it. Unsealing gives Vault the key it needs.
- The backend's job is durability and, for some backends, high availability. Confidentiality is Vault's job.

You choose the backend in the server configuration file with a `storage` block. The dev server uses in-memory storage, so `vault status` on it shows `Storage Type inmem`.

## Integrated Storage (`raft`)

Integrated Storage is built into Vault:

```hcl
storage "raft" {
  path    = "/vault/file"
  node_id = "node1"
}
```

- **No extra system.** Vault stores the data itself, on each node's local disk.
- **High availability.** The Raft consensus protocol keeps the nodes' copies in step and elects a leader, which is also the active node.
- **Snapshots.** You can save and restore the whole data set with one command.
- **HashiCorp's recommended choice** for new deployments, and the storage that HCP Vault Dedicated uses.

## Consul

**Consul** is HashiCorp's service networking tool, and it is the other storage backend HashiCorp supports for production:

```hcl
storage "consul" {
  address = "127.0.0.1:8500"
  path    = "vault/"
}
```

- It supports high availability.
- The cost is a **second system**: you run, secure, upgrade and back up a separate Consul cluster as well as Vault.
- Many older deployments use it. New ones mostly choose Integrated Storage, because one system is simpler than two.

## Everything else

Vault has many other storage backends, including cloud object stores such as Amazon S3, Azure and Google Cloud Storage, and databases such as PostgreSQL and MySQL.

- These are **community supported**: HashiCorp doesn't provide support for them. **Vault Enterprise supports only Integrated Storage and Consul.**
- Some support high availability and some don't. Check the current documentation for each one.
- **File** (`storage "file"`) writes to a local directory. HashiCorp supports it, and it works for a single server but has **no high availability**, so it can't form a cluster.
- **In-memory** (`inmem`) keeps everything in RAM and loses it on restart. It's what the dev server uses: **development and tests only**.

| Backend | High availability | Supported by HashiCorp | Extra system | Typical use |
|---|---|---|---|---|
| Integrated Storage (`raft`) | Yes | Yes | None | Production, the default choice |
| Consul | Yes | Yes | A Consul cluster | Existing Consul users |
| File | No | Yes | None | A single server |
| In-memory | No | Yes | None | Dev server and tests |
| Cloud and database stores | Varies | Community | The store itself | Special cases |

## Backups: Raft snapshots

With Integrated Storage, a backup is a **Raft snapshot**: a point-in-time copy of all of Vault's data in one file.

```bash
# Save a snapshot to a file on the machine where you run the CLI
vault operator raft snapshot save octo-backup.snap

# Restore it, replacing the cluster's current data
vault operator raft snapshot restore octo-backup.snap
```

- Both need a token that is allowed on `sys/storage/raft/snapshot`: `read` to save and `update` to restore, such as the root token or an operator policy.
- The data inside a snapshot is still encrypted by Vault, but the file is a full copy of your secrets store, so keep it somewhere safe and away from the cluster.
- A snapshot is restored into a cluster with the same keys. Restoring into a different cluster needs `-force` and is a recovery procedure: check the documentation first.
- **Automated snapshots**, taken on a schedule by Vault itself, are a **Vault Enterprise** feature. On Community Edition, run `snapshot save` from a scheduled job you manage.

With Consul, you back up with Consul's own snapshots instead.

## Worked example

octo-app's team is building a new three-node cluster. They choose Integrated Storage: no Consul cluster to run, high availability through Raft, and a nightly `vault operator raft snapshot save` run from a scheduled job, copied to separate storage. Their laptop experiments keep using the dev server, which uses in-memory storage and starts empty every time.

## Try it

1. Check the dev server's storage type:

```bash
VAULT_ADDR=http://127.0.0.1:8200 vault status
```

Look for `Storage Type` with the value `inmem`.
2. Check the server-mode Vault from the seal lab:

```bash
VAULT_ADDR=http://127.0.0.1:8210 vault status
```

Look for `Storage Type raft`. If it is sealed, the field still shows `raft`.
3. Nothing to clean up. The lab that follows takes a real snapshot of `vault-server` and restores it.

## Exam tips

- The storage backend only holds encrypted data, so it is not trusted.
- Integrated Storage (`raft`) is HashiCorp's recommended backend: built in, HA, snapshots.
- Consul also supports HA, but you must run a separate Consul cluster.
- File has no HA; in-memory is for dev and tests; automated snapshots need Enterprise.

## Key terms

- **Storage backend**: where Vault keeps its encrypted data.
- **Cryptographic barrier**: the layer that encrypts everything before it reaches storage.
- **Integrated Storage**: Vault's built-in, Raft-based storage, type `raft`.
- **Raft snapshot**: a point-in-time backup of Integrated Storage, made with `vault operator raft snapshot save`.
- **Automated snapshots**: scheduled snapshots run by Vault itself, a Vault Enterprise feature.
