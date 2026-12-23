# Final review: auth methods, policies and tokens

A question describes an app that logs in, gets a token and is refused when it reads a secret. Is the problem the auth method, the policy or the token? This review puts the key facts of all three on one page, with five traps that catch candidates who read too fast.

## Authentication methods

An auth method checks a client against a trusted source (a password, LDAP, an OIDC provider, a cloud identity, Kubernetes) and maps it to policies. **Every successful login returns a token**, and the token is what later requests carry. The token auth method is always enabled at `auth/token` and cannot be disabled. Auth methods are mounted at paths, so the same type can be enabled more than once (`auth/userpass/`, `auth/staff/`).

- **Human methods**: userpass, LDAP, OIDC, GitHub, Okta, RADIUS. People sign in interactively.
- **Machine methods**: AppRole, Kubernetes, AWS, Azure, Google Cloud, JWT for CI workload identity, TLS certificates. Workloads prove what they are.

Choose by platform identity when there is one, so there is no secret to hand out:

| Clue in the question | Auth method |
|---|---|
| Running on EC2 | AWS |
| Pods in Kubernetes | Kubernetes |
| CI pipeline with OIDC tokens | JWT |
| People with single sign-on | OIDC |
| No platform identity | AppRole |

**AppRole** has two parts. The role ID is like a username and is not secret on its own. The secret ID is like a password: short-lived, ideally single-use (`secret_id_num_uses=1`), and delivered at runtime by a trusted orchestrator, often response-wrapped.

**Identity**: an entity is one person or workload. An alias links one account in one auth method mount to that entity (one alias per mount per entity). Groups collect entities; internal groups have members you add in Vault, external groups take membership from LDAP, OIDC or GitHub teams through a group alias. Policies on the entity and its groups show up as `identity_policies` on the token.

Logging in three ways: `vault login -method=userpass username=asha` on the CLI, the method picker on the UI sign-in page, or `POST /v1/auth/userpass/login/asha` on the API, where the token is in `.auth.client_token`.

## Policies

- Vault **denies by default**: anything no policy allows is refused.
- Policies are **additive**: a token gets the union of its policies, and an explicit `deny` wins over any grant on the path it matches (across different paths, the most specific rule decides).
- The `default` policy is attached unless `no_default_policy` is set. It lets a token look up and renew itself and use its cubbyhole. It can be edited but not deleted.
- The `root` policy allows everything and can be neither edited nor deleted.
- A `path` names the API path without `/v1/`. `*` is a glob **only at the end** of a path. `+` matches **exactly one** path segment, so `kv/+/team_*` matches `kv/apps/team_blue` but not `kv/apps/x/team_blue`.
- KV v2 policies name `data/` for reads and writes and `metadata/` for listing and versions. The `vault kv` CLI hides these prefixes; policies do not.
- Capabilities: `create`, `read`, `update`, `patch`, `delete`, `list`, `sudo`, `deny`. Create is for a path that doesn't exist yet, update for one that does. `sudo` is needed on root-protected paths such as `sys/seal`, on top of `update`.
- A changed policy applies to existing tokens at their next request. A changed list of policies on a role applies only to new tokens.

## Tokens

| | Service token | Batch token |
|---|---|---|
| Prefix | `hvs.` | `hvb.` |
| Renewable | Yes | No |
| Accessor | Yes | No |
| Child tokens | Yes | No |
| Cubbyhole | Yes | No |
| Best for | Renewal, revocation, long-running clients | High volume, short-lived jobs |

- **Root token**: the root policy and no TTL. It comes from `vault operator init`, from `vault operator generate-root` (a quorum of unseal or recovery key holders) or from another root token. Use it for setup and emergencies, then revoke it.
- **Accessor**: a reference that can look up a token's properties, renew it and revoke it without exposing the token itself.
- **TTL** is the time left; **max TTL** caps the total life including renewals (the system default for both is 32 days); an **explicit max TTL** is a hard limit no renewal can pass.
- **Periodic tokens**: each renewal resets the TTL to the period, with no max TTL unless an explicit max TTL is set.
- **Orphans** have no parent, so revoking the creator doesn't revoke them. They come from `vault token create -orphan`, a token role with `orphan=true`, or a login through an auth method.
- **Use limits** (`-use-limit`, shown as `num_uses`) stop a token after a number of requests. **Token roles** (`auth/token/roles/<name>`) preset policies, orphan, period and type. A child token gets only a subset of its parent's policies unless it is made through a token role or by root.

## Five traps

1. **Batch tokens cannot be renewed.** Any option that renews one is wrong.
2. **A child cannot outlive its parent** unless it is an orphan. Revoking a parent revokes its children and their leases.
3. **`*` only at the end.** A policy path with `*` in the middle is not a glob.
4. **Policy edits apply at once** to existing tokens; no new login is needed.
5. **Login tokens start their own tree.** They are not children of whoever handed out the credentials.

## Try it

On your dev server (`VAULT_ADDR` and `VAULT_TOKEN` set):

1. Create a batch token: `vault token create -type=batch -policy=default -ttl=10m`. Copy the token, which starts with `hvb.`.
2. Try `vault token renew <batch-token>`. Vault refuses, because batch tokens are not renewable.
3. Create a periodic token: `vault token create -policy=default -period=1h`. Run `vault token lookup <token>` and find `period` and `orphan`.
4. Clean up: `vault token revoke <periodic-token>`. The batch token expires on its own after 10 minutes.

## Exam tips

- Match the scenario's clue words to an auth method before reading the options (D1).
- For a KV v2 policy question, check for `data/` or `metadata/` first, then for `*` in the middle of a path (D2).
- Read "renew", "child" and "revoke by accessor" as signals for a service token, and "thousands of short jobs" for a batch token (D3).
- When a question asks how long a token can live, look for a period or an explicit max TTL before you answer with the max TTL (D3).

## Key terms

- **Auth method**: verifies a client and maps it to policies, returning a token.
- **Entity alias**: links one account in one auth mount to an entity.
- **Accessor**: a reference to a token that can look it up, renew it and revoke it.
- **Explicit max TTL**: a hard lifetime limit that renewals cannot exceed.
- **Orphan token**: a token with no parent, not revoked with its creator.
