# Cubbyhole and response wrapping

You need to give a new team member the password for a shared test account. You could paste it into chat, but then it sits in the chat history, readable by anyone who sees that message, for as long as the history lasts. You would never know if someone else read it first. Vault has a better way to hand over a secret: **response wrapping**, which is built on a small engine called the **cubbyhole**.

## The cubbyhole engine

Every Vault server has a cubbyhole engine mounted at `cubbyhole/`. It is always there, and you cannot disable it.

- Each **service token** gets its own private cubbyhole. When a token reads or writes `cubbyhole/<name>`, it only ever sees its own cubbyhole.
- **No other token can read it**, not even the root token. The root token reading `cubbyhole/note` sees the root token's own cubbyhole, not anyone else's.
- The cubbyhole is **destroyed** when its token expires or is revoked.
- Batch tokens have no cubbyhole.

```bash
vault write cubbyhole/note text="call the vendor on Monday"
vault read cubbyhole/note
```

The `default` policy lets every token use its own cubbyhole, so these commands work for any normal service token.

## Response wrapping

With response wrapping, Vault does not return a secret to you directly. Instead:

1. Vault creates a new, short-lived **wrapping token**.
2. Vault puts the full response (for example, the secret you read) into that wrapping token's **cubbyhole**.
3. Vault returns only the wrapping token.

Whoever holds the wrapping token can **unwrap** it once, which returns the original response. After that the wrapping token is gone.

You ask for wrapping by adding `-wrap-ttl` to almost any CLI command that reads or creates something, or the `X-Vault-Wrap-TTL` header in the API:

```bash
vault kv get -wrap-ttl=5m -mount=secret octo-app/config
```

The output has no secret values. It shows `wrapping_token`, `wrapping_accessor`, `wrapping_token_ttl`, `wrapping_token_creation_time` and `wrapping_token_creation_path`.

## Looking up and unwrapping

```bash
vault write sys/wrapping/lookup token=<wrapping-token>
vault unwrap <wrapping-token>
```

- `sys/wrapping/lookup` (or `vault token lookup` on the wrapping token) shows the **creation path**, the creation time and the TTL, without using up the token. Checking the creation path tells the receiver the token really came from the expected place, for example `secret/data/octo-app/config`.
- `vault unwrap` returns the original response, **once**. A second unwrap fails with an error that the token is not valid or does not exist.
- If the TTL runs out before anyone unwraps it, the wrapping token and its contents are deleted.

## Why wrapping helps

Think of a **sealed courier pouch**. The courier carries it but cannot open it, and a broken seal shows that it was opened on the way.

- **The secret itself never travels in the handover.** Only the wrapping token passes through chat, email, a CI system or a log.
- **Short-lived**: the wrapping token works only for its TTL, often minutes.
- **Single-use**: it can be unwrapped once.
- **Tamper detection**: if your unwrap fails although you never used the token, someone else unwrapped it first. Treat that as a security incident and replace the secret.

## Typical uses

- **Delivering AppRole secret IDs**: a trusted system asks for a wrapped secret ID (`vault write -wrap-ttl=60s -f auth/approle/role/octo-app/secret-id`) and passes only the wrapping token to the app, which unwraps it.
- **Handing a credential to a person**, as in the opening example.
- **Passing a secret through an untrusted system**, such as a deployment tool that should move the token but never see the secret.

## Worked example

As an operator you run `vault kv get -wrap-ttl=5m -mount=secret octo-app/config` and send Asha only the wrapping token. Asha logs in with her own account, runs `vault write sys/wrapping/lookup token=...` and sees the creation path `secret/data/octo-app/config`. She runs `vault unwrap` and gets the values. If anyone tries the same token afterwards, the unwrap fails, and if Asha's own unwrap had failed, she would know someone got there first.

## Try it

1. Write a note into your own cubbyhole: `vault write cubbyhole/try note=hello`, then `vault read cubbyhole/try`.
2. Wrap a read: `vault kv get -wrap-ttl=2m -mount=secret octo-app/hello`. Copy the `wrapping_token`.
3. Look it up: `vault write sys/wrapping/lookup token=<wrapping-token>`.
4. Unwrap it with `vault unwrap <wrapping-token>`, then run the same command again and read the error.
5. Clean up: `vault delete cubbyhole/try`. The wrapping token needs no clean-up: it is already used.

## Exam tips

- Only the token that owns a cubbyhole can read it. The root token cannot read another token's cubbyhole.
- A cubbyhole is destroyed when its token expires or is revoked.
- Response wrapping puts the response in a single-use wrapping token's cubbyhole and returns only the token.
- Benefits to recognise: the secret is not exposed in transit, the token is short-lived and single-use, and a failed unwrap reveals tampering.
- `-wrap-ttl` asks for wrapping; `vault unwrap` opens it; `sys/wrapping/lookup` shows the creation path.

## Key terms

- **Cubbyhole**: per-token private storage at `cubbyhole/`.
- **Response wrapping**: returning a response inside a wrapping token's cubbyhole instead of directly.
- **Wrapping token**: a short-lived, single-use token that holds a wrapped response.
- **Creation path**: the path whose response was wrapped; the receiver can check it before unwrapping.
