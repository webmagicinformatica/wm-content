# Token accessors: look up, renew and revoke without the token

A deployment tool creates a token for every job it starts and hands that token to the job. Later, a job misbehaves and you need to stop it. The tool should not have kept a copy of every token it handed out, because a store full of live tokens is a store full of keys. So how can it revoke the right one? The answer is the **token accessor**.

## What an accessor is

Every service token has an **accessor**: a second value that Vault creates with the token and that refers to it. It is returned at creation time as `token_accessor`, and it appears as `accessor` in a lookup.

Think of a car's registration number. With the number, the authorities can look up the car, check its details and stop it, without ever having its keys. An accessor works the same way. It points at a token, but it can't be used as one.

## What an accessor can and can't do

With an accessor, someone with the right permissions can:

- **Look up** the token's properties: policies, TTL, metadata and so on. The lookup does **not** include the token's ID.
- **Check capabilities**: what the token may do on a given path.
- **Renew** the token.
- **Revoke** the token.

What it can't do:

- It can't **authenticate**. Sending an accessor in `X-Vault-Token` does nothing useful.
- It can't **read secrets** or call any other endpoint as the token.
- It can't **reveal the token**. There is no way to turn an accessor back into the token.

That is why handing out accessors is far safer than handing out tokens. The link only works in one direction: from a token you can always find its accessor with a lookup, but from an accessor you can never get back to the token, not even as root.

## Why it matters

Two jobs become possible without anyone ever seeing a live token:

1. **Tracking and cleaning up.** A tool that creates tokens keeps only their accessors. When a job ends or misbehaves, it renews or revokes the token by accessor.
2. **Responding to an incident.** Vault's audit log records every request. By default the audit device hashes sensitive values with HMAC, including the token and its accessor. If you configure the audit device with `hmac_accessor=false`, accessors appear in plain text while the tokens stay hashed. Then an admin can read the log, find the accessor behind a suspicious request and revoke that token, without the token ever being written to a log.

## The commands

```bash
# create a token and note its accessor
vault token create -policy=octo-app -ttl=30m

# look it up by accessor (no token ID in the output)
vault token lookup -accessor <accessor>

# check what it may do on a path
vault token capabilities -accessor <accessor> secret/data/octo-app/hello

# renew it (the CLI calls the auth/token/renew-accessor endpoint)
vault token renew -accessor <accessor>

# revoke it
vault token revoke -accessor <accessor>
```

Each of these needs a policy that allows the matching endpoint, for example `update` on `auth/token/lookup-accessor` or `auth/token/revoke-accessor`. Root can do them all.

To see every accessor in Vault, list them:

```bash
vault list auth/token/accessors
```

This path needs `sudo` (or root), because it is a view of every token in the system.

## The same idea with curl

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" \
     --request POST \
     --data '{"accessor": "<accessor>"}' \
     http://127.0.0.1:8200/v1/auth/token/lookup-accessor | jq .data
```

The reply holds the token's properties, with the `id` field empty.

## Who has an accessor

Only **service tokens**. Batch tokens are encrypted blobs that Vault doesn't store, so there is nothing for an accessor to point to. If a scenario needs revocation by accessor, the token must be a service token.

Don't confuse token accessors with **mount accessors**. An auth method mount, such as `userpass/`, also has an accessor (`auth_userpass_...`), which you use for entity aliases. That one names a mount, not a token.

## Try it

On your dev server (`VAULT_TOKEN=root`):

1. Create a token: `vault token create -policy=octo-app -ttl=30m`. Copy `token` and `token_accessor`.
2. Run `vault token lookup -accessor <accessor>` and confirm the output has no token ID.
3. Run `vault token capabilities -accessor <accessor> secret/data/octo-app/hello` and see `read`.
4. Revoke it with `vault token revoke -accessor <accessor>`.
5. Run `vault token lookup <token>` and read the error: the token is gone. Nothing else to clean up.

## Exam tips

- An accessor can look up, check capabilities, renew (`vault token renew -accessor`) and revoke a token. It can't authenticate or reveal the token.
- A lookup by accessor doesn't return the token ID.
- `vault list auth/token/accessors` needs `sudo`.
- Batch tokens have no accessor.
- Audit devices hash accessors by default; `hmac_accessor=false` logs them in plain text for incident response.

## Key terms

- **Token accessor**: a reference to a service token that can act on it without being it.
- **`token_accessor`**: the field that returns the accessor when a token is created.
- **`hmac_accessor`**: the audit device option that controls whether accessors are hashed in the log.
- **Mount accessor**: the identifier of an auth method mount, unrelated to token accessors.
