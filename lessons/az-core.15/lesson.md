# Azure Storage redundancy: LRS, ZRS, GRS, GZRS and read access

An online learning company stores course videos in Azure Storage. A copy of the data lost to a failed drive would be annoying; losing everything in a city-wide flood would end the business. Azure always keeps **several copies** of your data. The **redundancy option** you choose decides **where** those copies live, and so what failures your data survives.

## Redundancy in the primary region

Every storage account keeps **three copies** of data in its **primary region**, in one of two ways:

- **Locally redundant storage (LRS):** three copies in a **single datacenter** in the primary region. It is the **lowest-cost** option. It protects against a server rack or drive failure, but not against a disaster that affects the whole datacenter.
- **Zone-redundant storage (ZRS):** three copies across **three availability zones** in the primary region. If one zone (datacenter) fails, the data is still available for reads and writes. Recommended for high availability within a region.

## Redundancy in a secondary region

For protection against a **regional disaster**, Azure can also copy your data to a **secondary region**, normally the primary region's **paired region**, hundreds of miles away. Data is copied to the secondary region **asynchronously**, and the secondary always keeps **three copies** using LRS.

- **Geo-redundant storage (GRS):** LRS in the primary region, plus LRS in the secondary region. Six copies in total.
- **Geo-zone-redundant storage (GZRS):** ZRS across zones in the primary region, plus LRS in the secondary region. The most protection: it survives a zone failure without a failover, and a region failure with one.

## Read access to the secondary region

With GRS or GZRS, the secondary copy is **not readable** until a **failover** makes the secondary region the new primary. If you need to **read** from the secondary region at any time, for example during an outage in the primary, choose:

- **Read-access geo-redundant storage (RA-GRS)**, or
- **Read-access geo-zone-redundant storage (RA-GZRS)**.

Your app then uses a secondary endpoint, such as `https://<account>-secondary.blob.core.windows.net`, for reads. Because replication is asynchronous, the secondary can be slightly behind the primary.

## Comparing the options

| Option | Copies | Where | Survives |
|---|---|---|---|
| **LRS** | 3 | One datacenter | Drive or rack failure |
| **ZRS** | 3 | Three zones in one region | Datacenter (zone) failure |
| **GRS** | 6 | One datacenter + secondary region | Region failure (after failover) |
| **GZRS** | 6 | Three zones + secondary region | Zone failure, and region failure (after failover) |
| **RA-GRS / RA-GZRS** | 6 | As GRS / GZRS | As above, plus reads from the secondary at any time |

More protection costs more. Not every option is available for every account type or region; premium accounts, for example, support LRS and ZRS only.

## A worked example

The learning company chooses **RA-GZRS** for course videos: a zone failure in the primary region doesn't interrupt anything, and if the whole region goes down, students can keep **watching** videos from the secondary region while the company plans a failover. For temporary processing files it can easily recreate, it uses a separate account with **LRS**, the cheapest option.

## Try it

1. In the Azure portal, start creating a storage account and open the **Redundancy** list on the Basics tab.
2. Compare the options offered for **Standard** and for **Premium** performance.
3. Cancel. Nothing was created.

## Exam tips

- **LRS**: one datacenter, cheapest. **ZRS**: three zones.
- **GRS**: LRS plus a secondary region. **GZRS**: ZRS plus a secondary region.
- **RA-** adds **read access** to the secondary region at any time.
- "Survive a region outage" points to **GRS or GZRS**; "read during an outage" points to **RA-GRS or RA-GZRS**.

## Key terms

- **Primary region**: where the storage account and your writes live.
- **Secondary region**: the paired region that holds geo-redundant copies.
- **Failover**: making the secondary region the new primary.
- **Asynchronous replication**: copying data after the write completes, so the copy may lag slightly.
