# Vault Secrets Operator features: encrypted client cache, instant updates and secret transformation

You upgrade the Vault Secrets Operator on a Friday afternoon. The operator pod restarts, and suddenly every app with dynamic database credentials gets new ones, and every Deployment restarts at once. Or a secret is rotated in Vault, and apps keep using the old value until the next refresh. Or an app wants one `DATABASE_URL`, but Vault returns a separate username and password. Three VSO features solve these problems: the **encrypted client cache**, **instant updates** and **secret transformation**.

## Encrypted client cache

The operator holds Vault **client state**: the Vault tokens it got from logging in, and the leases of the dynamic secrets it requested. By default that state lives only in the operator's memory. When the operator restarts or is upgraded, the state is lost. The operator must log in again and request new dynamic credentials, which rotates every database user and can restart every target workload.

With the **encrypted client cache**, the operator saves this state in Kubernetes Secrets in its own namespace, **encrypted with Vault's transit secrets engine**. After a restart, it reads the cache back, decrypts it through Vault, and carries on renewing the same tokens and leases. Apps keep their credentials.

How you set it up, in outline (check the current documentation for the exact Helm values):

1. Enable the transit engine in Vault and create a key for the operator.
2. Create a Vault policy and a Kubernetes auth role that let the operator use that key to encrypt and decrypt.
3. In the Helm values, set the client cache persistence model to the encrypted mode (`controller.manager.clientCache.persistenceModel: direct-encrypted`) and point the storage encryption settings at the transit mount, key and role.

The cache is encrypted because it holds live Vault tokens: anyone who could read it in plain text could use them.

## Instant updates

A `VaultStaticSecret` is normally re-read on its `refreshAfter` interval. If you rotate a secret in Vault, apps can wait up to a full interval for the new value. **Instant updates** remove that wait: the operator listens for **Vault event notifications**, and when Vault reports that the KV secret changed, the operator syncs it straight away.

```yaml
spec:
  type: kv-v2
  mount: octo
  path: app/config
  refreshAfter: 1h
  syncConfig:
    instantUpdates: true
```

Points to know:

- Event notifications are a feature of **Vault Enterprise and HCP Vault Dedicated**, so instant updates are not available with Vault Community Edition.
- The operator's Vault role needs `read`, `list` and `subscribe` on the secret's path, with `subscribe_event_types` set (for example `["*"]`), plus `read` on `sys/events/subscribe/kv*`.
- Keep a `refreshAfter` as a fallback; the event stream is the fast path, the interval is the safety net.
- Check the current documentation for the minimum Vault and VSO versions.

## Secret transformation

Vault returns data in its own shape: a KV secret's fields, or a dynamic database secret's `username` and `password`. Many apps expect fixed keys, such as one `DATABASE_URL`. **Secret transformation** reshapes the data before the operator writes the Kubernetes Secret.

```yaml
destination:
  name: octo-db
  create: true
  transformation:
    excludes:
      - .*
    templates:
      DATABASE_URL:
        text: >-
          postgresql://{{ get .Secrets "username" }}:{{ get .Secrets "password" }}@octo-db:5432/postgres
```

- **`templates`** are Go templates. Each one becomes a key in the Kubernetes Secret. `.Secrets` holds the data read from Vault.
- **`includes`** and **`excludes`** are lists of regular expressions that keep or drop the raw fields. Here `.*` drops them all, so the Secret holds only `DATABASE_URL`.
- To reuse the same templates across many secrets, put them in a **`SecretTransformation`** resource and reference it from each destination with `transformationRefs`.

## When each feature matters

| Situation | Feature |
|---|---|
| Many dynamic credentials, and operator restarts or upgrades must not re-issue them | Encrypted client cache |
| Secrets rotated in Vault must reach apps quickly | Instant updates (Enterprise or HCP Vault Dedicated) |
| Apps need a fixed key name or format, such as a connection string | Secret transformation |

## Try it

On a test cluster with VSO and a `VaultStaticSecret` already syncing:

1. Add a `transformation` block to its `destination` with one template that joins two fields, and `excludes: [".*"]`.
2. Apply it and run `kubectl get secret <name> -o jsonpath='{.data}'` to see only your new key.
3. Remove the `transformation` block and apply again to restore the original keys.

## Exam tips

- The encrypted client cache stores the operator's tokens and leases in Kubernetes, encrypted with transit, so restarts don't revoke and re-issue dynamic credentials.
- Instant updates use `syncConfig.instantUpdates` on a `VaultStaticSecret` and depend on Vault event notifications.
- Event notifications need Vault Enterprise or HCP Vault Dedicated.
- Secret transformation uses Go templates, `includes`/`excludes`, and shared `SecretTransformation` resources.

## Key terms

- **Client cache**: the operator's saved Vault tokens and leases.
- **Event notification**: a message Vault sends when something changes, such as a KV write.
- **Instant updates**: syncing a secret as soon as Vault reports a change.
- **Secret transformation**: reshaping Vault data into the keys an app expects.
