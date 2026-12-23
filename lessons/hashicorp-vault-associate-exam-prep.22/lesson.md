# Time to live: TTL, max TTL, renewal and periodic tokens

Octo-app logs in at nine in the morning and gets a token with a one hour TTL. At ten, will it still work? What if it renews? Can it renew forever? And what about a service that must run for months on a single token? The answers depend on four settings: the **TTL**, the **max TTL**, the **explicit max TTL** and the **period**. Get them straight and you can predict exactly when any token expires.

## TTL: the countdown

A token's **time to live (TTL)** is how long it stays valid, counted from its creation or from its last renewal. A lookup shows the time left in `ttl` and the starting value in `creation_ttl`.

When the TTL reaches zero, Vault **revokes** the token. Everything tied to it goes too: the leases of the secrets it read (for example dynamic database credentials) and its child tokens. Nobody has to clean up by hand.

Where the TTL comes from:

- `-ttl` on `vault token create`;
- `token_ttl` on an auth method role, such as the `octo-app` AppRole role;
- otherwise the default TTL of the auth method mount, which falls back to the system default, `default_lease_ttl`. The system default is **32 days (768h)**.

## Max TTL: the ceiling on renewals

A token can be **renewed**, which restarts its countdown. But renewal has a ceiling, the **max TTL**: the longest total life the token can have, counted from its creation and including every renewal.

The max TTL comes from, in order of precedence:

- `token_max_ttl` on the auth method role;
- the auth method mount's `max_lease_ttl` (set with `vault auth tune -max-lease-ttl=...`);
- the system default `max_lease_ttl`, also **32 days (768h)**.

## Renewing a token

```bash
# renew the token you are using
vault token renew

# renew another token and ask for 1 hour from now
vault token renew -increment=1h <token>
```

`-increment` asks for a new TTL measured from now. It is a request, not a promise. Vault grants the increment or the time left until the max TTL, whichever is shorter. Renewal **never** pushes a token past its max TTL. When Vault cuts a request short, the response includes a warning that the TTL was capped.

### A worked timeline

A token has a 1 hour TTL and a 4 hour max TTL.

| Time | Action | New expiry |
|---|---|---|
| 0:00 | created | 1:00 |
| 0:55 | renewed, 1 hour | 1:55 |
| 1:50 | renewed, 1 hour | 2:50 |
| 2:45 | renewed, 1 hour | 3:45 |
| 3:40 | renewed, 1 hour asked | 4:00, capped by the max TTL |
| 4:00 | expires | revoked |

After 4:00 no renewal helps. The client must log in again and get a new token.

## Explicit max TTL: a hard limit on one token

An **explicit max TTL** is a hard limit set on the token itself, with `-explicit-max-ttl` on `vault token create` or `token_explicit_max_ttl` on a role. Renewals can never go past it. If the mount or system max TTL is shorter, that shorter limit still applies. The explicit max TTL is useful when you want one token to have a firm end, whatever else is configured.

A lookup shows it as `explicit_max_ttl`. A value of `0s` means none is set.

## Periodic tokens: renew forever, if you keep renewing

Some clients really do run for months: a database proxy, a long-lived agent, a monitoring daemon. Logging in again and again would be awkward. A **periodic token** solves this.

A periodic token has a **period** instead of a fixed max TTL. Each renewal resets its TTL to the period. There is **no max TTL**, so as long as the client renews within each period, the token lives on. If the client stops renewing, for example because it crashed, the token expires within one period.

```bash
# create a periodic token (needs root or sudo on auth/token/create)
vault token create -policy=octo-app -period=24h
```

You can also make periodic tokens through a role: `token_period` on an auth method role or a token role. That is how most apps get them, because creating one directly with `-period` needs `sudo` or root.

One exception: if a periodic token also has an **explicit max TTL**, that limit still applies, and the token dies when it is reached.

## The impact of TTL choices

- **Short TTLs** limit the damage of a leaked token. A stolen token that expires in 15 minutes is a much smaller problem than one that lives for 32 days.
- **TTLs that are too short** mean more renewals and more logins, which add load on Vault and more chances for a client to fail.
- Choose the shortest TTL the client can comfortably renew, and use a max TTL or explicit max TTL to force fresh logins now and then.

## Try it

On your dev server (`VAULT_TOKEN=root`):

1. `vault token create -policy=octo-app -ttl=2m -explicit-max-ttl=5m` and copy the token.
2. `vault token lookup <token>`: note `ttl` and `explicit_max_ttl`.
3. After about a minute and a half, `vault token renew -increment=4m <token>` and read the capped TTL and the warning.
4. `vault token create -policy=octo-app -period=2m`, renew it with `vault token renew <token>` and see `ttl` go back to about 2 minutes.
5. Clean up: `vault token revoke <token>` for each token.

## Exam tips

- Renewal never goes past the max TTL or the explicit max TTL; Vault caps it and warns.
- The system default TTL and max TTL are both 32 days (768h).
- A periodic token's TTL resets to the period on each renewal, with no max TTL unless an explicit max TTL is set.
- When a token expires, its leases and child tokens are revoked too.
- `-increment` is measured from now, not added to the time left.

## Key terms

- **TTL**: how long a token stays valid from creation or the last renewal.
- **Max TTL**: the longest total life a token can reach through renewals.
- **Explicit max TTL**: a hard limit set on a single token or role.
- **Period**: the TTL a periodic token returns to at each renewal.
- **Increment**: the TTL a renewal asks for, measured from now.
