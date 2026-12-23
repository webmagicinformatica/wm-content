# Auto-unseal, recovery keys and seal wrapping

A three-node Vault cluster runs in the cloud. One night, the cloud provider restarts two of its machines. With Shamir seals, those nodes stay sealed until three key holders wake up and type in their shares. Auto-unseal removes that step: Vault asks a trusted service to unlock its root key and unseals itself. This page explains how that works, what you get instead of unseal keys, and what seal wrapping adds.

## How auto-unseal works

With Shamir seals, people hold the shares of the unseal key. With **auto-unseal**, a trusted key service protects the root key instead. At start-up, Vault sends the encrypted root key to that service, gets it back decrypted, and unseals without any person entering a share.

Supported seals include:

| Seal | Config stanza | Edition |
|---|---|---|
| AWS KMS | `seal "awskms"` | Community Edition and Enterprise |
| Azure Key Vault | `seal "azurekeyvault"` | Community Edition and Enterprise |
| Google Cloud KMS | `seal "gcpckms"` | Community Edition and Enterprise |
| OCI KMS | `seal "ocikms"` | Community Edition and Enterprise |
| Another Vault's transit engine | `seal "transit"` | Community Edition and Enterprise |
| HSM through PKCS#11 | `seal "pkcs11"` | **Vault Enterprise only** |

You add the seal to the server configuration file. For example, for AWS KMS:

```hcl
seal "awskms" {
  region     = "us-east-1"
  kms_key_id = "alias/vault-unseal"
}
```

Vault needs permission to use that key, usually through the machine's cloud identity rather than a stored access key. Check the current documentation for each seal's parameters and required permissions.

The server still **starts sealed**. The difference is that it unseals itself within moments, as long as it can reach the key service.

## Recovery keys

When you run `vault operator init` on a server with auto-unseal, you do **not** get unseal keys. You get **recovery keys**, split with Shamir's secret sharing, plus the initial root token:

```bash
vault operator init -recovery-shares=5 -recovery-threshold=3
```

Recovery keys **authorise** sensitive operations that need a quorum of people, for example:

- generating a new root token with `vault operator generate-root`
- rekeying the recovery keys themselves

Recovery keys **cannot unseal Vault**. They cannot decrypt the root key: only the seal can. If the key service is lost, the recovery keys will not bring your data back. This is one of the most tested facts in this area.

## Shamir or auto-unseal?

| | Shamir | Auto-unseal |
|---|---|---|
| Who unseals | Key holders, by hand | Vault itself, through the key service |
| What init returns | Unseal keys and a root token | Recovery keys and a root token |
| What a restart needs | The threshold of people, on every node | The key service to be reachable |
| Main risk | Slow recovery, lost shares | Losing access to the key, or the key itself |

Auto-unseal suits clusters that restart often or run unattended. The trade-off is a dependency: if the key service is down or Vault loses permission, Vault cannot unseal. If the key is deleted, the data cannot be decrypted, so protect it with the provider's deletion safeguards and tight access control.

Shamir suits environments with no trusted key service, or where policy requires people to approve every unseal. Compare that with auto-unseal again: with Shamir, the root key stays locked until enough people enter their shares on every node.

## Seal migration

You can move a cluster from Shamir to auto-unseal, from auto-unseal back to Shamir, or between two auto-unseal seals. In outline, you change the `seal` stanza in the configuration, restart, and run `vault operator unseal -migrate` with the existing keys. The details depend on the version and the storage backend, and a mistake can lock you out, so back up first and follow the current documentation step by step.

## Seal wrapping (Enterprise)

**Seal wrapping** is a Vault Enterprise feature. Vault encrypts certain sensitive values a second time with the seal, for example with an HSM, on top of the normal barrier encryption. It is used to meet compliance requirements such as FIPS 140, where keys must be protected by a certified device. You do not configure it per secret in Community Edition; it simply is not there.

## Worked example

`octo-app`'s production Vault runs three nodes in AWS with the `awskms` seal. A node is replaced during maintenance. It starts sealed, calls AWS KMS, decrypts the root key and joins the cluster unsealed, with no person involved. Months later the team needs a new root token. Three of the five recovery key holders take part in `vault operator generate-root`. None of them could have unsealed the node.

## Try it

1. Read the `seal` stanza documentation for the cloud you use most.
2. On paper, list who would need to act if your lab server, which uses Shamir, restarted, and who would need to act with auto-unseal.
3. Write down two operations recovery keys allow, and the one thing they cannot do.
4. Nothing to clean up.

## Exam tips

- With auto-unseal, init returns recovery keys, not unseal keys.
- Recovery keys can authorise generate-root and rekey; they can never unseal Vault.
- HSM auto-unseal (PKCS#11) and seal wrapping need Vault Enterprise. Cloud KMS and transit seals work in Community Edition.
- An auto-unsealed server still starts sealed; it unseals itself if it can reach the key service.
- Seal wrapping is linked to FIPS compliance requirements.

## Key terms

- **Auto-unseal**: a seal that uses a trusted key service to decrypt the root key at start-up.
- **Seal stanza**: the `seal` block in the server configuration file.
- **Recovery keys**: Shamir shares created at init with auto-unseal; they authorise operations but cannot unseal.
- **Seal migration**: moving a cluster from one seal type to another.
- **Seal wrapping**: an Enterprise feature that adds seal encryption on top of the barrier for sensitive values.
- **HSM**: a hardware security module, a device that stores and uses keys securely.
