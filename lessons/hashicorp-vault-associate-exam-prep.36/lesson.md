# The transit engine: encryption as a service

Imagine `octo-app` has to store customers' card numbers in its PostgreSQL database. Storing them in clear text is not acceptable, so the team decides to encrypt them. Now the hard questions start. Where does the encryption key live? Who can read it? How do you change it without breaking old records? If every developer writes their own encryption code and keeps a key in a config file, you have swapped one problem for a bigger one.

Vault's **transit secrets engine** answers those questions. It gives applications **encryption as a service**: the app sends data to Vault, Vault encrypts it with a key that never leaves Vault, and the app stores the result.

## What transit does, and what it does not do

Transit is a secrets engine like KV or the database engine, but it behaves differently:

- **It does not store your data.** Vault encrypts the data and sends the ciphertext straight back. The application keeps the ciphertext in its own database, file or message queue. Vault stores only the keys.
- **The keys stay inside Vault.** By default a transit key is not exportable. The application never sees the key, so it cannot leak it, log it or commit it to Git by mistake.
- **Access is controlled by policy.** A token needs permission on the key's encrypt or decrypt path. You can let one app encrypt and only a different service decrypt.
- **The crypto is done for you.** Developers call an API instead of choosing algorithms, nonces and modes themselves.

This is why HashiCorp calls it encryption as a service. The application owns the data; Vault owns the keys and the cryptography.

## How a request flows

1. The app authenticates to Vault and gets a token whose policy allows `update` on `transit/encrypt/octo-app`.
2. It sends the plaintext (base64-encoded) to `transit/encrypt/octo-app`.
3. Vault encrypts it with the latest version of the `octo-app` key and returns ciphertext such as `vault:v1:...`.
4. The app writes that ciphertext into its database column.
5. To read the value later, a client with permission on `transit/decrypt/octo-app` sends the ciphertext back and receives the plaintext.

If an attacker copies the database, they get only ciphertext. Without access to Vault and the right policy, it is useless to them.

## What else transit can do

| Operation | Path | Use |
|---|---|---|
| Encrypt and decrypt | `transit/encrypt/<key>`, `transit/decrypt/<key>` | Protect sensitive fields such as card numbers or national IDs |
| Sign and verify | `transit/sign/<key>`, `transit/verify/<key>` | Prove who produced a message, with an asymmetric key |
| HMAC | `transit/hmac/<key>` | Check that data has not been changed |
| Hash | `transit/hash` | Get a hash such as SHA-256 of some input |
| Random bytes | `transit/random` | Get high-quality random data |
| Data keys | `transit/datakey/plaintext/<key>` | Envelope encryption of large files |

## Key types

When you create a key you can choose its type. If you don't, Vault uses **`aes256-gcm96`**, AES with a 256-bit key in GCM mode. That is the default and the one to remember for the exam.

| Type | Kind | Typical use |
|---|---|---|
| `aes256-gcm96` (default) | Symmetric | Encrypt and decrypt |
| `chacha20-poly1305` | Symmetric | Encrypt and decrypt |
| `ed25519` | Asymmetric | Sign and verify |
| `ecdsa-p256` | Asymmetric | Sign and verify |
| `rsa-2048` | Asymmetric | Sign and verify, and encrypt and decrypt |

Vault supports more types than these, for example larger RSA and ECDSA sizes. Check the current documentation for the full list.

## Large data: envelope encryption with data keys

Sending a 2 GB backup file through Vault's API would be slow and wasteful. For large data, transit offers **data keys**. You call `transit/datakey/plaintext/<key>` and Vault returns two things: a new random data key in plaintext, and the same data key encrypted with your transit key. Your app encrypts the file locally with the plaintext data key, then throws that plaintext key away and stores the encrypted data key next to the file. To decrypt, the app asks Vault to decrypt the small data key, not the whole file. This pattern is called **envelope encryption**. If you don't want the plaintext data key returned at all, `transit/datakey/wrapped/<key>` returns only the encrypted copy.

## Convergent encryption in one line

Normally the same input encrypts to a different ciphertext every time; with **convergent encryption** (a derived key plus a `context` on each request) the same input gives the same ciphertext, so you can search an encrypted column for an exact match.

## Worked example

```bash
vault secrets enable transit
vault write -f transit/keys/octo-app
vault read transit/keys/octo-app
```

The first command mounts the engine at `transit/`. The second creates a key named `octo-app`; `-f` sends the write with no data, so Vault uses the defaults. The read shows details such as `type` set to `aes256-gcm96`, `exportable` set to `false` and `latest_version` set to `1`. Encrypting and decrypting with this key comes next.

## Try it

On your lab dev server (`VAULT_ADDR` and `VAULT_TOKEN` set):

1. Enable the engine: `vault secrets enable transit`.
2. Create a key: `vault write -f transit/keys/octo-app`.
3. Read it with `vault read transit/keys/octo-app` and find `type` and `exportable`.
4. Ask transit for a hash: `vault write transit/hash/sha2-256 input=$(echo -n 'hello' | base64)`. The `sum` field is the SHA-256 hash, and Vault stored nothing.
5. Clean up: `vault secrets disable transit`. This deletes the key; the labs create it again.

## Exam tips

- Transit **does not store** the data it encrypts. The application stores the ciphertext.
- When a question asks which engine protects sensitive data kept in an application's database, the answer is **transit**.
- The default key type is **`aes256-gcm96`**. Keys are **not exportable** by default.
- Transit can also sign and verify, compute HMACs, hash and generate random bytes.
- For large files, think **data keys** and envelope encryption, not sending the file to Vault.

## Key terms

- **Transit secrets engine**: Vault's encryption as a service engine; encrypts, decrypts, signs and hashes data without storing it.
- **Ciphertext**: encrypted data, which transit returns as `vault:v<N>:...`.
- **Exportable**: a key setting; when false (the default), the key can never leave Vault.
- **Data key**: a key generated by transit for an app to encrypt large data locally.
- **Envelope encryption**: encrypting data with a data key, and the data key with a key-encrypting key, here the transit key.
- **Convergent encryption**: a mode where the same input and context always give the same ciphertext.
