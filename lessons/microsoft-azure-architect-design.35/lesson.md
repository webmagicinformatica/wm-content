# High availability for semi-structured and unstructured data: Cosmos DB and storage redundancy

A global shopping app keeps carts in Azure Cosmos DB and product images in Azure Storage. If a zone fails, nothing should stop. If a whole region goes dark, customers elsewhere should keep shopping, and the app should still show images. Both services can do this, but only if the architect chooses the right redundancy and the application is ready for it.

## Azure Cosmos DB

| Configuration | What it survives | SLA (reads and writes) |
|---|---|---|
| One region, **availability zones** on | A zone failure | 99.995% |
| Several regions, **single write region** | A region failure (reads continue; writes after failover) | 99.999% reads, 99.99% writes |
| Several regions, **multi-region writes** | A region failure with no write interruption | **99.999%** |

- Turn on **availability zones** for each region when you add it.
- For single-write accounts, enable **service-managed failover** so Cosmos DB promotes another region automatically during an outage, in the priority order you set.
- **Multi-region writes** let every region accept writes, giving the highest availability and low write latency worldwide. Conflicts are resolved with **last writer wins** or a custom policy.
- The **consistency level** affects this trade-off: strong consistency across regions limits availability and isn't offered with multi-region writes; session consistency is the common default.

## Azure Storage redundancy

| Option | Copies | Survives |
|---|---|---|
| **LRS** | 3 in one datacentre | Disk or rack failures |
| **ZRS** | 3 across zones | A **zone** failure |
| **GRS** | LRS in primary plus LRS in the paired region | A **region** failure, after failover |
| **GZRS** | ZRS in primary plus LRS in the paired region | **Zone and region** failures |
| **RA-GRS / RA-GZRS** | As above, with a **read-only secondary endpoint** | Read access during a regional outage |

The secondary region is **read-only** and only readable with the RA options. Geo-replication is **asynchronous**: the RPO is usually **under 15 minutes**, but this isn't guaranteed by an SLA. Check the **Last Sync Time** property.

## Account failover

- **Customer-managed failover:** you start it during an outage; the secondary becomes primary. Data written after the last sync can be lost.
- **Microsoft-managed failover:** only for a major regional disaster, at Microsoft's discretion. Don't plan on it.
- **Planned failover:** for drills, swapping regions with no data loss.

## File storage

- **Azure Files:** ZRS for SSD (premium) and HDD shares, and GZRS for HDD (standard) shares.
- **Azure NetApp Files:** **availability zone volume placement**, **cross-zone replication** and **cross-region replication** for enterprise file workloads such as SAP or databases on NFS.

## The application must be ready

Redundancy only helps if the code cooperates:

- **Retries** with exponential backoff for transient errors (the Azure SDKs do this).
- **Read from the secondary** endpoint (`<account>-secondary`) with RA-GRS or RA-GZRS when the primary fails.
- Configure Cosmos DB **preferred regions** so the SDK reads from the nearest healthy region.
- Make writes **idempotent**, so a retry after a failover doesn't create duplicates.

## Exam patterns

- "**Read data during a regional outage**": **RA-GZRS** (or RA-GRS).
- "Survive a **zone** failure, data stays in the region": **ZRS**.
- "**Writes in every region**", highest availability: Cosmos DB **multi-region writes**.
- "Fail over Cosmos DB automatically": **service-managed failover**.

## Worked example

The shopping app serves Europe and North America. Carts must accept writes even if a region fails; product images must be readable during an outage; order PDFs must survive a zone failure and stay in the EU. The design: Cosmos DB in **West Europe** and **East US** with **availability zones** and **multi-region writes**, session consistency and preferred regions set per deployment; images in an **RA-GZRS** account, with the app falling back to the secondary endpoint; order PDFs in a **ZRS** account in West Europe; SDK retries and idempotent order writes.

## Try it

1. Create a storage account with **Geo-zone-redundant storage (GZRS)** and tick **Make read access to data available in the event of regional unavailability**.
2. Open **Redundancy** on the account and note the primary and secondary regions and the **Last sync time**.
3. Open **Endpoints** and find the secondary blob endpoint.
4. Clean up: delete the resource group.

## Exam tips

- ZRS: zone. GRS: region. GZRS: both. RA-: read from the secondary.
- Geo-replication is asynchronous; check **Last Sync Time** before failover.
- Cosmos DB highest availability: **multi-region writes**, 99.999%.
- The app needs **retries**, secondary reads and idempotent writes.

## Key terms

- **Multi-region writes:** every Cosmos DB region accepts writes.
- **Service-managed failover:** Cosmos DB promotes a region automatically.
- **GZRS:** zone-redundant in the primary, replicated to a secondary region.
- **RA-GZRS:** GZRS with a readable secondary endpoint.
- **Idempotent write:** a write that has the same effect if repeated.
