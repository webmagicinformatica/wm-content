# Secrets, keys and certificates: Azure Key Vault, Managed HSM and rotation

A TLS certificate expires on a Sunday morning and the web shop goes dark. A developer pastes an API key into a pull request. An auditor asks who read the payment encryption key last month. All three are problems of secrets, keys and certificates, and Azure has a design for each.

## What goes in a vault

- **Secrets:** passwords, connection strings, API keys: any small value you need to keep private.
- **Keys:** cryptographic keys used to encrypt, decrypt, sign and wrap other keys. The key material never leaves the service; you send data to it.
- **Certificates:** X.509 certificates with their private keys, renewal settings and issuer details.

## Choosing the service

| Service | What it is | Use it when |
|---|---|---|
| **Azure Key Vault Standard** | Multi-tenant vault, software-protected keys | Most secrets, keys and certificates |
| **Azure Key Vault Premium** | Adds **HSM-protected keys** | Keys must be protected by hardware security modules |
| **Azure Key Vault Managed HSM** | **Single-tenant**, fully managed HSM pool, FIPS 140-3 Level 3 validated | Highest assurance and control of keys, keys only (no secrets or certificates) |
| **Azure Cloud HSM** | Single-tenant HSM cluster you control at a lower level | Lift-and-shift apps that need direct HSM access (successor to Azure Dedicated HSM) |

## Access: Azure RBAC

Key Vault has two permission models. **Azure RBAC** is recommended: control-plane roles manage the vault, and **data-plane roles** grant access to its contents:

- **Key Vault Secrets User:** read secret values (for apps).
- **Key Vault Secrets Officer:** manage secrets.
- **Key Vault Crypto User:** use keys for cryptographic operations.
- **Key Vault Certificates Officer:** manage certificates.
- **Key Vault Administrator:** all data-plane operations.

**Vault access policies** are the legacy model. With RBAC you can grant access to a single secret, use PIM for administrators and see access in one place.

## Protection against deletion

- **Soft delete** is always on: deleted vaults and objects can be recovered during a retention period (7 to 90 days, 90 by default).
- **Purge protection** stops anyone, including administrators, from permanently deleting (purging) before the retention period ends. Turn it on for production vaults that hold encryption keys; it can't be turned off later.

## Design patterns

- **One vault per application, per environment, per region.** It limits the blast radius, keeps permissions simple and spreads request throttling.
- **Network isolation:** private endpoints and the vault firewall, with public access disabled.
- **Monitoring:** diagnostic settings send **AuditEvent** logs to Log Analytics; Azure Monitor alerts on unusual access.
- **Apps read secrets with managed identities**, never with stored credentials.

## Rotation

- **Key rotation policies** rotate keys automatically on a schedule and can notify before expiry.
- **Event Grid** publishes events such as *SecretNearExpiry* and *CertificateNearExpiry*, which can trigger an Azure Function that rotates a secret.
- **Certificates** can **auto-renew** with integrated certificate authorities, or alert you to renew manually.
- **Key Vault references** in App Service, Azure Functions and Azure App Configuration point to a secret instead of copying it; without a version, they pick up new versions.

## Customer-managed keys

Many services encrypt data at rest with Microsoft-managed keys by default. **Customer-managed keys (CMK)** let you use your own key from Key Vault or Managed HSM for services such as **Azure Storage**, **Azure SQL** transparent data encryption, **Azure Cosmos DB** and managed disks. The service reaches the key through a **managed identity** (user-assigned is usual, because it can be granted access before the resource exists) with **Key Vault Crypto Service Encryption User**. If you disable or delete the key, the data becomes unreadable, which is the point: you control it.

## Worked example

A payment platform needs: secrets for its web app; HSM protection for the key that encrypts card data; storage encrypted with a key the company controls; certificates that never expire unnoticed. The design: a **Premium** vault per environment with **RBAC**, **purge protection** and a **private endpoint**; the web app's managed identity has **Key Vault Secrets User**; the card key is an **HSM-protected key** with a rotation policy; storage uses a **customer-managed key** through a user-assigned identity; the TLS certificate **auto-renews**, and *CertificateNearExpiry* events alert the team. If the auditors require single-tenant, FIPS 140-3 Level 3 key custody, the keys move to **Managed HSM**.

## Try it

1. Create a vault with RBAC: `az keyvault create -n kv-az305-<unique> -g rg-az305-kv -l westeurope --enable-rbac-authorization true` (create the resource group first).
2. Try `az keyvault secret set --vault-name kv-az305-<unique> -n demo --value test` and note the error.
3. Assign yourself **Key Vault Secrets Officer** on the vault, wait a minute, and try again.
4. Clean up: `az group delete -n rg-az305-kv --yes`, then `az keyvault purge -n kv-az305-<unique>` (possible because purge protection is off).

## Exam tips

- HSM-protected keys in a shared service: Key Vault **Premium**. Single-tenant HSM, keys only: **Managed HSM**.
- Use **Azure RBAC** for Key Vault data access; access policies are legacy.
- "Nobody may permanently delete keys before the retention ends" means **purge protection**.
- "Rotate automatically" means a rotation policy, or Event Grid events driving automation.

## Key terms

- **HSM:** hardware security module, a device that protects keys in hardware.
- **Soft delete:** recoverable deletion for a retention period.
- **Purge protection:** blocks permanent deletion until the retention period ends.
- **Customer-managed key:** an encryption key you own and control in Key Vault or Managed HSM.
- **Key Vault reference:** a pointer to a secret, resolved at run time.
