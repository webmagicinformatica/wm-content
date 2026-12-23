# Leases: lease IDs, durations and what Vault tracks

You read `database/creds/readonly` and get a username and password. Ten minutes later the user has gone from the database, and you never deleted it. Something kept track of that credential and cleaned it up on time. That something is the **lease**.

Think of a library loan slip. The book is yours until the due date. You can ask to renew it, and the library can call it back early. A Vault lease works the same way for a secret.

## What a lease is

A lease is **metadata Vault keeps about a secret it handed out**:

- how long the secret is valid (its duration, or TTL: time to live);
- whether it can be renewed;
- which token asked for it;
- a unique **lease ID** to refer to it later.

Every dynamic secret comes with a lease, for example database credentials or cloud credentials. Service tokens also have a TTL that Vault tracks in the same way. When the lease ends, Vault acts on it.

## The lease ID

The lease ID is a path made of the engine's mount, the role and a unique suffix:

```text
database/creds/readonly/STtoS5E78Z2Sh1QzCskNArzd
```

The prefix tells you where the secret came from (`database/creds/readonly`), and the suffix identifies this one credential. **The lease ID is what you pass to renew or revoke** that credential. Because it is a path, you can also act on every lease that shares a prefix, which is how a whole role's credentials are revoked at once.

## Lease fields in a response

A read of a dynamic secret returns the lease alongside the data:

```bash
vault read database/creds/readonly
```

The table output shows `lease_id`, `lease_duration` (for example `10m`), `lease_renewable` (`true`), then `username` and `password`. In JSON (`-format=json`) the same fields are `lease_id`, `lease_duration` in seconds (for example `600`) and `renewable`.

## Where the duration comes from

The TTL is the first of these that is set:

| Level | Example | Applies to |
|---|---|---|
| Role | `default_ttl=10m`, `max_ttl=30m` on `database/roles/readonly` | Credentials from that role |
| Mount tuning | `vault secrets tune -default-lease-ttl=1h -max-lease-ttl=4h database/` | Everything under that mount |
| System default | 32 days (768h) for both default and max TTL | Everything, unless overridden |

The **default TTL** is the lease a client gets. The **max TTL** is the furthest the lease can ever be extended by renewing.

## What happens when a lease ends

- **The lease expires**: Vault revokes the secret. For the database engine, Vault connects with its admin account and drops the user.
- **The token is revoked**: every lease created with that token is revoked too. Leases are tied to the token that asked for them, so logging out an app cleans up its credentials.
- **Someone revokes the lease**: the same clean-up happens early.

## Looking up leases

Look up one lease by its ID:

```bash
vault lease lookup database/creds/readonly/STtoS5E78Z2Sh1QzCskNArzd
```

The output shows `id`, `issue_time`, `expire_time`, `last_renewal` (empty until the first renewal), `renewable` and `ttl` (the time left). The API equivalent is `PUT /v1/sys/leases/lookup` with the lease ID in the JSON body.

List the lease suffixes under a prefix:

```bash
vault list sys/leases/lookup/database/creds/readonly
```

Listing leases needs a token with `sudo` capability on `sys/leases/lookup/...`. The root token has it; an ordinary app token does not.

## KV secrets have no lease

Secrets in the KV engine are static. A read of a KV v2 secret returns an empty `lease_id`, a `lease_duration` of 0 and `renewable` false. There is nothing to renew or revoke; you change or delete the secret instead.

## Worked example

An app reads `database/creds/readonly` at 10:00 with `default_ttl=10m` and `max_ttl=30m`:

1. The lease ID is `database/creds/readonly/<suffix>`, with a duration of 10 minutes.
2. At 10:05 `vault lease lookup` shows a `ttl` of about 5 minutes.
3. If nobody renews it, at 10:10 Vault drops the database user and the lease disappears.
4. If the app's token is revoked at 10:03, the lease and the user go at 10:03.

## Try it

With the database engine and the `readonly` role from the PostgreSQL lab:

1. `vault read -format=json database/creds/readonly | jq -r .lease_id` and copy the lease ID.
2. `vault lease lookup <lease_id>` and note `ttl` and `expire_time`.
3. `vault list sys/leases/lookup/database/creds/readonly` to see its suffix in the list.
4. Clean up: `vault lease revoke <lease_id>`.

## Exam tips

- A **lease ID identifies one secret** Vault issued; it is what you renew or revoke.
- When a lease expires, Vault **revokes the secret** in the target system, not just in its own records.
- Revoking a token **revokes the leases** it created.
- TTL comes from the role, then mount tuning, then the system default of 32 days.
- **KV secrets have no lease.**

## Key terms

- **Lease**: Vault's record of a secret's duration, renewability and owner token.
- **Lease ID**: the path-shaped identifier of one lease, such as `database/creds/readonly/<suffix>`.
- **TTL**: time to live; how long until the lease ends.
- **Max TTL**: the furthest a lease can be extended.
- **Revocation**: ending a lease and removing its secret.
