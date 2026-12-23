# Renewing and revoking leases

A long report job needs its database credential for forty minutes, but the role gives a ten-minute lease. Another day, a laptop with the reporting app's credentials is stolen, and you need every credential that app holds to stop working now. The first case is **renewal**. The second is **revocation**. Both act on lease IDs, and both are tested on the exam.

## Renewing a lease

```bash
vault lease renew -increment=20m database/creds/readonly/STtoS5E78Z2Sh1QzCskNArzd
```

- Renewal asks Vault to extend the lease. The response shows the same `lease_id` with a new `lease_duration`.
- `-increment` is a **request**, counted from now, not added to the time left. The secrets engine may give you less.
- Renewal **never goes past the max TTL**, counted from when the secret was first issued. The limit comes from the role's `max_ttl`, then the mount's max lease TTL, then the system max (32 days).
- If you ask for more than the max allows, Vault caps the lease and returns a warning that the TTL exceeded the effective max TTL.
- Only leases with `renewable` true can be renewed.
- Without `-increment`, Vault uses the default for that secret.

When the max TTL is reached, the lease cannot be extended any more. The app must read new credentials before then. In practice, Vault Agent can renew leases for an app and fetch new secrets when a lease can no longer be renewed.

## Revoking one lease

```bash
vault lease revoke database/creds/readonly/STtoS5E78Z2Sh1QzCskNArzd
```

The secrets engine removes the credential at once: the database engine drops the user. The lease is gone, so a later `vault lease lookup` of that ID returns an "invalid lease" error.

## Revoking by prefix

```bash
vault lease revoke -prefix database/creds/readonly
```

`-prefix` revokes **every lease under the path**: every credential the `readonly` role has issued that is still live. Use it after a suspected breach, or when you retire an app. A shorter prefix, such as `database/`, revokes every lease from the whole mount.

A prefix revoke **needs a token with `sudo`** on `sys/leases/revoke-prefix/...`. Ordinary app tokens should not have it.

## Forcing a prefix revoke

```bash
vault lease revoke -force -prefix database/creds/readonly
```

Normally, if the engine cannot reach the target (the database is down, or the admin password was changed outside Vault), the revoke fails and Vault keeps the leases so it can try again. `-force` (used with `-prefix`) **removes the leases from Vault even if the engine cannot revoke the credentials**. It also needs `sudo`.

This is a last resort. Vault forgets the credentials, but they may still work in the database. After a forced revoke, check the target system and remove leftover users by hand.

## API equivalents

| Action | Request |
|---|---|
| Renew | `PUT /v1/sys/leases/renew` with `{"lease_id": "...", "increment": "20m"}` |
| Revoke one | `PUT /v1/sys/leases/revoke` with `{"lease_id": "..."}` |
| Revoke by prefix | `PUT /v1/sys/leases/revoke-prefix/<prefix>` |
| Force by prefix | `PUT /v1/sys/leases/revoke-force/<prefix>` |

For example:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" --request PUT \
  --data '{"lease_id": "database/creds/readonly/STtoS5E78Z2Sh1QzCskNArzd", "increment": "20m"}' \
  $VAULT_ADDR/v1/sys/leases/renew | jq
```

A successful revoke returns HTTP 204 with no body.

## Revoking a token revokes its leases

Every lease belongs to the token that created it. `vault token revoke <token>` revokes the token, its child tokens and all of their leases. That is often the simplest way to cut off one app: revoke its token, and its database users go too.

## Worked example

`readonly` has `default_ttl=10m` and `max_ttl=30m`. An app reads credentials at 10:00.

1. At 10:01 it renews with `-increment=20m`: the lease now ends at 10:21.
2. At 10:02 it asks for `-increment=1h`: Vault caps it at the max, ending at 10:30, with a warning.
3. At 10:15 the app is retired. `vault lease revoke -prefix database/creds/readonly` drops every user the role has issued.

## Try it

With the PostgreSQL setup from the database lab:

1. `L=$(vault read -format=json database/creds/readonly | jq -r .lease_id)`
2. `vault lease renew -increment=20m "$L"` and note `lease_duration`.
3. `vault lease renew -increment=1h "$L"` and read the warning.
4. `vault lease revoke "$L"`, then `vault lease lookup "$L"` and see the invalid lease error.
5. Clean up anything left: `vault lease revoke -prefix database/creds/readonly`.

## Exam tips

- `-increment` is a request; renewal **never exceeds the max TTL**.
- `vault lease revoke <lease_id>` removes the credential **at once**.
- `-prefix` revokes **every lease under a path** and **needs sudo**.
- `-force` drops leases from Vault **even if the engine cannot revoke them**; credentials may remain. It also needs sudo.
- Revoking a token **revokes its leases** (and its child tokens' leases).

## Key terms

- **Renewal**: extending a lease, up to its max TTL.
- **Increment**: the extension a client asks for, counted from now.
- **Revocation**: ending a lease early and removing its secret.
- **Prefix revoke**: revoking every lease whose ID starts with a path.
- **Forced revoke**: removing leases from Vault without the engine's clean-up.
