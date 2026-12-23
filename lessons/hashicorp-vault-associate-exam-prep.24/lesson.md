# Creating tokens for a need: policies, use limits, roles and the token auth method

Three requests land on your desk on the same day. The CI team wants a token for a pipeline job that reads one secret. The platform team wants a token for a daemon that will run for months. And the security team wants an emergency admin token that can't quietly live forever. All three come from the same command, `vault token create`. What differs is the flags. This topic puts together everything about tokens so far and turns it into choices.

## The flags that shape a token

| Flag | What it sets |
|---|---|
| `-policy` | a policy to attach; repeat it for several |
| `-ttl` | the starting TTL |
| `-explicit-max-ttl` | a hard limit renewals can never pass |
| `-period` | makes a periodic token: each renewal resets the TTL to this value |
| `-use-limit` | how many requests the token may make (`num_uses`) |
| `-type` | `service` (the default) or `batch` |
| `-orphan` | no parent, so it survives its creator |
| `-renewable` | `false` makes a token that can't be renewed |
| `-display-name` | a readable name, shown in lookups and audit logs |
| `-metadata` | `key=value` pairs; repeat for several |
| `-role` | create the token through a token role |

The result shows `token`, `token_accessor`, `token_duration`, `token_renewable` and `token_policies`. Add `-field=token` to print only the token, which is handy in scripts.

## A child can't get more than its parent

When a normal token creates a child, the child's policies must be a **subset** of the parent's. If your token has `default` and `octo-app`, you can create a child with `octo-app`, but not one with `admin`. Vault refuses the request. Otherwise any token able to create tokens could escalate its own power.

There are two exceptions:

- A **root token** can create a token with any policies.
- A **token role** with `allowed_policies` can hand out the policies in its list, whatever the caller holds.

## Token roles

A **token role** is a saved recipe for tokens, stored under `auth/token/roles/<name>`. It fixes the settings so callers can't change them, and it lets a caller hand out policies it doesn't hold itself.

```bash
vault write auth/token/roles/ci-job \
    allowed_policies=octo-app \
    orphan=true \
    renewable=false \
    token_type=batch

vault token create -role=ci-job -policy=octo-app -ttl=15m
```

A role that issues batch tokens must set `renewable=false`. Roles are renewable by default and batch tokens can't be renewed, so without it Vault rejects the role.

Useful role settings include `allowed_policies`, `disallowed_policies`, `orphan`, `renewable`, `token_period`, `token_explicit_max_ttl`, `token_num_uses` and `token_type`. To use a role, a caller needs `update` on `auth/token/create/<role-name>`. Check the current documentation for the full list of role parameters.

## Use limits

A **use limit** makes a token stop working after a number of requests. Every request made with the token counts as a use. When the last use is spent, Vault revokes the token. A lookup shows the uses left in `num_uses`; `0` means unlimited.

```bash
vault token create -policy=octo-app -use-limit=2 -ttl=10m
```

Use limits suit one-off jobs: a script that reads one secret and exits, or a token you hand to someone for a single task. Combine them with a short TTL, so an unused token still expires.

## Matching needs to settings

**A CI job.** It runs for minutes and reads one or two secrets. Give it a short TTL and either a **batch** token (cheap at high volume) or a **use limit**:

```bash
vault token create -type=batch -policy=octo-app -ttl=15m
```

At scale, use a role (an AppRole role with `token_type=batch`, or a token role like `ci-job`) instead of creating tokens by hand.

**A long-running daemon.** It runs for months and must not break when the person who set it up leaves. Give it a **periodic**, **orphan** service token. It renews within each period and lives as long as it keeps renewing:

```bash
vault token create -orphan -period=24h -policy=octo-app -display-name=octo-worker
```

Both `-orphan` and `-period` need `sudo` or root here. A token role with `orphan=true` and `token_period=24h` lets an automation tool do the same without `sudo`.

**A break-glass admin.** An emergency token for an admin when normal logins fail. It should be powerful but short-lived, with a hard end that renewals can't move:

```bash
vault token create -policy=admin -ttl=1h -explicit-max-ttl=2h -display-name=break-glass
```

Here `admin` stands for whatever admin policy you have written. Revoke the token as soon as the work is done.

## Try it

On your dev server (`VAULT_TOKEN=root`):

1. Create a token for a CI job: `vault token create -type=batch -policy=octo-app -ttl=15m`. Look it up and check `type batch`.
2. Create a use-limited token: `vault token create -policy=octo-app -use-limit=2 -ttl=10m -field=token`. Run `vault token lookup <token>` (as root) and read `num_uses 2`.
3. See the subset rule. Give a parent permission to create tokens, then ask for a policy it doesn't hold:
   `vault policy write token-maker - <<< 'path "auth/token/create" { capabilities = ["create", "update"] }'`, then
   `vault token create -policy=token-maker -policy=octo-app -ttl=10m -field=token`, then
   `VAULT_TOKEN=<parent> vault token create -policy=admin` and read the error: the child can't have a policy the parent lacks.
4. Clean up: `vault token revoke` each service token and run `vault policy delete token-maker`. Batch tokens expire on their own.

## Exam tips

- A child token's policies must be a subset of its parent's, unless it is created by root or through a token role's `allowed_policies`.
- `-use-limit` sets `num_uses`; the token is revoked after its last use.
- A daemon calls for a periodic token, often orphan; a CI job for a short TTL with a batch token or use limit; a break-glass admin for a short TTL and an explicit max TTL.
- Token roles live at `auth/token/roles/<name>` and are used with `vault token create -role=<name>`.

## Key terms

- **Token role**: a saved recipe for tokens under `auth/token/roles/`.
- **`allowed_policies`**: the policies a token role may hand out.
- **Use limit (`num_uses`)**: the number of requests a token may make before it is revoked.
- **Display name**: a readable label for a token in lookups and audit logs.
- **Break-glass token**: a short-lived emergency admin token.
