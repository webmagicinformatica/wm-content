# Protecting backups: soft delete, immutable vaults, multi-user authorization and encryption in Azure Backup

Restoring from backup is how ransomware victims avoid paying, so attackers go for the backups first: with a stolen admin account they delete backup data, shorten retention so recovery points expire, or switch off the protections. Azure Backup gives you layers that make each of those moves fail or recoverable.

Azure Backup already stores vaulted backup data in a Microsoft-managed subscription and tenant, separate from your production resources, so nobody reaches the storage directly. The controls below protect the **management operations** on the vault.

## Security levels

Azure Backup reports a **security level** for each vault and protected item, so you can spot gaps at a glance:

| Level | What it needs |
| --- | --- |
| **Excellent** | Immutability or soft delete that is **irreversible** (locked or always-on), **and** multi-user authorization |
| **Good** | Locked immutability, or soft delete enabled |
| **Fair** | Multi-user authorization on the vault |
| **Poor** | No advanced protection, or only reversible settings |

You see the levels in **Resiliency in Azure** (formerly Azure Business Continuity Center), in the vaults view and the security posture view. Older pages call Excellent "Maximum".

## Soft delete

**Soft delete** keeps deleted backup data recoverable for a retention period instead of removing it at once.

- It is **on by default and can't be disabled** for Recovery Services vaults and Backup vaults in Azure public regions.
- Retention is **14 days by default**, configurable from **14 to 180 days**. The first 14 days cost nothing extra; longer retention is charged at normal backup rates.
- It also covers deleted **vaults** and recovery points removed by a policy change that reduces retention.
- Recover a soft-deleted item with **Undelete**; it returns to *Stop protection with retain data*, and you can resume backups.

Longer retention helps against attackers who wait weeks before acting.

## Immutable vaults

**Immutability** blocks operations that could lose recovery points before they expire. In a Recovery Services vault that means:

- **Stop protection with delete data** is blocked.
- **Reducing retention** in a policy, or switching an item to a policy with lower retention, is blocked when it would delete an existing recovery point. Increasing retention is still allowed.

The setting has three states: **Disabled**, **Enabled** (reversible) and **Enabled and locked**. Locking is **irreversible**, and backups move to WORM (write once, read many) storage as it becomes available. Test with Enabled first, then lock. You can apply immutability for as long as the policy retains each point, or for a fixed number of days.

## Multi-user authorization with Resource Guard

**Multi-user authorization (MUA)** works like a bank vault that needs two keys held by two different people. The backup admin owns the vault; a **security admin** owns a separate **Resource Guard**. Critical operations on the vault need permission on the Resource Guard too.

Critical operations for a Recovery Services vault include:

- **Disable soft delete or security features** and **Remove MUA protection** (always protected);
- **Delete protection** (stop backup and delete data);
- **Modify policy** or **Modify protection** to reduce retention;
- **Disable immutability** and **Modify encryption settings**.

How it runs:

1. Put the Resource Guard in a **different subscription**, or better, a **different tenant**, for the strongest isolation.
2. Give the backup admin **Reader** on the Resource Guard, enough to associate it with the vault, and nothing more.
3. When a critical operation is genuinely needed, the security admin grants **Backup MUA Operator** on the Resource Guard for a short time, ideally as a **PIM** eligible assignment with approval.
4. The operation succeeds, and the access expires.

The backup admin must never hold **Contributor**, **Backup MUA Admin** or **Backup MUA Operator** permanently on the Resource Guard; that would defeat MUA.

## Encryption

- **Default**: backup data is encrypted at rest with **platform-managed keys**, and in transit with TLS 1.2 or later.
- **Customer-managed keys** (Recovery Services vaults, supported workloads): the vault uses a **managed identity** with access to a key in **Azure Key Vault**. Use a vault with soft delete and purge protection. Changing the key is a critical operation MUA can protect.
- **Infrastructure encryption** adds a second layer of encryption; choose it when you set up customer-managed keys, before protecting items. Check the current documentation for the order of steps.

## Network and access control

- **Private endpoints** give private connectivity for supported Recovery Services vault workloads (SQL Server and SAP HANA in VMs, the MARS agent). Set public network access to **Disable** when you use them.
- Azure RBAC roles separate duties:
  - **Backup Contributor**: manage backups, but not delete the vault or grant access;
  - **Backup Operator**: run backups and restores, but not remove backups or manage policies;
  - **Backup Reader**: view only.

## Finding gaps at scale

- **Azure Policy** built-ins audit or deploy backup for VMs and check vault settings such as immutability, soft delete and MUA.
- **Resiliency in Azure** lists unprotected resources and each vault's security level across subscriptions.

## Worked example

Contoso's backup vault `rsv-prod` sits in the production subscription. The security team creates a Resource Guard `rg-guard` in a separate security subscription and gives the backup admins Reader on it. The vault is set up like this:

```bash
az backup vault create -n rsv-prod -g rg-backup -l eastus \
  --immutability-state Unlocked --public-network-access Disable
az backup vault backup-properties set -n rsv-prod -g rg-backup \
  --soft-delete-feature-state AlwaysOn --soft-delete-duration 60
az backup vault resource-guard-mapping update -n rsv-prod -g rg-backup \
  --resource-guard-id <resource-guard-resource-id>
```

After a month of testing, they run `az backup vault update -n rsv-prod -g rg-backup --immutability-state Locked`. The vault now shows **Excellent**. When an attacker later signs in as a backup admin and tries to stop protection with delete, immutability and MUA both block it.

## Try it

1. Create a resource group and a Recovery Services vault in a test subscription (no VMs needed): `az backup vault create -n rsv-test -g rg-backup-test -l eastus --immutability-state Unlocked`.
2. In the portal, open the vault's **Properties** and review **Security settings**: soft delete, immutability and multi-user authorization.
3. Open **Resiliency** and find the vault's security level.
4. Clean up: set `--immutability-state Disabled` (it isn't locked), then `az group delete -n rg-backup-test --yes`. Never lock immutability on a test vault.

## Exam tips

- Soft delete is **always on** in public regions; retention is **14 to 180 days**.
- **Locked** immutability is irreversible; Enabled can still be turned off.
- MUA needs a **Resource Guard** owned by someone else, ideally in another subscription or tenant; grant **Backup MUA Operator** just in time.
- **Excellent** needs irreversible protection **and** MUA.

## Key terms

- **Soft delete**: deleted backup data kept recoverable for a retention period.
- **Immutable vault**: a vault that blocks operations that would lose recovery points.
- **Resource Guard**: the resource a second admin controls to authorize critical operations.
- **Security level**: Azure Backup's rating of a vault's protection.
