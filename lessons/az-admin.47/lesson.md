# Azure Backup vaults and policies: Recovery Services vault vs Backup vault

An admin is asked to back up the company's VMs, its finance file share, and a set of managed disks for a database server. They create one vault, start adding workloads, and find that the disks don't appear. That's because Azure Backup has **two kinds of vault**, and each protects different things.

## Recovery Services vault

The original vault. It protects:

- **Azure VMs** (Windows and Linux).
- **SQL Server** and **SAP HANA** databases running in Azure VMs.
- **Azure Files** shares.
- **On-premises** machines with the **MARS agent** (files and folders) or **Microsoft Azure Backup Server (MABS)**.

It's also the vault that **Azure Site Recovery** uses for replication.

## Backup vault

The newer vault, for newer workloads:

- **Azure Blobs** (operational and vaulted backup).
- **Azure Disks** (managed disk snapshots).
- **Azure Database for PostgreSQL**.
- **Azure Kubernetes Service (AKS)**.

## Vault settings to decide early

| Setting | What to know |
|---|---|
| **Storage redundancy** | LRS, ZRS or GRS. **Set it before the first backup**; after that it can't be changed for that vault. GRS is the default. |
| **Cross region restore** | With GRS, lets you restore in the paired region at any time, not only after Microsoft declares a disaster. |
| **Soft delete** | Deleted backup data is kept for **14 days** by default. **Enhanced soft delete** lets you set a longer period and make it **always-on**, so it can't be turned off. |
| **Immutability** | Stops recovery points being deleted before they expire; can be **locked** so it's irreversible. |
| **Multi-user authorization** | A **Resource Guard**, often in another subscription owned by a security team, must approve critical operations such as disabling soft delete. |

The vault must be in the **same region** as the resources it protects. A company with VMs in two regions needs a vault in each.

## Backup policies

A policy says **when** backups run and **how long** recovery points are kept.

- **Schedule**: daily, or several times a day with the **Enhanced** VM policy (for example every 4 hours).
- **Instant restore**: snapshots kept with the VM's disks for a few days, for fast restores.
- **Retention**: daily, weekly, monthly and yearly points, each with its own duration, for example 30 daily, 12 weekly, 12 monthly and 7 yearly.
- One policy can protect many items; changing it affects all of them.

## Managing at scale

The **Business Continuity Center** (formerly **Backup center**) shows vaults, policies, protected items, jobs and alerts across subscriptions in one place.

## Worked example

The admin creates a **Recovery Services vault** in **West Europe** with **GRS** and **cross region restore**, before any backup. A VM policy runs at **22:00 daily**, keeps **30 daily** and **12 monthly** points. The finance share joins the same vault with a file share policy. For the managed disks they create a **Backup vault** in the same region. Finally, the security team sets up a **Resource Guard** so nobody can quietly turn off soft delete.

## Try it

1. Create a resource group for the exercise: `az group create -n rg-backup-lab -l <region>`.
2. Create a Recovery Services vault: `az backup vault create -g rg-backup-lab -n rsv-lab -l <region>`.
3. Before any backup, set storage redundancy to LRS: `az backup vault backup-properties set -g rg-backup-lab -n rsv-lab --backup-storage-redundancy LocallyRedundant`, and check it with `az backup vault backup-properties show -g rg-backup-lab -n rsv-lab`.
4. In the portal, open the vault's **Properties** and confirm the redundancy, then look at **Security settings** to see soft delete.
5. Clean up: `az backup vault delete -g rg-backup-lab -n rsv-lab --yes`, then `az group delete -n rg-backup-lab --yes`.

## Exam tips

- VMs, SQL in VMs, Azure Files, MARS: **Recovery Services vault**. Blobs, disks, PostgreSQL, AKS: **Backup vault**; you won't find disks or blobs in a Recovery Services vault.
- Redundancy is fixed after the first backup, so set it before you protect anything.
- Restore in the secondary region whenever you want: **cross region restore** on a GRS vault.
- Vault and protected resources in the **same region**; VMs in several regions need a vault in each.
- Deleted backups aren't gone at once: **soft delete** keeps them as soft-deleted items, for 14 days by default.

## Key terms

- **Recovery point**: one backup you can restore from.
- **Backup policy**: the schedule and retention for protected items.
- **Cross region restore**: restoring from the paired region's copy.
- **Enhanced soft delete**: configurable, optionally always-on soft delete.
- **Resource Guard**: approval needed for critical vault operations.
