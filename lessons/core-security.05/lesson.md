# Encryption at rest and in transit, and key management

A laptop is stolen. A backup tape goes missing. Someone on café Wi-Fi captures traffic from the next table. Encryption answers all three, but only if you encrypt in the right places and keep the keys safe. It moves the problem from "protect the data" to "protect the key".

## At rest and in transit

**Encryption at rest** protects stored data: disks, databases, object storage, backups and snapshots. It helps when someone gets the storage itself: a stolen disk, a copied snapshot or a mis-shared backup.

**Encryption in transit** protects data while it moves across a network, usually with TLS (Transport Layer Security). It helps against someone reading or changing traffic on the way.

| | At rest | In transit |
|---|---|---|
| Protects | Stored data | Data moving between systems |
| Main threat | Stolen or copied storage | Eavesdropping, tampering |
| Typical tool | Disk, database or object encryption | TLS, VPN, mutual TLS |

Neither one protects data while an application is using it, and neither stops a user who is allowed to read the data. Encryption works together with access control; it does not replace it.

## Symmetric, asymmetric and hashing

- **Symmetric encryption** uses one secret key to encrypt and decrypt. It is fast, so it is used for bulk data. AES-256 is the common example. The hard part is sharing and protecting that one key.
- **Asymmetric encryption** uses a key pair. Anyone can use the **public key** to encrypt or to check a signature; only the holder of the **private key** can decrypt or sign. It is slower, so it is used for small things: exchanging keys, digital signatures and certificates. RSA and elliptic curve (ECC) keys are common examples.
- **Hashing** is not encryption. A hash function such as SHA-256 turns data into a fixed-length fingerprint, and you cannot turn the fingerprint back into the data. Use hashes to check integrity (has this file changed?) and to store passwords (with a slow, salted password hashing function), never to hide data you need to read back.

## Envelope encryption

Encrypting terabytes with one central key would be slow, and the key would have to travel everywhere. Envelope encryption uses two layers:

1. A **data key** (a symmetric key) encrypts the data itself, close to where the data lives.
2. A **key-encryption key** (often called a root key or master key) encrypts the data key.
3. You store the **encrypted data key** next to the encrypted data, and throw away the plaintext data key.
4. To read the data, you ask the key service to decrypt the data key, then use it to decrypt the data.

Think of a hotel key safe: each room has its own key, and all the room keys sit in one safe. Lose a room key and only one room is at risk. The safe is what you guard most carefully. The key-encryption key never leaves the key service, and every use of it can be checked and logged.

## Who holds the keys

| Model | Who creates and stores the key | Your control | Your effort |
|---|---|---|---|
| Provider-managed | The cloud provider, automatically | Little: on or off | Lowest |
| Customer-managed | The provider's key service, under your policies | You set who can use it, rotation and deletion | Medium |
| Customer-held | Your own hardware security module (HSM) or an external key store outside the provider | Full, including physical custody | Highest |

A **hardware security module (HSM)** is tamper-resistant hardware that creates and stores keys, so the keys never leave it in plain form. Cloud key services (for example AWS KMS, Azure Key Vault or Google Cloud KMS) offer the customer-managed model; most providers also offer dedicated HSMs or external key options. More control means more work: if you hold the only copy of a key and lose it, the data is gone.

## Rotation, separation of duties and audit

- **Rotation** replaces key material on a schedule, so less data depends on any one key. With envelope encryption, rotating the key-encryption key does not mean re-encrypting all the data; older data keys stay readable because the service keeps the old key material.
- **Separation of duties**: the people who administer keys (create, change policies, delete) should not be the people who use them to read data, and neither should be the people who manage the storage.
- **Audit**: log every use of a key. A key log tells you who decrypted what and when, which is often the best evidence in an investigation.

## Worked example

A clinic stores patient scans in cloud object storage and sends them to doctors over a web portal.

- At rest: the storage encrypts each file with its own data key, and those data keys are protected by a customer-managed key that only the imaging application's role may use.
- In transit: the portal accepts only HTTPS with a modern TLS version.
- Key admins are the security team; the application can encrypt and decrypt but cannot delete the key.
- Every decrypt is logged.

## Try it

You can see envelope encryption with `openssl` in any Linux or macOS shell. Here `openssl` turns each random key file into an AES-256 key, which is enough to show the idea.

1. Create a file, a random data key and a separate key-encryption key:
```bash
echo "patient scan 42" > scan.txt
openssl rand -hex 32 > data.key
openssl rand -hex 32 > master.key
```
2. Encrypt the file with the data key, then encrypt the data key with the master key:
```bash
openssl enc -aes-256-cbc -pbkdf2 -in scan.txt -out scan.enc -pass file:data.key
openssl enc -aes-256-cbc -pbkdf2 -in data.key -out data.key.enc -pass file:master.key
```
3. Delete the plaintext data key (`rm data.key`), then recover it and the file:
```bash
openssl enc -d -aes-256-cbc -pbkdf2 -in data.key.enc -out data.key -pass file:master.key
openssl enc -d -aes-256-cbc -pbkdf2 -in scan.enc -pass file:data.key
```
You should see `patient scan 42`.
4. Compare with hashing: `sha256sum scan.txt` gives a fingerprint you cannot reverse.
5. Clean up: `rm scan.txt scan.enc data.key data.key.enc master.key`.

## Exam tips

- Encryption at rest does not stop an authorised user or a compromised application from reading data; look for access control in the answer too.
- "Hashing" is never the answer when data must be read back; it is the answer for integrity checks.
- "Full control of key material" or "keys must stay outside the provider" points to customer-held keys (an HSM or an external key store), with more operational effort.
- Separation of duties: key administrators and key users should be different identities.

## Key terms

- **Data key**: a symmetric key that encrypts the data itself.
- **Key-encryption key**: a key that encrypts other keys; also called a root or master key.
- **Envelope encryption**: encrypting data with a data key and the data key with a key-encryption key.
- **HSM**: hardware security module, tamper-resistant hardware that stores keys.
