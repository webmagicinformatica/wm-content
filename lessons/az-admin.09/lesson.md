# Configuring storage accounts: encryption, redundancy changes and object replication

A team creates a storage account with the defaults for a proof of concept. Six months later it holds customer documents, the security team wants encryption with the company's own keys, the business wants the data to survive a regional outage, and analysts want a copy in another region. Some of those are one-click changes, some need planning, and one must be decided at creation.

## Creating the account

The **Create storage account** wizard asks for:

- **Name**: 3 to 24 lowercase letters and digits, unique across Azure (it becomes `<name>.blob.core.windows.net`).
- **Region**, **performance** (Standard on HDD-backed media, or Premium on SSD for block blobs, file shares or page blobs) and **redundancy**.
- **Advanced**: secure transfer required, minimum TLS version, allow or disallow anonymous blob access, allow storage account key access, hierarchical namespace (Data Lake Storage), access tier default (Hot, Cool or Cold).
- **Networking**, **Data protection** (soft delete, versioning, change feed) and **Encryption**.

```bash
az storage account create -n stcontosodocs -g rg-data -l centralindia \
  --sku Standard_ZRS --kind StorageV2 --min-tls-version TLS1_2 \
  --allow-blob-public-access false
```

## Changing redundancy

| Change | How |
|---|---|
| Add or remove geo-replication or read access: LRS to GRS or RA-GRS, ZRS to GZRS or RA-GZRS (and back) | Change the setting; no downtime |
| Add or remove **zone redundancy**: LRS to **ZRS**, GRS to **GZRS** (and back) | A **conversion**: request it on the **Redundancy** page (customer-initiated conversion) or migrate the data manually; it takes time |
| LRS to GZRS | Two steps: a conversion and a setting change |
| Premium accounts | No geo-redundant options (locally or zone-redundant only, depending on the account type) |

**Failover** applies to geo-redundant accounts (GRS, RA-GRS, GZRS, RA-GZRS). In a **customer-managed failover** the secondary region becomes the primary. Replication to the secondary is asynchronous, so data written after the **Last Sync Time** can be lost. After an unplanned failover the account is **locally redundant** in the new primary region; re-enable geo-redundancy afterwards. Check the current documentation for planned failover options.

## Encryption

All data in Azure Storage is **encrypted at rest** with 256-bit AES, always on, at no cost. What you choose is **who manages the key**:

| Option | Notes |
|---|---|
| **Microsoft-managed keys** | Default; nothing to manage |
| **Customer-managed keys** | A key in **Azure Key Vault** or **Managed HSM**; the vault must have **soft delete and purge protection**; the account uses a **managed identity** with a role such as Key Vault Crypto Service Encryption User; rotate by key version (automatic when you use a versionless key URI) |
| **Infrastructure encryption** | A second layer of encryption with a different algorithm; **chosen at creation only** |

**Encryption scopes** let one container or blob use a different key from the rest of the account.

## Object replication

Object replication copies **block blobs** asynchronously from a **source container** in one account to a **destination container** in another account, in any region.

- Requirements: **blob versioning** on both accounts, **change feed** on the source.
- A **replication policy** holds one or more **rules** (container pairs, optional prefix filters, whether to copy existing blobs).
- While the policy exists, the **destination container is read-only** for writes.
- Append blobs and page blobs aren't replicated.

| Object replication | Geo-redundant storage |
|---|---|
| You choose the destination account, region and containers | Fixed paired secondary region |
| Destination readable (read-only) at any time | Secondary readable only with RA-GRS or RA-GZRS |
| Per container, with filters | Whole account |

## Worked example

The proof-of-concept account is converted from LRS to **ZRS** to survive a zone failure, then set to **GZRS** for a regional outage. Encryption switches to a **customer-managed key** in a Key Vault with purge protection, using a user-assigned managed identity. Object replication copies the `reports` container to an account in another region for analysts, filtered on the `final/` prefix.

## Try it

1. Create a Standard LRS account (as above, with your own name and resource group).
2. Change it to GRS: `az storage account update -n <name> -g <rg> --sku Standard_GRS`.
3. Read `az storage account show -n <name> --query "{sku:sku.name, secondary:secondaryLocation, enc:encryption.keySource}"`.
4. Clean up: `az storage account delete -n <name> -g <rg> --yes`.

## Exam tips

- Adding or removing geo-replication (LRS to GRS, ZRS to GZRS) is a setting change; adding or removing **zone redundancy** (LRS to ZRS, GRS to GZRS) is a **conversion**.
- Customer-managed keys need a Key Vault with **soft delete and purge protection** and a **managed identity**.
- **Infrastructure encryption** can only be enabled when the account is created.
- Object replication needs **versioning** on both accounts and **change feed** on the source, and only copies block blobs.
- After an unplanned failover, the account becomes LRS in the new primary.

## Key terms

- **Conversion**: adding or removing zone redundancy on a storage account.
- **Last Sync Time**: the point up to which geo-replicated data is safely in the secondary.
- **Customer-managed key**: an encryption key you control in Key Vault.
- **Encryption scope**: a key boundary for a container or blob.
- **Replication policy**: the object replication rules between two accounts.
