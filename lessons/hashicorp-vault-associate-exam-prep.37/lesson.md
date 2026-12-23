# Encrypt and decrypt: base64, ciphertext and key versions

A developer on the `octo-app` team tries transit for the first time. They type `vault write transit/encrypt/octo-app plaintext=4111111111111111` and get an error, or worse, a ciphertext that decrypts to something they don't recognise. Transit is simple to use, but it has two habits you must know: it expects **base64** going in, and it gives **base64** back when you decrypt. Once you know those, and how to read a `vault:v1:` string, encrypting and decrypting is two commands.

## Set up the engine and a key

```bash
vault secrets enable transit
vault write -f transit/keys/octo-app
```

The first command mounts the transit engine at `transit/`. The second creates an encryption key named `octo-app` with the default type, `aes256-gcm96`. The `-f` flag (force) lets `vault write` send a request with no data.

## Why plaintext must be base64

Transit can encrypt any bytes: a card number, a PDF or an image. Vault's API speaks JSON, and JSON cannot carry raw binary data safely. So transit asks you to **base64-encode the plaintext** before you send it. Base64 is an encoding, not encryption: anyone can reverse it. It only makes the bytes safe to carry inside JSON.

```bash
echo -n '4111 1111 1111 1111' | base64
```

The `-n` matters. Without it, `echo` adds a newline, and the newline becomes part of what you encrypt. The output is `NDExMSAxMTExIDExMTEgMTExMQ==`. (`4111 1111 1111 1111` is a well-known test card number, not a real one.)

## Encrypt

```bash
vault write transit/encrypt/octo-app \
  plaintext=$(echo -n '4111 1111 1111 1111' | base64)
```

Vault returns a `ciphertext` field, for example:

```text
vault:v1:3QQ6iE27I7mgco59GGgU2hskm3n2gTsaC1/qsmzG1AQ15AX239GkF7JfhvyPLiA=
```

Your value will be different, and it changes every time you run the command, even for the same input. Transit uses a fresh random nonce for each encryption, so two ciphertexts of the same card number don't look alike. Current Vault versions also return a `key_version` field.

## Read the ciphertext

| Part | Example | Meaning |
|---|---|---|
| Prefix | `vault` | This value was encrypted by Vault's transit engine |
| Key version | `v1` | Which **version of the key** encrypted it |
| Data | `3QQ6iE27...` | The encrypted bytes, base64-encoded |

The version is the important part. A transit key can have many versions, and Vault always encrypts with the latest one. Because the version is written into every ciphertext, Vault knows which version to use when you decrypt, even after the key has been rotated. The `vault:` prefix and the version are part of the value: store the whole string.

## Decrypt

```bash
vault write transit/decrypt/octo-app \
  ciphertext=vault:v1:3QQ6iE27I7mgco59GGgU2hskm3n2gTsaC1/qsmzG1AQ15AX239GkF7JfhvyPLiA=
```

Decrypt returns a `plaintext` field, and it is **base64**, not your original text: `NDExMSAxMTExIDExMTEgMTExMQ==`. Decode it to get the value back:

```bash
vault write -field=plaintext transit/decrypt/octo-app \
  ciphertext=vault:v1:3QQ6iE27... | base64 --decode
```

Here `-field=plaintext` prints only that field, and `base64 --decode` turns it back into `4111 1111 1111 1111`. Use your own full ciphertext in place of the shortened one.

## Policies: encrypt without decrypt

Both endpoints are written to, so the capability you grant is **`update`**. Because they are separate paths, you can split the permissions:

```hcl
# octo-encrypt: the web front end may encrypt, nothing else
path "transit/encrypt/octo-app" {
  capabilities = ["update"]
}
```

A token with only this policy can encrypt card numbers as they come in, but a decrypt request returns `permission denied` (HTTP 403). A separate payments service could get a policy with `update` on `transit/decrypt/octo-app`. If the front end is compromised, the attacker can add new ciphertext but cannot read the old data.

## The same calls over the API

The CLI is a thin wrapper around the HTTP API. Encrypt is `POST /v1/transit/encrypt/<name>` with a JSON body:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" \
  --request POST \
  --data '{"plaintext": "NDExMSAxMTExIDExMTEgMTExMQ=="}' \
  $VAULT_ADDR/v1/transit/encrypt/octo-app | jq
```

The answer is under `.data.ciphertext`. Decrypt is `POST /v1/transit/decrypt/<name>` with `{"ciphertext": "vault:v1:..."}`, and the base64 plaintext comes back under `.data.plaintext`.

## Try it

On your lab dev server:

1. `vault secrets enable transit` and `vault write -f transit/keys/octo-app`.
2. Encrypt `echo -n 'hello' | base64` (that is `aGVsbG8=`) with `vault write transit/encrypt/octo-app plaintext=aGVsbG8=`. Run it twice and compare the two ciphertexts.
3. Decrypt one of them with `-field=plaintext` and pipe it to `base64 --decode`. You should see `hello`.
4. Clean up with `vault secrets disable transit`, or keep it if you are going straight on to the transit lab.

## Exam tips

- Plaintext sent to transit must be **base64-encoded**, and decrypt returns **base64-encoded plaintext**.
- In `vault:v1:...`, `v1` is the **key version** that encrypted the data.
- Encrypt and decrypt need the **`update`** capability on `transit/encrypt/<name>` and `transit/decrypt/<name>`; separate paths let you allow encrypt but not decrypt.
- The same plaintext encrypts to a different ciphertext each time (unless convergent encryption is used).

## Key terms

- **Base64**: a reversible encoding that turns any bytes into text; it gives no protection on its own.
- **Ciphertext**: the encrypted value, in the form `vault:v<version>:<data>`.
- **Key version**: one generation of a transit key; new encryptions use the latest version.
- **`update` capability**: the policy permission needed to call a write-style endpoint such as `transit/encrypt/<name>`.
