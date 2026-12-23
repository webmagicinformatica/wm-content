# Rotate keys, rewrap ciphertext and set the minimum decryption version

Your security team has a rule: encryption keys must be changed regularly. `octo-app` already has thousands of card numbers in its database, all encrypted with the transit key `octo-app`. If changing the key meant decrypting and re-encrypting every row by hand, nobody would ever do it. Transit makes rotation cheap: a new key version takes one command, old data keeps working, and you move old data forward when it suits you.

## Why rotate

- **Limit the blast radius.** Each key version protects only the data encrypted while it was the latest. If one version were ever exposed, less data would be at risk.
- **Meet compliance rules.** Many standards and internal policies require keys to be rotated on a schedule.

## Rotate: add a new key version

```bash
vault write -f transit/keys/octo-app/rotate
```

A transit key is really a **key ring**: a set of versions. Rotating adds a new version and makes it the latest. From then on:

- **New encryptions use the latest version**, so new ciphertext starts with `vault:v2:`.
- **Old ciphertext still decrypts.** `vault:v1:` values still name version 1, and version 1 is still in the ring.
- **Nothing is re-encrypted automatically.** Rotation does not touch the data already in your database.

To rotate on a schedule instead of by hand, set `auto_rotate_period` on the key, for example:

```bash
vault write transit/keys/octo-app/config auto_rotate_period=720h
```

Vault then rotates the key whenever the newest version is older than 720 hours (30 days). The period must be at least one hour, and `0` turns automatic rotation off.

## Read the key

```bash
vault read transit/keys/octo-app
```

Fields to know:

| Field | Meaning |
|---|---|
| `latest_version` | The version new encryptions use |
| `min_decryption_version` | The oldest version that may still decrypt (default `1`) |
| `min_encryption_version` | The oldest version a request may name with `key_version` (default `0`: no minimum). Encryption still uses the latest version unless a request names one |
| `keys` | The versions that can still decrypt, each with its creation time |
| `auto_rotate_period` | The automatic rotation period (`0s` when off) |

After two rotations, `latest_version` is `3` and `keys` shows versions 1, 2 and 3.

## Rewrap: move old ciphertext to the latest version

```bash
vault write transit/rewrap/octo-app \
  ciphertext=vault:v1:3QQ6iE27I7mgco59GGgU2hskm3n2gTsaC1/qsmzG1AQ15AX239GkF7JfhvyPLiA=
```

**Rewrap** decrypts the value inside Vault and encrypts it again with the latest key version. It returns only the new ciphertext, for example `vault:v3:...`. The plaintext never leaves Vault, so the client that rewraps needs `update` on `transit/rewrap/octo-app` but never sees a card number. That makes it safe to run as a batch job: read each row, rewrap it, write the new ciphertext back.

## Stop old versions from decrypting

Once every row has been rewrapped, old key versions are a risk with no benefit. Set the minimum decryption version:

```bash
vault write transit/keys/octo-app/config min_decryption_version=3
```

Now any ciphertext made with version 1 or 2 is refused. Vault returns an error saying the ciphertext version is disallowed by policy because it is too old, and a rewrap of that old value fails in the same way. The rewrapped `vault:v3:` values still decrypt. This is why the order matters: **rewrap first, then raise `min_decryption_version`.**

The old versions are not deleted by this setting; `vault read` simply stops listing them under `keys`, and you can lower the value again if you made a mistake. Two related settings, in one line: `min_encryption_version` stops a request from choosing an older version with `key_version` (it never changes which version encrypts by default: always the latest), and `transit/keys/<name>/trim` with `min_available_version` deletes old versions permanently, after which nothing can bring that data back.

## Worked example

```bash
vault write -f transit/keys/octo-app/rotate
vault write -f transit/keys/octo-app/rotate
vault read -field=latest_version transit/keys/octo-app      # 3
vault write -field=ciphertext transit/rewrap/octo-app ciphertext=vault:v1:...   # vault:v3:...
vault write transit/keys/octo-app/config min_decryption_version=3
```

Two rotations take the key to version 3. Rewrap turns the old `vault:v1:` value into a `vault:v3:` value. Raising the minimum decryption version then retires versions 1 and 2. Replace `vault:v1:...` with a full ciphertext of your own.

## Try it

On your lab dev server, with transit enabled and the `octo-app` key created:

1. Encrypt `aGVsbG8=` (`hello` in base64) and keep the `vault:v1:` ciphertext.
2. Rotate the key once and encrypt the same value again. The new ciphertext starts with `vault:v2:`.
3. Decrypt the `v1` value. It still works.
4. Rewrap the `v1` value and check that the result starts with `vault:v2:`.
5. Clean up with `vault secrets disable transit`, which deletes the key and all its versions.

## Exam tips

- Rotation adds a new key version; **old ciphertext still decrypts**, and nothing is re-encrypted automatically.
- **Rewrap** re-encrypts ciphertext with the latest version **without returning the plaintext**.
- **`min_decryption_version`** sets the oldest key version that may decrypt; older ciphertext is refused.
- `vault read transit/keys/<name>` shows `latest_version`, `min_decryption_version` and `keys`.
- `auto_rotate_period` rotates a key on a schedule.

## Key terms

- **Key ring**: all the versions of one transit key.
- **Rotation**: adding a new key version that becomes the latest.
- **Rewrap**: re-encrypting existing ciphertext with the latest key version inside Vault.
- **`min_decryption_version`**: the lowest key version allowed to decrypt.
- **Trim**: permanently deleting key versions below `min_available_version`.
