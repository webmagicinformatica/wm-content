# Choosing a secrets engine for a use case

A payment team wants card numbers encrypted before they reach the database. A build server needs cloud credentials that disappear after the job. A developer wants somewhere to keep a third-party API key. Each of these is a different secrets engine. On the exam, many questions describe a need like these in a sentence or two and ask which engine fits. If you know what each engine is for, and the clue words that point to it, these become quick marks.

## Start with one question: what do you need?

Sort the need into one of five groups before you think about engine names:

1. **Keep a value you already have** (an API key, a config value) → KV.
2. **Get credentials that expire on their own** → a dynamic engine for that system.
3. **Get a certificate** → PKI or SSH.
4. **Encrypt data that is stored somewhere else** → transit.
5. **Something private to one token, or identity data** → cubbyhole or identity.

## The engines you need to know

| Need | Engine | Notes |
|---|---|---|
| Static secrets you supply: API keys, passwords, config | **KV** | Version 2 keeps a history of versions |
| Short-lived database users | **database** | Creates a user per request, with a lease; can also rotate the password of an existing user |
| Short-lived cloud credentials | **AWS**, **Azure**, **Google Cloud** | Creates cloud credentials on request, with a lease |
| Directory credentials | **LDAP** | Dynamic or rotated credentials in an LDAP directory |
| X.509 certificates, for example TLS | **PKI** | Vault acts as a certificate authority and issues certificates |
| SSH access | **SSH** | Signs SSH keys (an SSH certificate authority) or issues one-time passwords |
| Encrypt data an app stores elsewhere | **transit** | Encryption as a service; Vault does not store the data |
| Time-based one-time codes | **TOTP** | Generates or checks codes, like an authenticator app |
| Private storage for one token | **cubbyhole** | Each token sees only its own; used by response wrapping |
| Entities and groups | **identity** | Always mounted; it holds the identities behind logins |

Two engines in this table are worth a closer look.

**Transit versus KV.** Both involve sensitive data, but they work differently. KV stores the secret inside Vault. Transit never stores the data: your app sends plaintext, gets ciphertext back, and keeps the ciphertext in its own database. If the question says the data lives in a database, a file or object storage, the answer is transit.

**Dynamic engines versus KV.** You could store a database password in KV. But then someone has to create it, share it and rotate it by hand, and it lives until someone changes it. A dynamic engine creates a fresh user for each request, with a lease, and removes it when the lease ends.

## Exam clue words

| If the question says... | Think... |
|---|---|
| "credentials that expire automatically", "short-lived", "unique per application" | a dynamic engine (database, AWS, Azure, Google Cloud, LDAP) |
| "encrypt data before it is written to a database", "encryption as a service" | transit |
| "store a third-party API key", "static secret", "keep previous versions" | KV (version 2 for history) |
| "issue TLS certificates", "internal certificate authority" | PKI |
| "signed SSH certificates", "one-time SSH password" | SSH |
| "private to one token", "response wrapping" | cubbyhole |

## Enterprise-only engines

Three engines you may see in answer options need **Vault Enterprise**: **KMIP**, **Transform** (format-preserving encryption and tokenization) and **Key Management**. Check the current documentation for which licence or HCP Vault Dedicated tier includes them. If a question says Vault Community Edition, rule them out.

## Worked example: six quick scenarios

| Scenario | Engine |
|---|---|
| The billing service needs a PostgreSQL login that is removed after an hour | database |
| A CI job needs AWS credentials that expire after the job | AWS |
| octo-app must encrypt phone numbers before saving them in its own database | transit |
| The team must keep a partner's API key and see earlier values | KV version 2 |
| Internal web servers need TLS certificates from a private authority | PKI |
| Engineers should log in to servers with short-lived signed SSH certificates | SSH |

## Try it

Enable transit on your dev server at its own path and see that it stores nothing for you:

1. Enable it:
   ```bash
   vault secrets enable -path=transit-demo transit
   vault write -f transit-demo/keys/demo
   ```
2. Encrypt a value (transit expects base64-encoded plaintext):
   ```bash
   vault write transit-demo/encrypt/demo plaintext=$(echo -n "9876543210" | base64)
   ```
   The output holds a `ciphertext` that starts with `vault:v1:`. That is what your app would store.
3. Run `vault secrets list` and compare `transit-demo/` with `secret/`: only KV holds stored secrets.
4. Clean up: `vault secrets disable transit-demo/`.

## Exam tips

- Encrypting data stored in a database or elsewhere points to **transit**, not KV.
- "Expire automatically" or "unique per request" points to a **dynamic** engine.
- A static third-party API key belongs in **KV**; choose version 2 when history matters.
- **identity** and **cubbyhole** are always mounted; you don't enable them.
- KMIP, Transform and Key Management are Enterprise-only: rule them out for Community Edition.

## Key terms

- **Static secret**: a value you create and store; it does not change until someone changes it.
- **Dynamic secret**: a credential Vault creates on request, with a lease, and revokes when the lease ends.
- **Encryption as a service**: an app sends data to Vault to encrypt or decrypt; Vault keeps the keys, not the data.
- **Certificate authority (CA)**: the issuer that signs certificates; the PKI and SSH engines can act as one.
