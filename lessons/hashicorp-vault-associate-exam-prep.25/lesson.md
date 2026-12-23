# Secrets engines: what they are, mounts and paths

On one morning, the octo-app team asks Vault for four things: a stored API key, a short-lived database password, a TLS certificate, and the encryption of a customer's phone number. These are four very different jobs. Vault's core does none of them itself. It hands each request to a **secrets engine**, and it decides which engine by looking at the request's path.

## What a secrets engine is

A secrets engine is a component of Vault that **stores, generates or encrypts data**. Some engines simply keep the values you give them. Others create credentials when you ask for them. Others encrypt data and give it back without storing anything.

You enable an engine at a **path**, called its **mount path** or simply its mount. Think of how a disk is mounted at a folder on a Linux machine: everything under that folder belongs to the disk.

Vault works the same way. Every request goes to a path such as `octo/data/app/config`. Vault's **router** looks at the start of the path, the prefix, and finds the engine mounted there (`octo/`). The engine receives the rest of the path (`data/app/config`) and decides what it means.

## The main kinds of engines

| Kind | Examples | What it does |
|---|---|---|
| Static storage | KV (key/value) | Stores secrets you supply, such as API keys and config |
| Dynamic credentials | database, AWS, Azure, Google Cloud, LDAP | Creates short-lived credentials on request |
| Certificates | PKI, SSH | Issues X.509 certificates; signs SSH keys or issues one-time SSH passwords |
| Encryption as a service | transit | Encrypts and decrypts data that your app stores elsewhere |
| Built-in | cubbyhole, identity, sys | Mounted automatically; they cannot be disabled |

`sys/` is Vault's system backend for configuration and operations. It appears in the list of mounts, although it does not hold your secrets.

## Each mount is isolated

When you enable an engine, Vault gives that mount its own **storage view**: a private area of the storage backend that only this mount can see. HashiCorp compares it to a `chroot` on Linux. The engine cannot read or write outside its own view.

This means one mount can never read another mount's data, even when both are the same type. A KV engine at `team-a/` has no way to see what is stored in a KV engine at `team-b/`.

## The same engine at several paths

You can mount the same engine type as many times as you like, each at its own path. If you don't give a path, Vault uses the engine type as the path: `vault secrets enable transit` mounts at `transit/`. Mount paths must be unique.

Several mounts of one type are how you separate teams on **Vault Community Edition**:

- `team-a/` and `team-b/`, each a KV version 2 engine.
- A policy for each team that only grants paths under its own mount.

The other Community Edition option is a separate Vault cluster per team. **Namespaces**, which create isolated tenants inside one cluster, need Vault Enterprise or HCP Vault Dedicated.

## Seeing what is mounted

`vault secrets list` shows each mount's path, type, accessor and description. Add `-detailed` for more columns, including:

- the default and maximum lease TTL for the mount;
- **options**, where a KV mount shows its version, for example `map[version:2]`;
- the plugin version that is running (built-in plugins show `builtin` in the version).

When you enable an engine you can set mount options: `-path`, `-description`, `-default-lease-ttl`, `-max-lease-ttl`, and for KV, `-version=2`.

## Worked example: two teams on one dev server

A fresh dev server already has `cubbyhole/`, `identity/`, `secret/` (KV version 2) and `sys/`. Vault 2.x also lists an `agent-registry/` mount. Here you add one KV mount per team.

```bash
vault secrets enable -path=team-a -description="Team A secrets" kv-v2
vault secrets enable -path=team-b -description="Team B secrets" kv-v2

vault kv put -mount=team-a app owner=team-a
vault kv get -mount=team-b app

vault secrets list -detailed
```

The write to `team-a` succeeds. The read from `team-b` finds nothing, because the secret lives only in team A's storage view. The detailed list shows both mounts with the type `kv`, their descriptions and `version:2` in the options.

## Try it

On your dev server `vault-lab`, with `VAULT_ADDR` and `VAULT_TOKEN` set:

1. Run `vault secrets list` and find the default mounts: `cubbyhole/`, `identity/`, `secret/` and `sys/` (Vault 2.x also shows `agent-registry/`).
2. Enable two KV version 2 engines:
   ```bash
   vault secrets enable -path=team-a kv-v2
   vault secrets enable -path=team-b kv-v2
   ```
3. Write to one and read from the other:
   ```bash
   vault kv put -mount=team-a app owner=team-a
   vault kv get -mount=team-b app
   ```
   The second command reports that no value was found.
4. Run `vault secrets list -detailed` and find the options column for both mounts.
5. Clean up:
   ```bash
   vault secrets disable team-a/
   vault secrets disable team-b/
   ```

## Exam tips

- The mount path decides which engine handles a request. Read the first segment of a path to know the engine.
- `vault secrets list` lists enabled secrets engines. `vault auth list` is for auth methods, not engines.
- Two teams, separate KV stores, Community Edition: separate mount paths or separate clusters. Namespaces are Enterprise.
- Mounts are isolated: one engine cannot read another mount's data, even of the same type.
- cubbyhole, identity and sys are always there and cannot be disabled.

## Key terms

- **Secrets engine**: a Vault component that stores, generates or encrypts data.
- **Mount path**: the path where an engine is enabled; it routes requests to that engine.
- **Router**: the part of Vault that matches a request's path prefix to a mount.
- **Storage view**: the private part of storage each mount gets; no other mount can see it.
- **Namespace**: an isolated tenant inside one cluster; Vault Enterprise and HCP Vault Dedicated only.
