# Tokens: what a token carries and how to inspect it

Asha logs in to Vault with her username and password. The app octo-app logs in with a role ID and a secret ID. Both get something back that looks like a long random string. That string is a **token**, and from that moment on, Vault doesn't care how they logged in. Every request they make is judged by the token alone. If you can read a token's properties, you can answer most "why was this allowed" or "why was this denied" questions, and a good share of the exam's token questions.

## Tokens are the core of authentication

Vault has many auth methods: userpass, AppRole, Kubernetes, cloud IAM and more. They all end the same way. A successful login creates a token and returns it to the client. The client then sends that token with every request, in the `X-Vault-Token` header or through the CLI's `VAULT_TOKEN` variable.

The **token auth method** is special. It is always enabled at `auth/token/`, it can't be disabled, and it can create tokens directly, without any other login. That is what `vault token create` uses. The root token you used on the dev server is also a token, just one with unusual powers.

So an auth method answers "who are you", and the token it returns carries the answer "what may you do, and for how long".

## What a token carries

Every token has a set of properties that Vault stores with it (or, for batch tokens, inside it):

- **Policies**: the names of the policies attached to the token. Most tokens also get the `default` policy.
- **TTL**: its time to live, how long it stays valid before Vault revokes it.
- **Renewable**: whether its TTL can be extended.
- **Use limit** (`num_uses`): how many requests it may make. `0` means no limit.
- **Metadata**: key-value pairs, for example the username that logged in.
- **Creation path**: where it was made, such as `auth/token/create` or `auth/userpass/login/asha`.
- **Type**: `service` or `batch`.

## Reading a token with `vault token lookup`

`vault token lookup` with no argument looks up the token you are using now (the "self" lookup, which the `default` policy allows). With a token as the argument, it looks up that token instead, which needs permission on `auth/token/lookup`.

```bash
vault token lookup
vault token lookup hvs.EXAMPLEtokenvalue
```

Here is a trimmed lookup of a service token created with the `octo-app` policy and a 30 minute TTL. Values are illustrative.

```text
Key                 Value
---                 -----
accessor            EXAMPLEaccessor1234
creation_ttl        30m
display_name        token
entity_id           n/a
explicit_max_ttl    0s
num_uses            0
orphan              false
path                auth/token/create
policies            [default octo-app]
renewable           true
ttl                 29m12s
type                service
```

The fields the exam asks about:

| Field | What it tells you |
|---|---|
| `type` | `service` or `batch` |
| `ttl` | time left right now; it counts down |
| `creation_ttl` | the TTL the token was given when it was made |
| `explicit_max_ttl` | a hard limit that renewal can never pass; `0s` means none is set |
| `num_uses` | requests left; `0` means unlimited |
| `orphan` | `true` if the token has no parent |
| `period` | appears for periodic tokens; each renewal resets the TTL to this value |
| `policies` | policies attached to the token itself |
| `identity_policies` | extra policies that come from the token's entity and groups, when there are any |
| `accessor` | a reference to the token that can look it up or revoke it without the token itself |
| `entity_id` | the identity entity behind the token, if any |

Two of these deserve a second look. `ttl` and `creation_ttl` differ because one is a countdown and the other is a record of the start. And `policies` together with `identity_policies` is what Vault actually checks: a token's power is the union of both lists.

A lookup also shows `id` (the token itself, so treat lookups of other tokens as sensitive), `meta`, `creation_time`, `issue_time` and `expire_time`. The root token shows the `root` policy, a TTL of `0s` and no expiry time.

## Token prefixes

In current Vault, the first characters of a token tell you its kind:

- `hvs.` is a service token.
- `hvb.` is a batch token.
- `hvr.` is a recovery token, used only in Vault's recovery mode.

The prefix helps you, and secret-scanning tools, recognise a Vault token in a log or a code repository.

## Every service token has a cubbyhole

A service token gets its own **cubbyhole**: a private storage space at the path `cubbyhole/`. Only that token can read or write it. Not even a root token can see another token's cubbyhole. When the token expires or is revoked, its cubbyhole is destroyed with it. Batch tokens have no cubbyhole. You will meet the cubbyhole again with response wrapping.

```bash
vault write cubbyhole/note text="only this token can read me"
vault read cubbyhole/note
```

## Try it

On your dev server (`VAULT_ADDR=http://127.0.0.1:8200`, `VAULT_TOKEN=root`):

1. Run `vault token lookup` and note `policies [root]` and `ttl 0s`. On the dev server `path` is `auth/token/create`, because the dev server creates its root token with the ID you chose; a root token from `vault operator init` shows `auth/token/root`.
2. Create a token: `vault token create -policy=octo-app -ttl=30m`. Copy the `token` and `token_accessor` values.
3. Look it up with `vault token lookup <token>`. Check `type`, `ttl`, `creation_ttl`, `num_uses` and `policies`.
4. Run the lookup again a minute later and watch `ttl` drop while `creation_ttl` stays the same.
5. Clean up: `vault token revoke <token>`.

## Exam tips

- Every auth method login ends in a token. The token auth method is always on and creates tokens directly.
- In a lookup, `num_uses 0` means unlimited uses, not zero uses left.
- `ttl` is the time remaining; `creation_ttl` is what the token started with.
- `hvs.` means service, `hvb.` means batch. Batch tokens have no accessor and no cubbyhole.
- A token's effective policies are `policies` plus `identity_policies`.

## Key terms

- **Token**: the credential Vault checks on every request, carrying policies and a lifetime.
- **Token auth method**: the built-in method at `auth/token/` that creates and manages tokens.
- **`vault token lookup`**: shows a token's properties; with no argument, your own token.
- **Accessor**: a reference to a token that can act on it without revealing it.
- **Cubbyhole**: a private space per service token, destroyed with the token.
