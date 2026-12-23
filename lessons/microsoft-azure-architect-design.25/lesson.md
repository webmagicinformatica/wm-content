# Balancing features, performance and cost: access tiers, lifecycle management and redundancy

Storage looks cheap until a company keeps petabytes of it for years. The architect balances three things for every storage account: how often data is read (the access tier), how long it's kept and when it moves (lifecycle management), and how many copies exist and where (redundancy).

## Blob access tiers

| Tier | Minimum retention | Storage price | Access price | Use for |
|---|---|---|---|---|
| **Hot** | None | Highest | Lowest | Data in active use |
| **Cool** | 30 days | Lower | Higher | Data read occasionally, such as recent backups |
| **Cold** | 90 days | Lower still | Higher still | Data read rarely but needed quickly |
| **Archive** | 180 days | Lowest | Highest | Data almost never read; **offline** |

Going down the tiers, storage gets cheaper and reading gets more expensive. Deleting or moving a blob before its minimum retention incurs an **early deletion charge**.

**Archive** blobs are offline: to read one, you **rehydrate** it to an online tier, which takes **up to 15 hours** at standard priority, or usually under an hour at high priority for smaller blobs. Hot, cool and cold can be set as an account's default; archive is set per blob.

## Lifecycle management

**Lifecycle management policies** are rules on a storage account that act automatically:

- Move blobs to cooler tiers by **days since last modification**, **creation** or **last access** (with access tracking enabled).
- **Delete** blobs, old versions and snapshots after a period.
- Filter by **container or prefix** and **blob index tags**.
- With last-access rules, a blob can move **back to hot** automatically when it's read again.

Rules run about once a day, so they suit bulk data, not second-by-second control.

## Redundancy

| Option | Copies | Protects against |
|---|---|---|
| **LRS** | Three copies in **one datacentre** | Disk and rack failures |
| **ZRS** | Three copies across **three availability zones** | A zone (datacentre) failure |
| **GRS** | LRS in the primary region, plus LRS in the **paired secondary region** | A regional disaster |
| **GZRS** | ZRS in the primary, plus LRS in the secondary | A zone failure **and** a regional disaster |
| **RA-GRS / RA-GZRS** | As GRS or GZRS, with **read access** to the secondary at all times | Reads continue during a primary outage |

With GRS or GZRS, the secondary is readable only after a **failover** (customer-managed or Microsoft-managed), unless you choose the read-access variant. Replication to the secondary is asynchronous, so a failover can lose recent writes; check the **last sync time**.

Not every service supports every option: premium file shares and premium block blobs offer LRS and ZRS, and managed disks offer LRS and ZRS.

## Performance and limits

- **Premium block blob** accounts give consistently low latency for small objects and high transaction rates.
- Choose the right **Azure Files tier** (standard or premium, provisioned v2 billing) for IOPS and throughput.
- A storage account has limits on requests per second and bandwidth; very high-scale designs spread data across several accounts.

## Saving money on predictable volumes

**Reserved capacity** for Blob Storage and Azure Files gives a discount for committing to a volume (in 100 TB or 1 PB units) for one or three years.

## Exam patterns

- "**Rarely read after 90 days, kept for seven years**": a **lifecycle rule** moving blobs to **cold** (or cool) and then **archive**, and deleting after seven years.
- "Must be readable within minutes even after a year": cold, **not** archive.
- "**Survive a zone failure and a region failure**": **GZRS** (RA-GZRS if reads must continue).
- "Lowest cost, data can be re-created": **LRS**.

## Worked example

A hospital stores medical scans. Doctors read new scans often for a month, occasionally for a year, then almost never, but law requires keeping them for ten years. The design: upload to **hot**; a lifecycle rule moves scans to **cool** after 30 days and **cold** after 90 days without access, and to **archive** after one year; another rule deletes them after ten years. Because a regional disaster must not lose patient data and the hospital needs reads during an outage, the account uses **RA-GZRS**. Steady growth justifies **reserved capacity**.

## Try it

1. Create a standard general-purpose v2 storage account with **LRS**, then open **Redundancy** and see the options you could change to.
2. Upload a blob, then use **Change tier** to move it to **Cool**, then **Archive**, and try to download it.
3. Open **Lifecycle management** and add a rule: move to cool after 30 days, delete after 365 days.
4. Clean up: delete the resource group.

## Exam tips

- Minimum retention: cool 30, cold 90, archive 180 days.
- Archive is **offline**: rehydration takes hours.
- **GZRS** covers zone and region failures; add **RA-** for reads from the secondary.
- **Lifecycle management** automates tiering and deletion.

## Key terms

- **Access tier:** hot, cool, cold or archive, trading storage price against access price.
- **Rehydration:** moving an archived blob back online.
- **Lifecycle management policy:** rules that tier or delete blobs automatically.
- **GZRS:** zone-redundant storage plus a copy in the secondary region.
- **Last sync time:** how up to date the secondary region is.
