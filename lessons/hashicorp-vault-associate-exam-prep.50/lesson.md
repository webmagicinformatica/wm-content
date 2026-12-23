# Final review: architecture, deployment and access management

A Vault node restarts at 3 a.m. Does someone need to get out of bed, and can apps in another region keep working while it is down? The answers depend on the seal, the cluster design and the edition. This review covers how Vault protects data, how it is deployed, and how apps get secrets without login code, with five traps at the end.

## Architecture fundamentals

- **The barrier**: everything Vault writes to its storage backend is encrypted with AES-256-GCM. The storage backend is not trusted.
- **The keyring** holds the data encryption key, with older key terms kept so old data can still be read. `vault operator rotate` adds a new term.
- **The root key** (formerly called the master key) encrypts the keyring. The **unseal key**, or an auto-unseal seal, protects the root key.
- **Sealed** means Vault can read its storage but cannot decrypt it. It refuses almost every request.
- **Shamir's secret sharing** splits the unseal key at `vault operator init`. The defaults are **5 key shares and a threshold of 3**. Init prints the unseal keys and the initial root token once.
- `vault operator unseal` takes one share per run until the threshold is reached. `vault status` shows the progress, and returns exit code 2 while sealed.
- `vault operator seal` needs `sudo` on `sys/seal`.
- **Auto-unseal**: a trusted service protects the root key: AWS KMS, Azure Key Vault, Google Cloud KMS, OCI KMS or another Vault's transit engine. HSM auto-unseal needs Vault Enterprise.
- With auto-unseal, init gives **recovery keys**. They authorise operations such as generating a root token or rekeying, but they **cannot unseal** Vault.

**Environment variables** the CLI reads:

| Variable | What it does |
|---|---|
| `VAULT_ADDR` | Server address; the default is `https://127.0.0.1:8200` |
| `VAULT_TOKEN` | Token to use; it overrides the token helper file `~/.vault-token` |
| `VAULT_NAMESPACE` | Namespace (Enterprise and HCP Vault Dedicated) |
| `VAULT_CACERT` | CA certificate to verify the server's TLS certificate |
| `VAULT_SKIP_VERIFY` | Skips TLS verification; labs only |
| `VAULT_FORMAT` | Output format: table, json or yaml |

A command-line flag beats an environment variable, which beats the default.

## Deployment architecture

**Self-managed vs HCP Vault Dedicated**. Self-managed means you run Community Edition or Enterprise yourself: installs, TLS, storage, unsealing, upgrades, backups and monitoring. With HCP Vault Dedicated, HashiCorp runs a single-tenant Enterprise cluster and handles infrastructure, unsealing, upgrades and backups. You still manage auth methods, policies and secrets, and your top-level namespace is `admin`. Choose self-managed for control or a compliance rule that needs your own infrastructure; choose HCP for less operating effort.

**Clusters**: one active node handles requests; standby nodes forward or redirect requests to it and take over if it fails. Integrated Storage uses **Raft**: writes need a quorum (a majority), so clusters have 3 or 5 voting nodes. Five nodes tolerate two failures. Performance standby nodes, which answer reads locally, need Enterprise.

**Storage**: Integrated Storage (`raft`) is built in, supports HA and snapshots (`vault operator raft snapshot save`), and is HashiCorp's recommended choice. Consul is the other HashiCorp-supported HA backend. Automated snapshots are an Enterprise feature.

**Replication** (Enterprise, and HCP Vault Dedicated tiers):

| | DR replication | Performance replication |
|---|---|---|
| Purpose | Business continuity | Scale and latency across regions |
| Serves clients | No, until promoted | Yes |
| Tokens and leases | Copied from the primary | Its own |

**Enterprise-only** in this exam: namespaces, replication, performance standbys, Sentinel, HSM auto-unseal, seal wrap and automated snapshots.

## Access management

**Vault Agent** is a client daemon in the same `vault` binary (`vault agent -config=agent.hcl`) that runs next to an app.

- **Auto-auth** logs in with a method such as AppRole or Kubernetes and keeps the token renewed.
- A **sink** is where the agent writes the token, usually a file.
- **Templates** render secrets into files. KV v2 values are under `.Data.data`: `{{ with secret "secret/data/octo-app/config" }}{{ .Data.data.db_user }}{{ end }}`. The agent re-renders when a secret changes or a lease is renewed or re-issued.
- **Process supervisor mode** (`exec` with `env_template`) starts the app with secrets as environment variables and restarts it when they change.

The **Vault Secrets Operator** (VSO) runs in Kubernetes and writes native Kubernetes Secrets that pods use as usual, with no sidecar.

- `VaultConnection` holds the address and TLS settings, `VaultAuth` says how to log in, `VaultStaticSecret` syncs KV, `VaultDynamicSecret` syncs dynamic credentials, and `VaultPKISecret` syncs certificates.
- The **encrypted client cache** keeps the operator's tokens and leases encrypted with transit, so a restart doesn't re-issue every dynamic credential.
- **Instant updates** use Vault event notifications (Vault Enterprise and HCP Vault Dedicated) to re-sync as soon as a secret changes.
- **Secret transformation** reshapes Vault data with templates into the keys an app expects.

## Five traps

1. **Recovery keys can't unseal.** They authorise quorum operations only.
2. **DR secondaries don't serve clients** until promoted.
3. **Replication needs Enterprise** (or HCP Vault Dedicated).
4. **Namespaces need Enterprise.** On Community Edition, separate teams with mount paths.
5. **`VAULT_TOKEN` beats the token helper.**

## Try it

On your dev server:

1. Run `vault status`, then `echo $?`. Exit code 0 means unsealed.
2. Run `vault token lookup`. It uses the `VAULT_TOKEN` you exported.
3. Run `VAULT_TOKEN=not-a-real-token vault token lookup`. The request fails with `permission denied` and `invalid token` (code 403). Even if you have a valid token in `~/.vault-token` from an earlier `vault login`, the variable wins.
4. Nothing to clean up: the last step changed nothing.

## Exam tips

- "Storage readable but not decryptable" describes a sealed Vault (D7).
- Taking over after a regional outage, with tokens and leases intact, points to DR replication; serving apps in other regions with low latency points to performance replication (D8).
- If a feature needs Enterprise, rule it out for a Community Edition scenario (D8).
- Files and a sidecar or local daemon point to Vault Agent; native Kubernetes Secrets point to VSO (D9).

## Key terms

- **Barrier**: the encryption layer between Vault and its storage.
- **Root key**: the key that encrypts the keyring.
- **Recovery keys**: quorum keys used with auto-unseal; they cannot unseal.
- **Quorum**: a majority of voting nodes.
- **Sink**: where Vault Agent writes its token.
