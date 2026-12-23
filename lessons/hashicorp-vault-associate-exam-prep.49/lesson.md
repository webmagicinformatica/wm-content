# Final review: leases, secrets engines and encryption as a service

A database password leaks from a build log. Can you make it stop working within a minute, and would every other app keep its own credentials? If the password came from a dynamic secrets engine, yes. This review gathers the facts on leases, secrets engines and the transit engine, and ends with five traps.

## Leases

Every dynamic secret and every service token comes with a **lease**: metadata with a duration and whether it can be renewed.

- The **lease ID** is a path with the engine, the role and a unique suffix, such as `database/creds/readonly/<id>`. It is what you renew or revoke.
- A response shows `lease_id`, `lease_duration` and `lease_renewable`. The duration comes from the role, the mount's tuning or the system default.
- When a lease expires, Vault revokes the secret: for the database engine, it drops the database user.
- **Renew**: `vault lease renew -increment=1h <lease_id>`. The increment is a request; the engine may shorten it, and renewal never goes past the role's or the mount's max TTL.
- **Revoke one**: `vault lease revoke <lease_id>` removes the credential at once.
- **Revoke by prefix**: `vault lease revoke -prefix database/creds/readonly` revokes every lease under the path, for example after a breach. It needs `sudo`.
- **Force**: `-force` with `-prefix` removes the leases from Vault even if the engine cannot revoke them. It also needs `sudo`, and it can leave credentials behind in the target system, so it is a last resort.
- Revoking a token revokes its leases too.
- API equivalents: `PUT /v1/sys/leases/renew`, `PUT /v1/sys/leases/revoke`, `PUT /v1/sys/leases/revoke-prefix/<prefix>`.

## Secrets engines

A secrets engine stores, generates or encrypts data. Vault routes each request by path prefix to the engine mounted there, and each mount is isolated from the others. The same engine type can be mounted at several paths (`team-a/`, `team-b/`), which is how you separate teams on Community Edition, since namespaces need Enterprise.

| Clue in the question | Engine |
|---|---|
| Store a third-party API key | KV |
| Credentials that expire automatically | Database, AWS, Azure, Google Cloud |
| Encrypt data before it is written to a database | Transit |
| Issue X.509 certificates | PKI |
| Per-token private storage | Cubbyhole |

**Static vs dynamic**: static secrets are created by people, long-lived and shared. Dynamic secrets are generated on request, unique per client and revoked when the lease ends, so a leak expires on its own and one client can be revoked without touching the others.

**KV v1 vs v2**: v1 keeps one value per path with no history. v2 adds versions, metadata, soft delete, undelete, destroy and check-and-set. Soft delete can be undone; destroy removes a version's data for good.

**Enable an engine** three ways:

```bash
# CLI
vault secrets enable -path=octo kv-v2
vault secrets list

# API (here, a second mount at octo-api)
curl --header "X-Vault-Token: $VAULT_TOKEN" --request POST \
  --data '{"type":"kv","options":{"version":"2"}}' \
  $VAULT_ADDR/v1/sys/mounts/octo-api
```

In the UI it is Secrets engines > Enable new engine. Disabling an engine revokes its secrets and deletes its data, with no undo.

**Reading KV v2 over the API**: `GET /v1/secret/data/<path>` returns the values in `.data.data` and the version details in `.data.metadata`. KV v1 returns the values directly in `.data`.

**Cubbyhole** is each service token's private storage. No other token, not even root, can read it, and it is destroyed with the token.

**Response wrapping** puts a response in the cubbyhole of a new single-use wrapping token: `vault kv get -wrap-ttl=5m -mount=secret octo-app/hello` returns only that token, and `vault unwrap <token>` returns the secret once. If an unwrap fails because the token was already used, someone else got there first.

## Transit: encryption as a service

- Transit encrypts and decrypts for apps but **does not store the data**. The app keeps the ciphertext in its own database, and the keys stay in Vault.
- Plaintext must be **base64-encoded**: `vault write transit/encrypt/octo-app plaintext=$(echo -n 'hello' | base64)`.
- Ciphertext looks like `vault:v1:...`: the prefix, the **key version**, then the encrypted data.
- Decrypt returns **base64**, which you decode with `base64 --decode`.
- `vault write -f transit/keys/octo-app/rotate` adds a new key version. New encryptions use it; old ciphertext still decrypts.
- `vault write transit/rewrap/octo-app ciphertext=vault:v1:...` re-encrypts with the latest version without showing the plaintext.
- `min_decryption_version` in `transit/keys/<name>/config` stops older versions from decrypting.
- `update` on `transit/encrypt/<name>` without `transit/decrypt/<name>` lets an app encrypt but not decrypt. The default key type is `aes256-gcm96`.

## Five traps

1. **KV secrets have no lease.** There is nothing to renew or revoke.
2. **Disabling an engine deletes its data.** There is no undo.
3. **Decrypt returns base64**, not readable text.
4. **Rotation doesn't re-encrypt old data.** Use rewrap for that.
5. **A wrapping token is single-use.** A second unwrap fails.

## Try it

On your dev server:

1. `vault secrets enable transit`, then `vault write -f transit/keys/review-key`.
2. `vault write transit/encrypt/review-key plaintext=$(echo -n 'card-4111' | base64)`. Note the `vault:v1:` prefix.
3. `vault write -f transit/keys/review-key/rotate`, then decrypt the old ciphertext with `vault write -field=plaintext transit/decrypt/review-key ciphertext=<ciphertext> | base64 --decode`. It still works.
4. Clean up: `vault write transit/keys/review-key/config deletion_allowed=true`, then `vault delete transit/keys/review-key`. If you enabled transit only for this, run `vault secrets disable transit`.

## Exam tips

- "Revoke everything one role issued" means `vault lease revoke -prefix`, and the token needs `sudo` (D4).
- Renewal answers that go past the max TTL are wrong (D4).
- For any engine choice, find the clue word first: static, expiring, encrypt, certificate (D5).
- Transit questions often turn on base64 or on what rotation leaves alone (D6).

## Key terms

- **Lease ID**: the path you use to renew or revoke a dynamic secret.
- **Prefix revoke**: revoking every lease under a path.
- **Response wrapping**: handing over a single-use token instead of the secret.
- **Rewrap**: re-encrypting ciphertext with the newest key version.
- **min_decryption_version**: the oldest key version allowed to decrypt.
