# How Vault protects data: the barrier, the encryption key and the root key

Imagine someone copies the disk where Vault keeps its data. Every secret, every policy and every token entry is on it. What can they read? If Vault is working as designed, nothing useful. This page explains why: what Vault encrypts, with which key, and what protects that key.

## The barrier: storage is not trusted

Vault keeps its data in a **storage backend**, such as Integrated Storage (Raft) or Consul. Vault treats that storage as **untrusted**. Everything Vault writes to it passes through the **cryptographic barrier** first and is encrypted with **AES-256-GCM**. Everything Vault reads back is decrypted at the barrier.

So the storage backend only ever holds ciphertext. A person with access to the disk, a backup or the Consul cluster sees encrypted blobs and the paths they are stored under, but not the values.

## The chain of keys

A good picture is a bank vault. The vault room has a key. That key is kept in a safe, and the safe's combination is split between several managers. No single manager can open the safe alone.

Vault has the same layered design:

| Layer | What it is | What protects it |
|---|---|---|
| Data | Secrets, policies, token entries, configuration | Encrypted by the **encryption key** in the keyring |
| Keyring | The data encryption keys, one per **key term** | Encrypted by the **root key** |
| Root key | The key that unlocks the keyring | Encrypted by the **unseal key**, or by an auto-unseal seal |
| Unseal key | Split into key shares (Shamir), or replaced by a trusted service such as a cloud KMS | Held by people, or by that service |

The **root key** was called the **master key** in older documentation and older Vault versions. Exam questions and older blog posts may use either name.

The root key is stored in the storage backend, encrypted. To use it, Vault must first decrypt it with the unseal key. That step is called **unsealing**, and it is the subject of the next topic.

## The keyring and key rotation

The keyring holds the **data encryption keys**. Each key has a **term**, a number that goes up by one on every rotation. New data is always encrypted with the newest term. Older terms stay in the keyring so that data written earlier can still be decrypted.

You add a new term with `vault operator rotate`. This is an online operation: Vault keeps serving requests, and nothing is re-encrypted in bulk. Data written before the rotation stays under its old term until it is written again.

```bash
vault operator key-status   # shows the current key term and when it was installed
vault operator rotate       # installs a new key term
vault operator key-status   # the term has gone up by one
```

Rotating the **encryption key** (the keyring) is different from changing the **unseal key** shares. Changing the shares is called rekeying, with `vault operator rekey`.

## Sealed and unsealed

When Vault starts, it has the encrypted root key in storage but not the unseal key. It is **sealed**:

| Sealed | Unsealed |
|---|---|
| Can reach its storage backend | Can reach its storage backend |
| Cannot decrypt the root key, so cannot decrypt anything | Holds the decrypted root key in memory |
| Refuses almost every request | Serves requests, subject to policies |

In short, a sealed Vault knows **where** its data is, but not **what** it says. HashiCorp's own sample questions include a true/false statement that says exactly this.

## Data in transit

The barrier protects data **at rest**. Data **in transit** between clients and Vault is protected by **TLS** on Vault's listener. Production listeners should always use TLS. Disabling it is acceptable only in a lab, as you will do on your lab server.

Vault can also encrypt data for your applications with the **transit secrets engine**, so an app can store ciphertext in its own database. That is a separate feature, called encryption as a service, and has its own topic later.

## A worked example

Suppose someone restores a copy of `octo-app`'s Vault storage onto their own server. When that server starts, it is sealed. It can list the encrypted entries, but without the unseal key (or access to the auto-unseal service) it cannot decrypt the root key. Without the root key it cannot read the keyring, and without the keyring it cannot read a single secret. Each layer depends on the one above it.

## Try it

1. On your lab dev server, run `vault operator key-status` and note the key term.
2. Run `vault operator rotate`.
3. Run `vault operator key-status` again and confirm the term increased by one.
4. Read `secret/octo-app/hello` with `vault kv get -mount=secret octo-app/hello`: it still works, because the old term is kept.
5. Clean up: nothing to remove.

## Exam tips

- Everything written to storage is encrypted with AES-256-GCM at the barrier; the storage backend is untrusted.
- The chain is: data, encryption key (keyring), root key, unseal key or auto-unseal seal.
- The root key was formerly called the master key.
- A sealed Vault can read its storage but cannot decrypt it.
- `vault operator rotate` adds a keyring term; `vault operator rekey` changes the unseal key shares.

## Key terms

- **Barrier**: the encryption boundary between Vault and its storage backend.
- **Storage backend**: where Vault keeps its encrypted data, such as Integrated Storage.
- **Keyring**: the set of data encryption keys, one per key term.
- **Key term**: the version number of a data encryption key.
- **Root key**: the key that encrypts the keyring; formerly the master key.
- **Unseal key**: the key that decrypts the root key; split into shares with Shamir, or replaced by an auto-unseal seal.
- **Sealed**: the state in which Vault cannot decrypt its data.
