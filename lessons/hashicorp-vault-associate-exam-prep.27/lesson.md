# Key/value secrets: KV version 1 vs version 2

A teammate updates octo-app's database user in Vault, and the app stops connecting. Nobody wrote down the old value. With KV version 1, the old value is gone for good. With KV version 2, you read the previous version, or roll back to it, in one command. That difference is why most teams use version 2, and why the exam expects you to know both.

## Two versions of one engine

The **KV (key/value) secrets engine** stores static secrets: a set of keys and values at a path, such as `db_user=octo_app` and `api_url=https://api.example.com` at `app/config`. It comes in two versions.

| | KV version 1 | KV version 2 |
|---|---|---|
| History | None: one value per path | Keeps several versions per path |
| Overwrite | Final: the old value is lost | Creates a new version; old ones stay |
| Delete | Permanent | Soft delete, which you can undo |
| Metadata | None | Created time, deletion time, current version, max versions |
| Check-and-set | No | Yes, with `cas` |
| API paths | `kv/<path>` | `secret/data/<path>`, `secret/metadata/<path>` and more |
| Storage and speed | Slightly less storage and faster | Stores every version it keeps |

The `vault kv` commands work with both versions and hide the API differences. Policies do not: a KV version 2 policy must name the `data/` and `metadata/` paths.

## How to enable each version

- The dev server already mounts KV version 2 at `secret/`.
- `vault secrets enable -path=kv kv` creates **version 1** (the default for the `kv` type).
- `vault secrets enable -path=kv -version=2 kv` or `vault secrets enable -path=kv kv-v2` creates **version 2**.
- `vault kv enable-versioning kv/` upgrades an existing version 1 mount to version 2. The mount is briefly unavailable while the data is upgraded, and you must update policies to the new `data/` and `metadata/` paths. Plan it as a one-way change.

## The version 2 commands

```bash
vault kv put      -mount=secret octo-app/config db_user=octo_app api_url=https://api.example.com
vault kv get      -mount=secret -version=1 octo-app/config
vault kv patch    -mount=secret octo-app/config db_user=octo_reader
vault kv rollback -mount=secret -version=1 octo-app/config

vault kv delete   -mount=secret octo-app/config
vault kv undelete -mount=secret -versions=3 octo-app/config
vault kv destroy  -mount=secret -versions=1 octo-app/config

vault kv metadata get    -mount=secret octo-app/config
vault kv metadata put    -mount=secret -max-versions=5 octo-app/config
vault kv metadata delete -mount=secret octo-app/config
```

What each one does:

- **put** writes all the keys as a new version. Keys you leave out are not kept in the new version.
- **patch** changes only the keys you name and keeps the others, as a new version.
- **get** reads the latest version, or the one you name with `-version`.
- **rollback** copies an earlier version's data into a **new** latest version. It does not remove the versions in between.
- **metadata put -max-versions** sets how many versions to keep. When unset, KV version 2 keeps 10; older versions are removed as new ones arrive.

## Delete, undelete, destroy

These three are easy to mix up:

- **Soft delete** (`vault kv delete`) marks a version as deleted. A read returns no data, but the data is still in storage, so `vault kv undelete -versions=<n>` brings it back. By default `delete` acts on the latest version; `-versions` chooses others.
- **Destroy** (`vault kv destroy -versions=<n>`) removes the data of those versions for good. Their metadata remains and shows `destroyed` as true. You cannot undelete a destroyed version.
- **Metadata delete** (`vault kv metadata delete`) removes the secret completely: every version and all the history.

## Check-and-set

Check-and-set (CAS) protects you from two writers overwriting each other. `vault kv put -cas=0` writes only if the secret does not exist yet. `-cas=3` writes only if the current version is 3; otherwise the write fails. You can make CAS required for a secret or for the whole mount.

## Leases and KV

KV secrets have **no leases**. Vault doesn't revoke a KV secret when time passes, and there is no lease ID to renew or revoke. KV version 1 reads may show a `refresh_interval`, which is only a hint about how often a client might re-read the value. It is not a lease.

## Worked example

You write `octo-app/config` three times, so it has versions 1, 2 and 3. Version 2 had a mistake, so you soft-delete it. A day later you find you still need it, so you undelete it. Version 1 held a password that leaked, so you destroy it. `vault kv metadata get` now shows version 1 with `destroyed true`, version 2 with no `deletion_time` (the CLI shows `n/a`), and version 3 as the current version.

## Try it

1. On your dev server, write a secret twice:
   ```bash
   vault kv put -mount=secret demo/kv color=blue
   vault kv put -mount=secret demo/kv color=green
   ```
2. Read version 1 with `vault kv get -mount=secret -version=1 demo/kv`.
3. Run `vault kv delete -mount=secret demo/kv`, then `vault kv get -mount=secret demo/kv`: no data is returned.
4. Run `vault kv undelete -mount=secret -versions=2 demo/kv` and read it again.
5. Destroy version 1 and look at `vault kv metadata get -mount=secret demo/kv`.
6. Clean up: `vault kv metadata delete -mount=secret demo/kv`.

## Exam tips

- Versions, soft delete, undelete, destroy and check-and-set are **KV version 2** features. Version 1 has none of them.
- Soft delete can be undone; destroy cannot; metadata delete removes every version.
- `-version=2` or `kv-v2` makes a version 2 mount; plain `kv` is version 1.
- KV secrets have no lease ID. `refresh_interval` on version 1 is only a hint.

## Key terms

- **Version**: one saved state of a KV version 2 secret, numbered from 1.
- **Soft delete**: hiding a version so reads return no data; reversible with undelete.
- **Destroy**: removing a version's data permanently.
- **Check-and-set (CAS)**: a write that succeeds only if the current version is the one you expect.
