# Object storage compared: Amazon S3, Azure Blob Storage and Cloud Storage, with storage classes and lifecycle rules

A company keeps every customer invoice for seven years. In the first month people open them often; after a year almost nobody does. Paying top price to store old invoices that nobody reads wastes money. Object storage on every cloud lets you match the price to how often data is read, move data automatically as it ages, and keep it private while still sharing single files safely.

## The names

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Service | Amazon S3 | Azure Blob Storage | Cloud Storage |
| Top-level container | Bucket | Storage account, then containers | Bucket |
| One stored file | Object | Blob | Object |

On Azure, you first create a **storage account**, which sets the region, redundancy and some defaults. Inside it you create **containers**, and inside those, **blobs**.

## Durability and redundancy

All three keep several copies of your data on different devices, so losing a disk doesn't lose your data. How widely the copies are spread depends on your choices:

- **Amazon S3**: S3 Standard stores data across at least three Availability Zones in a region. Some classes store data in a single zone at a lower price.
- **Azure Blob Storage**: you choose the redundancy for the storage account. **LRS** keeps copies in one data centre, **ZRS** across zones in a region, **GRS** copies to a second, paired region, and **GZRS** combines zones with a second region.
- **Cloud Storage**: you choose a **regional**, **dual-region** or **multi-region** location for the bucket.

## Storage classes by access

Data that is read often should sit in a "hot" class; data that is rarely read can go to cooler, cheaper classes.

| Access pattern | Amazon S3 | Azure Blob Storage | Cloud Storage |
|---|---|---|---|
| Frequent | S3 Standard | Hot tier | Standard |
| Infrequent | S3 Standard-IA | Cool tier, cold tier | Nearline, Coldline |
| Archive | S3 Glacier storage classes | Archive tier | Archive |
| Automatic | S3 Intelligent-Tiering | Lifecycle rules | Autoclass |

The trade-off: **colder classes are cheaper to keep but cost more to read**, and many have a **minimum storage duration**, so deleting or moving an object early still charges for the minimum period. Some archive classes also take time to retrieve data. Check each provider's pricing page for current rates and minimums.

Think of a home: the kitchen shelf for daily things, the loft for seasonal ones, and a storage unit across town for the boxes you rarely open.

## Lifecycle rules, versioning and soft delete

**Lifecycle rules** act on objects automatically by age or other conditions. For example: move invoices to an infrequent-access class after 30 days, to an archive class after 90 days, and delete them after seven years.

**Versioning** keeps older versions when an object is overwritten or deleted, so you can recover from mistakes. **Soft delete** keeps deleted data for a set retention period before removing it for good. Both protect against accidents and some attacks, and both store extra data, so pair versioning with a lifecycle rule that removes old versions after a while.

## Access: private by default

On all three clouds, new buckets and containers are **private by default**. Each provider also has settings that block public access at the bucket, account or organisation level: **S3 Block Public Access**, Azure's setting to disallow anonymous blob access, and **public access prevention** in Cloud Storage. Leave them on unless you have a clear reason.

To share one file with someone, use a **time-limited signed link** instead of making data public:

- **S3 presigned URLs**
- **Azure SAS tokens** (shared access signatures)
- **Cloud Storage signed URLs**

The link works only for the object and the time you choose. If it leaks, it stops working when it expires, which limits the damage.

## Static websites

Object storage can serve a static website made of HTML, CSS, images and JavaScript:

- **Amazon S3** static website hosting
- **Azure Blob Storage** static website
- **Cloud Storage** behind a load balancer

A content delivery network (CDN) in front is common, for speed and HTTPS on your own domain.

## A worked example

The invoice archive, on any of the three clouds:

1. A private bucket (or a container in a storage account) with public access blocked.
2. Zone-redundant storage in the company's region.
3. A lifecycle rule: hot for 30 days, infrequent access after 30, archive after 90, delete after seven years.
4. Versioning on, with old versions deleted after 30 days.
5. When a customer asks for an old invoice, the app creates a signed link valid for 15 minutes.

## Try it

1. Open the storage pricing page of one provider.
2. Find the storage classes or tiers, and the minimum storage duration for the coolest ones.
3. Find the lifecycle rules page in the documentation and read one example rule.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Putting data that is read every day into an archive class and paying high read costs.
- Turning off public access blocking to share one file, instead of using a signed link.
- Enabling versioning without a rule to remove old versions.
- Forgetting minimum storage durations when moving or deleting data early.

## Key terms

- **Bucket or container**: the place objects are stored.
- **Storage class or tier**: a price and performance level matched to how often data is read.
- **Redundancy**: how many copies are kept, and how widely they are spread.
- **Lifecycle rule**: an automatic action, such as move or delete, based on an object's age.
- **Versioning**: keeping earlier versions of objects.
- **Signed URL or SAS token**: a time-limited link to one object.
