# Designing Azure Backup: vaults, policies and protection against ransomware

Ransomware gangs know that backups are what let a company refuse to pay, so they go after the backups first, often with a stolen administrator account. A good Azure Backup design copies the right data on the right schedule, and also makes sure nobody, not even an administrator, can quietly destroy those copies.

## Two vault types

| Vault | Protects |
|---|---|
| **Recovery Services vault** | Azure VMs; **SQL Server** and **SAP HANA** in Azure VMs; **Azure Files**; on-premises files, folders and system state with the **MARS agent**; on-premises workloads through **Microsoft Azure Backup Server (MABS)** |
| **Backup vault** | **Azure Blobs**, **Azure managed disks**, **Azure Database for PostgreSQL** (flexible server), **AKS** clusters and other newer datasources |

A vault lives in one region and protects resources in that region.

## Backup policies

A **policy** sets the schedule and how long each backup is kept (daily, weekly, monthly and yearly retention).

- **Enhanced policy for VMs:** several backups a day (as often as every 4 hours), required for **Trusted Launch** VMs and Premium SSD v2 or Ultra disks.
- **Instant restore:** recent backups are kept as **snapshots** for fast restores, before they move to the vault.
- **Database backups:** SQL Server in VMs supports log backups every 15 minutes, giving a low RPO.

## Vault storage redundancy

Choose the vault's redundancy before the first backup:

- **LRS:** three copies in one datacentre. Cheapest.
- **ZRS:** copies across availability zones in the region.
- **GRS:** copies in the paired region. Turn on **cross-region restore** to restore in the secondary region at any time, not only when Microsoft declares an outage.

## Security against ransomware and insiders

- **Soft delete:** deleted backup data is kept for 14 days by default (extendable up to 180 days), and can be made **always-on** so it can't be turned off.
- **Immutable vault:** backups can't be deleted or have their retention shortened before they expire. Once **locked**, immutability can't be turned off.
- **Multi-user authorization (MUA)** with **Resource Guard:** critical operations, such as disabling soft delete or reducing retention, need permission on a Resource Guard owned by another team, ideally in another subscription or tenant. One compromised admin isn't enough.
- **Encryption** with platform-managed or **customer-managed keys**.
- **Private endpoints** so backup traffic stays on the Microsoft network.

## Managing at scale

- **Azure Business Continuity Center** shows protection across all vaults and resources, and lists **unprotected resources**.
- **Azure Policy** built-in definitions configure backup automatically for VMs with a given tag or in a given scope.
- **Backup reports** and alerts through Azure Monitor.

## Exam patterns

- "**Stop a compromised admin from deleting backups**": **immutable vault** plus **multi-user authorization**.
- "**Restore in the secondary region** without waiting for Microsoft": **GRS** with **cross-region restore**.
- "Back up **blobs** or **managed disks**": **Backup vault**.
- "Back up on-premises files to Azure": **MARS agent** to a Recovery Services vault.

## Worked example

A healthcare company runs 200 VMs, SQL Server in VMs and Azure Files shares, plus on-premises file servers. Requirements: a 15-minute RPO for databases, restores possible in another region, and protection against an attacker with admin rights. The design: a **Recovery Services vault** per region with **GRS** and **cross-region restore**; an **Enhanced policy** for the Trusted Launch VMs; **SQL log backups every 15 minutes**; **Azure Files** in the same vault; the **MARS agent** on the file servers; **always-on soft delete**, a **locked immutable vault**, and **MUA** with a Resource Guard owned by the security team. Azure Policy enables backup for every VM tagged `backup=standard`, and the Business Continuity Center flags anything unprotected.

## Try it

1. Create a resource group and a Recovery Services vault in the portal.
2. In the vault, open **Properties** and look at **Backup configuration** (redundancy and cross-region restore) and **Security settings** (soft delete, immutability, multi-user authorization).
3. Open **Backup policies** and create an **Enhanced** VM policy to see the hourly options.
4. Clean up: delete the vault (it must be empty), then the resource group.

## Exam tips

- VMs, SQL in VMs, Azure Files, MARS: **Recovery Services vault**. Blobs, disks, PostgreSQL, AKS: **Backup vault**.
- Restore in the paired region on demand: **GRS** plus **cross-region restore**.
- Insider and ransomware protection: **soft delete**, **immutable vault**, **MUA with Resource Guard**.
- Find unprotected resources: **Azure Business Continuity Center**.

## Key terms

- **Recovery Services vault:** a vault for VM, database, file share and on-premises backups.
- **Backup vault:** a vault for newer datasources such as blobs and disks.
- **Immutable vault:** a vault whose backups can't be deleted early.
- **Resource Guard:** the resource that authorises critical operations under MUA.
- **Cross-region restore:** restoring from a GRS vault in the secondary region.
