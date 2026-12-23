# The root token: when to use it, how to revoke it and how to make a new one

You have just initialised a new Vault cluster. Along with the unseal keys, `vault operator init` printed one more line: an initial root token. With it, you can do anything in Vault. That is exactly why it should not exist for long. Understanding the root token's whole life, from creation to revocation and, if needed, to a new one made by a group of key holders, is part of the exam's token objective.

## What makes a root token special

A root token is a token with the **`root` policy** attached. That policy is built in and can't be changed. It allows every operation on every path, including the ones that need `sudo`.

A root token also has **no TTL**. A lookup shows `ttl 0s`, `expire_time` empty and `path auth/token/root`. Root tokens are the only tokens that can be set to never expire without any renewal. So a root token that leaks stays dangerous until someone revokes it.

## Where root tokens come from

There are exactly three ways to get one:

1. **`vault operator init`**: initialising Vault returns the initial root token, together with the unseal keys (or recovery keys with auto-unseal).
2. **`vault operator generate-root`**: a quorum of unseal key holders (or recovery key holders) creates a new one together.
3. **Another root token**: a root token can create another root token with `vault token create -policy=root`.

Vault's documentation is clear that these are the only three ways, so no auth method login ever returns a root token.

## When to use it

HashiCorp's guidance is short: use a root token for the work that nothing else can do yet, then revoke it.

- **Initial setup**: enable the first auth methods, write the first admin policies, and set up an admin login (for example a userpass or OIDC login with an admin policy). After that, people use their own logins.
- **Emergencies**: when the normal admin logins are broken or locked out, for example after an auth method was misconfigured.

For daily administration, use a named admin login with a policy that allows what the admin needs. That way the audit log shows who did what, and the token expires on its own.

## How to revoke it

When the setup is done, revoke the root token like any other token:

```bash
# revoke a specific token
vault token revoke hvs.EXAMPLEroottoken

# or, while VAULT_TOKEN holds the root token, revoke the token you are using
vault token revoke -self
```

After that, requests with it fail with a permission denied error, and a lookup reports a bad token.

## Making a new root token with generate-root

Suppose all root tokens are revoked, which is the healthy state, and the admin logins are broken. You need a root token again. Vault does not let any one person mint one. Instead, `vault operator generate-root` asks a **quorum** of key holders to take part, the same threshold as for unsealing (or for recovery keys with auto-unseal).

The flow with a one-time password (OTP):

```bash
# 1. One operator starts the process. Vault prints a nonce and an OTP.
vault operator generate-root -init

# 2. Each key holder in turn provides their unseal key (the CLI prompts for it).
vault operator generate-root -nonce=<nonce>

# 3. When the threshold is reached, Vault prints an encoded token.
#    Decode it with the OTP from step 1.
vault operator generate-root -decode=<encoded-token> -otp=<otp>
```

Some points to understand:

- The **nonce** identifies this one generation attempt, so key holders can confirm they are joining the right one.
- The new token is returned **encoded**. Only the person with the OTP can decode it. Instead of an OTP, you can give a **PGP key** with `-pgp-key` at `-init`, so the result is encrypted for one person's key.
- `vault operator generate-root -status` shows progress, and `-cancel` abandons an attempt.
- With auto-unseal, Vault has **recovery keys** instead of unseal keys. Recovery keys can't unseal Vault, but they are what generate-root uses.

When the emergency is over, revoke the new root token too.

## Dev servers and the root token

A dev server prints its root token on start-up, and you can even choose its value, as the labs do with `VAULT_DEV_ROOT_TOKEN_ID=root`. That convenience, along with storing everything in memory and starting unsealed, is why dev mode is for learning only and never for real secrets.

## Try it

On your dev server (`VAULT_TOKEN=root`):

1. Run `vault token lookup` and confirm `policies [root]` and `ttl 0s`. Here `path` shows `auth/token/create`, because the dev server creates its root token with the ID you chose; the initial root token from `vault operator init` shows `auth/token/root`.
2. Create a second root token: `vault token create -policy=root`. Copy the `token` value.
3. Look it up with `vault token lookup <new-token>` and see the `root` policy.
4. Clean up: `vault token revoke <new-token>`, then look it up again and read the error.

Don't revoke the dev server's own `root` token: the labs use it. If you do, run `docker rm -f vault-lab` and start the dev server again.

## Exam tips

- A root token has the `root` policy and no TTL. It can do anything.
- Root tokens come from `vault operator init`, `vault operator generate-root`, or another root token. No auth method returns one.
- Use it for initial setup and emergencies, then revoke it with `vault token revoke`.
- `generate-root` needs a quorum of unseal key holders (or recovery key holders with auto-unseal), and the result is encoded with an OTP or a PGP key.
- Batch tokens can never be root tokens.

## Key terms

- **Root policy**: the built-in policy that allows everything; it can't be changed.
- **Initial root token**: the root token printed by `vault operator init`.
- **`vault operator generate-root`**: the quorum process that creates a new root token.
- **Nonce**: the identifier of one generate-root attempt.
- **OTP**: the one-time password used to decode the new root token.
