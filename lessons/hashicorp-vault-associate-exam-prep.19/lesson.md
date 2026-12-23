# Service tokens vs batch tokens

Picture a build system that starts thousands of short jobs every hour. Each job logs in to Vault, reads one secret and finishes within a minute. If every login writes a full token record to Vault's storage, and every expiry deletes one, Vault spends a lot of effort managing tokens that live for seconds. Now picture octo-app, a service that runs for weeks and renews its token. These two clients need different kinds of token. Vault offers two: **service tokens** and **batch tokens**.

## Service tokens: the full-featured default

Service tokens are what you get unless you ask for something else. Vault stores each one in its storage backend, which makes them flexible:

- They are **renewable** (unless created with renewal turned off).
- They can be **periodic**, renewed again and again with no maximum lifetime.
- They have an **accessor**, so an admin can look them up or revoke them without seeing the token.
- They have a **cubbyhole**, a private storage space.
- They can create **child tokens**.
- They can be revoked by hand, at any time.

The price is weight. Every service token is written to storage when it is created and removed when it expires, and that write has to be replicated to the other nodes of a cluster. At high volume, that adds up.

## Batch tokens: lightweight and fixed

A batch token is an encrypted blob. Vault does not store it. Everything Vault needs to know (policies, TTL, the parent if there is one) is sealed inside the token itself, so Vault decrypts it on each request instead of reading storage. That makes batch tokens cheap to create, even in very large numbers.

What you give up:

- **No accessor.**
- **Not renewable.** The TTL set at creation is the whole lifetime.
- **No child tokens.** A batch token can't create other tokens.
- **No cubbyhole.**
- **Can't be a root token.**
- **Can't be revoked by hand.** A batch token simply expires. If it has a parent, revoking the parent also ends it.

## Side by side

| Feature | Service token | Batch token |
|---|---|---|
| Stored in Vault's storage | Yes | No, the token is an encrypted blob |
| Renewable | Yes | No |
| Can be periodic | Yes | No |
| Has an accessor | Yes | No |
| Has a cubbyhole | Yes | No |
| Can create child tokens | Yes | No |
| Can be a root token | Yes | No |
| Revoked by hand | Yes | No, it expires |
| Cost at high volume | Heavier | Lightweight |
| Prefix | `hvs.` | `hvb.` |

## Across clusters

Vault Enterprise can run **performance replication**, where secondary clusters serve requests near their clients. A service token is valid only in the cluster that created it. An **orphan** batch token (one with no parent) can be used on the performance replicas too, because any cluster with the same keys can decrypt it. Performance replication is an Enterprise feature; on Community Edition, you have one cluster.

## How to get each type

With the token auth method, pick the type on the command line:

```bash
# a service token (the default)
vault token create -policy=octo-app -ttl=30m

# a batch token
vault token create -type=batch -policy=octo-app -ttl=30m
```

With an auth method, set `token_type` on the role. For example, an AppRole role used by thousands of short build jobs can issue batch tokens:

```bash
vault write auth/approle/role/build-job \
    token_policies=octo-app \
    token_ttl=10m \
    token_type=batch
```

`token_type` accepts `service`, `batch`, `default-service` and `default-batch`. The `default-` forms set the default but let the client ask for the other type when it logs in. Check the current documentation for which auth methods support each value.

## Choosing: the use case clues

Exam questions usually describe a situation. Look for the clues:

- "High volume", "short-lived", "thousands of jobs", "lightweight", "reduce storage load": choose **batch**.
- "Needs to renew", "runs for weeks", "creates child tokens", "revoke by accessor", "periodic": choose **service**.

Three quick examples:

1. A CI system runs 5,000 jobs a day, each under two minutes, each reading one secret: **batch**.
2. A web service runs for months and renews its token every hour: **service**, probably periodic.
3. An admin wants to revoke a token later by its accessor without having the token: **service**, because batch tokens have no accessor.

## Try it

1. On your dev server, create one of each:
   `vault token create -policy=octo-app -ttl=30m` and `vault token create -type=batch -policy=octo-app -ttl=30m`.
2. Look up each with `vault token lookup <token>`. Compare `type` and `renewable`, and see that the batch token has no accessor.
3. Note the prefixes: `hvs.` and `hvb.`.
4. Clean up: `vault token revoke <service-token>`. The batch token expires on its own after 30 minutes.

## Exam tips

- Batch tokens **can't be renewed**. This is a classic true or false question.
- Batch tokens have no accessor, no cubbyhole and no child tokens, and can't be root tokens.
- "Thousands of short-lived jobs" points to batch; "renew", "periodic" or "accessor" points to service.
- Service tokens are the default. Choose batch with `-type=batch` or `token_type=batch` on a role.
- Only orphan batch tokens work across performance replication clusters (an Enterprise feature).

## Key terms

- **Service token**: a stored, full-featured token; renewable, with an accessor and a cubbyhole.
- **Batch token**: an encrypted, unstored token with a fixed lifetime and no extra features.
- **`token_type`**: the role setting that chooses the token type an auth method issues.
- **Performance replication**: an Enterprise feature where secondary clusters serve client requests.
