# Blob data protection: soft delete, versioning, snapshots and point-in-time restore

On a Friday afternoon, a script meant to clean a test container runs against production. It overwrites a pricing file with an empty one, then deletes a whole folder of reports. Whether this is a five-minute fix or a disaster depends on which protection features were turned on **before** it happened.

## Blob soft delete

- Deleted blobs (and their versions and snapshots) are kept in a **soft-deleted** state for a retention period of **1 to 365 days**.
- You **undelete** them during that time; after it, they're gone for good.
- Soft-deleted data is billed like active data.
- With **versioning** on, deleting a blob doesn't soft-delete it: the current version becomes a **previous version**. You get it back by promoting that version; Undelete then applies to soft-deleted versions and snapshots.

## Container soft delete

- Protects against deleting a **whole container**. Restore the container, and its blobs come back with it.
- Retention is also **1 to 365 days**.
- It doesn't protect single blobs inside a container that still exists; that's blob soft delete.

## Blob versioning

- Every write or delete automatically keeps the **previous version** of the blob.
- The newest data is the **current version**; older ones are listed under **Versions**.
- To go back, **promote** (copy) a previous version to be the current one.
- Every version is billed, so pair versioning with a lifecycle rule that deletes old versions.

## Snapshots

- A **snapshot** is a **read-only copy** of a blob at a point in time, which **you** create (for example before a risky change).
- Versioning does this automatically on every write; snapshots are manual.

## Point-in-time restore

- Restores **block blobs** in a set of containers (or prefix ranges) to their state at an earlier time.
- Needs **versioning**, **change feed** and **blob soft delete** all turned on.
- The restore point must be inside the point-in-time retention period, which must be **shorter** than the soft delete retention.
- Supported on general-purpose v2 accounts, not on accounts with a hierarchical namespace.

## Immutable storage

For legal write-once, read-many (**WORM**) rules: **time-based retention** policies and **legal holds** stop blobs being changed or deleted, even by an admin, for the set time.

## A blob's timeline

1. `prices.json` is written: **v1**.
2. The script overwrites it: v1 is kept as a **previous version**; the empty file is current.
3. The script deletes it: versioning keeps the empty file as a **previous version**, and there's no current version.
4. The admin opens **Versions** and chooses **Make current version** on **v1**. The correct prices are back.

## Recommended baseline

Microsoft's recommended set for most accounts: **blob versioning**, **blob soft delete** and **container soft delete**, plus a **CanNotDelete resource lock** on the storage account so the whole account can't be deleted by mistake.

```bash
az storage account blob-service-properties update -n stdata -g rg-data \
  --enable-versioning true \
  --enable-delete-retention true --delete-retention-days 14 \
  --enable-container-delete-retention true --container-delete-retention-days 14
```

## Try it

1. On a test storage account, run the baseline command above (with your own names) to turn on versioning and both kinds of soft delete.
2. Upload `prices.json`, then upload a different file with the same name. Open the blob's **Versions** tab and see the earlier version listed.
3. Delete the blob. Turn on **Show deleted blobs** in the container view and select the blob: with versioning on, it appears with its previous versions.
4. In **Versions**, select the first version and choose **Make current version**. Download it and check the original content.
5. Clean up: delete the test container; with container soft delete on, it stays recoverable for the retention period and is then removed.

## Common mistakes

- Turning protection on **after** the accident: nothing is recoverable from before it was enabled.
- Forgetting that **container** deletion needs container soft delete, not blob soft delete.
- Keeping versions forever and wondering why the bill grew.
- Expecting point-in-time restore to work on premium page blobs or Data Lake accounts.

## Exam tips

- "Recover a deleted container": **container soft delete**.
- "Recover an overwritten blob automatically": **versioning**.
- Point-in-time restore needs **versioning + change feed + soft delete**.
- "Nobody, not even admins, may change files for seven years": **immutable storage** with time-based retention.
- Protect the account itself with a **resource lock**.

## Key terms

- **Soft delete**: keeps deleted data recoverable for a retention period.
- **Version**: an automatic copy of a blob's previous state.
- **Snapshot**: a manual, read-only point-in-time copy.
- **Change feed**: a log of changes to blobs, used by point-in-time restore.
- **Legal hold**: an immutability setting that lasts until it's cleared.
