# Azure Files shares: tiers, snapshots and soft delete

A design studio runs an old Windows file server for project folders. The disks are nearly full, patches are always late, and when a designer deletes a folder by mistake, restoring it means finding last night's tape. Moving the shares to **Azure Files** removes the server to patch, and gives them snapshots and undelete built in.

## What Azure Files is

- **Fully managed file shares** in a storage account, using **SMB** (Windows, Linux and macOS) or **NFS** (Linux).
- Mount them like any network drive, from Azure VMs or from on premises.
- **Azure File Sync** can cache a share on local Windows Servers, so branch offices get fast access while the cloud holds the full copy.

## Media and billing models

| Choice | What it means |
|---|---|
| **SSD (Premium)** | Low latency, high IOPS; supports **NFS** as well as SMB |
| **HDD (Standard)** | Lower cost for general file shares |
| **Provisioned v2** | You choose storage size, **IOPS** and **throughput** separately and pay for what you provision |
| **Pay-as-you-go** | On HDD, pay for used storage and transactions; pick an **access tier** per share |

Pay-as-you-go access tiers for HDD shares:

- **Transaction optimized**: for heavy transaction workloads, lower transaction cost.
- **Hot**: general-purpose team shares.
- **Cool**: online archive, cheapest storage, higher transaction cost.

## Creating and mounting a share

1. In the storage account, open **File shares > + File share**.
2. Set a **name**, the **protocol** (SMB or NFS, depending on the account), and the **tier** or provisioned size. Older pay-as-you-go shares use a **quota** to cap the size.
3. Choose **Connect**, pick the OS and drive letter, and copy the script. On Windows it checks **port 445** and runs a `net use`-style mount; on Linux it uses `mount -t cifs`.

SMB needs **TCP port 445 outbound**, often blocked by internet providers. If it is, use a VPN, ExpressRoute, or Azure File Sync.

**Large file shares** let a standard share grow to **100 TiB**.

## Share snapshots

- A **share snapshot** is a **read-only, incremental** copy of the whole share at a moment in time.
- Up to **200 snapshots per share**.
- Users restore a single file from **Previous Versions** in Windows; admins restore from the portal.
- **Azure Backup** uses share snapshots under the hood and manages their schedule and retention.

## Soft delete for file shares

- A deleted share is kept as **soft-deleted** for **1 to 365 days**, and you can **undelete** it.
- It is **on by default** for new storage accounts (7 days).
- Soft delete protects **whole shares**. To recover a single file, use a snapshot or a backup.

```bash
az storage account file-service-properties update -g rg-files -n stfiles \
  --enable-delete-retention true --delete-retention-days 14
az storage share snapshot --account-name stfiles --name projects
```

## Worked example

The studio creates a storage account and a **Hot** share named `projects` for SMB, and a small **SSD** share for the render team who need low latency. The **Connect** script maps drive **P:** on every PC. Soft delete is set to **14 days**, and **Azure Backup** takes daily snapshots kept for 30 days. When a designer deletes a folder, they right-click the parent folder, open **Previous Versions**, and copy it back themselves.

## Common mistakes

- Using **Cool** for a busy team share: the transaction costs outweigh the cheaper storage.
- Expecting share **soft delete** to bring back a single deleted file.
- Blaming permissions when port **445** is blocked by the network.
- Choosing HDD when the workload needs **NFS**, which needs SSD (Premium).

## Exam tips

- **NFS** shares need **SSD (Premium)** file shares.
- Up to **200** snapshots per share; they're read-only and incremental.
- "Recover a deleted share": **soft delete** for file shares.
- "Restore one file from yesterday": a **share snapshot** or **Azure Backup**.
- Mount problems from on premises: check **port 445**.

## Key terms

- **Azure Files**: managed SMB and NFS file shares.
- **Provisioned v2**: billing where you set storage, IOPS and throughput.
- **Transaction optimized, hot, cool**: pay-as-you-go access tiers for HDD shares.
- **Share snapshot**: a read-only, incremental copy of a share.
- **Azure File Sync**: caches Azure file shares on Windows Servers.
