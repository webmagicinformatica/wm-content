# Backing up and restoring with Azure Backup: VMs, files, blobs, reports and alerts

On Monday morning, an application server won't boot after a bad update. On Tuesday, someone deletes a spreadsheet from the finance share. On Wednesday, a script overwrites a container of images. Three different problems, all solved by Azure Backup, if each was protected and you know which restore to choose.

## Backing up a VM

- Enable backup from the **VM's Backup page** or from the **vault**: choose the vault and a policy.
- The **first backup is full**; later ones are **incremental**, copying only changed blocks.
- **Backup now** takes an **on-demand** backup, for example before a risky change, with its own retention date.
- A backup has two phases: a **snapshot** (kept for instant restore) and a **transfer to the vault**.

## VM restore options

| Option | Use it when |
|---|---|
| **Create new VM** | You want a separate copy, for example to check data |
| **Restore disks** | You want the disks (and a template) to build the VM your own way |
| **Replace existing** | The VM is broken; its disks are swapped for the restored ones |
| **Cross region restore** | The primary region is down; needs a **GRS** vault with cross region restore on |
| **File recovery** | You need a few files: download a **script** that mounts the recovery point as drives, copy the files, then unmount |

## Azure Files backup

- The default is **snapshot** backup: Azure Backup creates and manages **share snapshots** on a policy, kept in the storage account.
- **Vaulted backup** copies data to the vault for longer retention and protection if the storage account is lost.
- Restore the **whole share** or **single files and folders**, to the original or another location.

## Azure Blobs backup (Backup vault)

- **Operational backup**: continuous, local protection inside the storage account using point-in-time restore. Great for undoing mistakes within the retention period.
- **Vaulted backup**: scheduled copies to the Backup vault, safe even if the account is deleted.

## Jobs and stopping protection

- **Backup jobs** list every backup and restore with its status and errors.
- **Stop protection** has two options: **retain backup data** (keep existing points, no new ones) or **delete backup data** (which goes to **soft delete** first).
- Soft-deleted items can be **undeleted** within the soft delete period.

## Monitoring

- **Built-in Azure Monitor alerts** fire for backup and restore failures and for security events like deleting backup data. Route them with **action groups** and alert processing rules, like any other alert.
- **Backup reports**: turn on **diagnostic settings** on each vault to send data to a **Log Analytics workspace**, then open the reports in the Business Continuity Center. They show jobs succeeded and failed, backup storage used and policy compliance.

## Worked example

- **Monday**: the admin restores the server with **Replace existing**, choosing the recovery point from before the update.
- **Tuesday**: they restore the single spreadsheet from the file share's backup to its original folder.
- **Wednesday**: operational backup on the storage account restores the images container to ten minutes before the script ran.
- Every week, a Backup report shows no failed jobs, and an action group emails the team if one fails.

## Try it

1. In a lab subscription, create a small VM and a Recovery Services vault in the same region.
2. On the VM's **Backup** page, choose the vault and the default policy, then **Backup now**.
3. Open the vault's **Backup jobs** and follow the snapshot and transfer phases.
4. When it completes, open **File recovery**, download the script and read what it does before you run it.
5. Clean up: stop backup and delete backup data, then delete the VM and, once soft delete has passed or been disabled, the vault.

## Exam tips

- Broken VM, same place: **Replace existing**. Region down: **cross region restore** (GRS vault).
- A few files from a VM: **file recovery** script.
- Blob protection in the account: **operational backup**; safe copies elsewhere: **vaulted backup**.
- Backup reports need **diagnostic settings** to a **Log Analytics workspace**.
- Stopped with delete: data goes to **soft delete** first.

## Key terms

- **On-demand backup**: a backup you start yourself, with its own retention.
- **Replace existing**: restore that swaps a VM's disks.
- **File recovery**: mounting a recovery point to copy files.
- **Operational backup**: continuous blob protection inside the account.
- **Backup reports**: workbooks built on vault diagnostics in Log Analytics.
