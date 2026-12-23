# Protection and durability for storage: soft delete, versioning, immutability and secure access

Redundancy protects data from hardware and datacentre failures. It doesn't protect it from people: a script that deletes the wrong container, an app that overwrites files, ransomware that encrypts everything, or a leaked key. Those need recovery features, immutability, backup and tight access control.

## Recovery features for blobs

- **Container soft delete** and **blob soft delete:** deleted containers and blobs are kept for a retention period (1 to 365 days) and can be restored.
- **Blob versioning:** every overwrite keeps the previous version automatically. Restore an overwritten blob by promoting an earlier version.
- **Point-in-time restore** for block blobs: return a whole account, or chosen containers, to an earlier moment. It needs versioning, change feed and soft delete.
- **Change feed:** an ordered log of every change to blobs, for audit and recovery tooling.

## Recovery features for Azure Files

- **Share soft delete:** a deleted share can be undeleted.
- **Share snapshots:** read-only, point-in-time copies of a share, with "Previous versions" on Windows clients.

## Immutability: write once, read many

**Immutable storage** for Blob Storage stops anyone from modifying or deleting data for a period, which meets regulations such as SEC 17a-4(f).

- **Time-based retention policies:** blobs can't be changed or deleted until the period ends. A policy can be **unlocked** (for testing) or **locked**, after which nobody, including account owners and Microsoft, can shorten or remove it.
- **Legal holds:** data stays immutable until the hold is cleared, for investigations and litigation.
- Policies can apply at **container** level or **version** level (per blob version).

## Backup

**Azure Backup** protects storage too:

- **Operational backup for blobs:** local, continuous protection using point-in-time restore within the account.
- **Vaulted backup for blobs:** copies data to a **Backup vault**, off the account, so it survives the account's deletion or compromise.
- **Azure Files backup:** snapshot-based, with vaulted backup for off-account copies.

**Soft delete for the vault** and **immutable vaults** with **multi-user authorisation** protect the backups themselves from attackers.

## Access control

- Use **Microsoft Entra ID** and **Azure RBAC** data roles, such as **Storage Blob Data Reader** and **Storage Blob Data Contributor**, with **managed identities** for apps.
- **Disable shared key access**, so the account keys (which grant everything) can't be used.
- When a **shared access signature (SAS)** is needed, use a **user delegation SAS**, signed with Entra credentials, with a short expiry and minimal permissions. For service SAS, tie it to a **stored access policy** so you can revoke it.

## Network

- **Private endpoints** for blob, file and other sub-resources.
- The **storage firewall** and **disable public network access** where possible.
- Require **secure transfer** (HTTPS) and a minimum **TLS 1.2**.

## Encryption

Data is **encrypted at rest by default** with Microsoft-managed keys. Use **customer-managed keys** in Key Vault or Managed HSM to control the key, and **infrastructure encryption** for a second layer of encryption (double encryption) where policy requires it.

## Exam patterns

- "**Nobody, not even admins, may change records for seven years**": a **locked time-based retention policy**.
- "**Recover a blob that an app overwrote**": **versioning**.
- "Restore a container to how it was yesterday": **point-in-time restore**.
- "Backups must survive the storage account being deleted": **vaulted backup**.
- "Grant temporary access without account keys": **user delegation SAS**.

## Worked example

A brokerage must keep trade confirmations unaltered for seven years, recover from mistakes quickly and resist ransomware. The design: trade confirmations go in a **dedicated storage account** whose container has a **locked time-based retention policy** of seven years, because immutable storage can't be combined with point-in-time restore on the same account; other data lives in a second account with **soft delete**, **versioning** and **point-in-time restore**; **vaulted backup** to a Backup vault with **immutability** and multi-user authorisation; **shared key access disabled**, with apps using **managed identities** and **Storage Blob Data Contributor**; a **private endpoint** with public access disabled; **customer-managed keys** in Key Vault.

## Try it

1. Create a storage account and open **Data protection**. Turn on **soft delete for blobs** and **versioning**.
2. Upload a file, upload a changed file with the same name, then open the blob's **Versions** tab and promote the old version.
3. On a container, open **Access policy** and add a **time-based retention policy** of one day, leaving it **unlocked**.
4. Clean up: delete the unlocked policy, then the resource group.

## Exam tips

- Overwrites: **versioning** keeps every previous version (soft delete also keeps overwritten data, but only for its retention period). Deletes: **soft delete**. Whole-container rollback: **point-in-time restore**.
- Immutability and point-in-time restore can't be combined on one storage account.
- Regulatory WORM: **locked time-based retention**, or **legal hold** for investigations.
- Prefer **Entra ID and RBAC**; disable shared key; use **user delegation SAS**.
- Off-account protection: **vaulted backup**.

## Key terms

- **Soft delete:** keeping deleted items for a retention period.
- **Blob versioning:** automatic previous versions on every overwrite.
- **Immutable storage:** WORM protection with retention policies or legal holds.
- **User delegation SAS:** a SAS signed with Entra credentials.
- **Vaulted backup:** a backup copy stored outside the storage account.
