# Backup and recovery for unstructured data: blobs, Azure Files and object replication

Unstructured data is often the most valuable data a company has: contracts, medical images, design files, years of documents on a file share. It's also a favourite ransomware target. Azure gives you protection inside the storage account, backup outside it, and replication to another region. A good design uses the right mix.

## Protection inside the account

These features are covered in detail in the storage lessons. For recovery design, remember what each one gives you:

- **Soft delete** for blobs and containers: recover deleted items within a retention period.
- **Versioning:** every overwrite keeps the previous version.
- **Point-in-time restore** for block blobs: roll a set of containers back to an earlier time.
- **Immutability** (time-based retention and legal holds): data can't be changed or deleted until the policy allows.

All of them live **inside the storage account**. If an attacker or a mistake deletes the **whole account**, they go with it, which is why a resource lock and backup outside the account matter.

## Azure Backup for blobs

Azure Backup manages blob protection from a **Backup vault**, in two tiers:

| Tier | How it works | Protects against |
|---|---|---|
| **Operational backup** | Local, continuous protection in the source account, using point-in-time restore, versioning, soft delete and change feed; retention up to 360 days | Accidental deletion and overwrites |
| **Vaulted backup** | Scheduled copies kept **in the Backup vault**, outside the source account; retention up to 10 years | Ransomware, malicious deletion of the source account, long-term retention |

Combine vaulted backup with the vault's **immutability**, soft delete and **multi-user authorization** for strong ransomware resilience.

## Azure Files

- **Share snapshots:** read-only, point-in-time copies of a whole share, up to 200 per share. Users can restore files themselves through **Previous Versions** in Windows.
- **Azure Backup for Azure Files** in a Recovery Services vault schedules and retains snapshots, with two tiers: the **snapshot tier** (snapshots stay in the storage account) and the **vaulted tier** (data copied to the vault, for protection if the account is lost and for long retention).
- **Item-level restore:** recover a single file or folder, to the original or another location.
- Turn on **soft delete for file shares** so a deleted share can be recovered.

## Object replication

**Object replication** copies **block blobs** asynchronously from a source container to a destination container in another storage account, which can be in another region. It needs **blob versioning** on both accounts and the **change feed** on the source. Use it to keep data closer to users or to have a copy in a second region for compute there. Accounts in an object replication policy can't use customer-managed failover.

It is **replication, not backup**: a deleted or encrypted blob is replicated too. Pair it with backup.

## Account failover

For **geo-redundant** accounts (GRS, RA-GRS, GZRS, RA-GZRS):

- **Customer-managed (unplanned) failover:** you make the secondary the new primary during an outage. Writes not yet replicated can be lost; check the **Last Sync Time**.
- **Planned failover:** for drills or moves, swaps primary and secondary with no data loss, keeping geo-redundancy.
- **RA-GRS** or **RA-GZRS** let applications **read** from the secondary at any time without failover.

## Exam patterns

- "Recover if an attacker **deletes the storage account**": **vaulted backup** (and a delete lock).
- "Restore **one file from yesterday**": a **share snapshot** or Azure Files backup item-level restore.
- "Roll back a container after a bad batch job": blob **point-in-time restore** or **operational backup**.
- "Copy blobs to another region for local processing": **object replication**.

## Worked example

An architecture firm stores drawings in Blob Storage and team folders on Azure Files. It worries about ransomware, needs drawings for 10 years, and wants staff to recover their own files. The design: **operational backup** for 30 days of fast recovery; **vaulted backup** monthly with 10-year retention in an **immutable** Backup vault with **MUA**; a **CanNotDelete lock** on the account; **Azure Files backup** daily with the vaulted tier and **share snapshots** exposed through Previous Versions; **object replication** to a second region where the rendering farm runs; the account on **GZRS**, with no customer-managed or planned failover, because an account in an object replication policy can't use them (rendering continues from the replicated copy instead).

## Try it

1. Create a storage account and container, and enable **versioning** and **change feed** under **Data protection**.
2. Create a **Backup vault**, then select **Backup**, choose **Azure Blobs**, and look at the operational and vaulted options.
3. Create a file share, upload a file, then take a **snapshot** from the share's **Snapshots** page.
4. Clean up: stop backup, delete the backup instance, then delete the resource group.

## Exam tips

- Account deleted or ransomware: **vaulted backup**, outside the account.
- Quick undo of overwrites: **operational backup**, versioning, PITR.
- One file from a share: **share snapshot**, item-level restore.
- Object replication and GRS are **replication**, not backup.

## Key terms

- **Operational backup:** continuous local protection for blobs, managed by Azure Backup.
- **Vaulted backup:** blob or file data copied into a vault, outside the source account.
- **Share snapshot:** a read-only point-in-time copy of an Azure file share.
- **Object replication:** asynchronous copying of block blobs between accounts.
- **Last Sync Time:** the point up to which data is replicated to the secondary region.
