# Amazon S3 fundamentals: buckets, objects and storage classes

A company stores product images read thousands of times a day, invoices read once a quarter, and logs it must keep for seven years but will rarely open. **Amazon Simple Storage Service (Amazon S3)** can hold all three, but storing them the same way wastes money. The key decision is the **storage class**, chosen by how often data is read and how quickly it is needed.

## Buckets, keys and objects

- A **bucket** is a container for objects. Its name is unique across all of AWS, and it lives in one Region you choose.
- An **object** is the data plus metadata, from zero bytes up to **50 TB**. A single upload (`PUT`) is limited to 5 GB; larger objects use multipart upload.
- Each object has a **key**, its full name, for example `images/shoes/red.jpg`. The part before the last slash is a **prefix**. The console shows prefixes as folders, but S3 has a flat structure.
- S3 is designed for **99.999999999% (11 nines) durability**, storing data redundantly across at least three Availability Zones in most classes.
- S3 gives **strong read-after-write consistency**: after a successful write or delete, every read and list returns the latest state.

## Object, file and block storage

| | Object (Amazon S3) | File (Amazon EFS, Amazon FSx) | Block (Amazon EBS) |
|---|---|---|---|
| Access | API over HTTPS | Network file share (NFS, SMB) | A disk attached to an instance |
| Change data | Replace the whole object | Edit files in place | Edit any block |
| Scale | Practically unlimited | Grows with use | Sized per volume |
| Typical use | Media, backups, data lakes, static sites | Shared folders | Boot disks, databases |

## Storage classes

| Class | Use for | Availability Zones | Minimum storage | Retrieval |
|---|---|---|---|---|
| S3 Standard | Frequently read data | 3 or more | None | Milliseconds, no fee |
| S3 Intelligent-Tiering | Unknown or changing access | 3 or more | None | Milliseconds for frequent and infrequent tiers; small per-object monitoring fee, no retrieval fee |
| S3 Standard-IA | Infrequent but immediate access | 3 or more | 30 days | Milliseconds, per-GB fee |
| S3 One Zone-IA | Infrequent, re-creatable data | 1 | 30 days | Milliseconds, per-GB fee |
| S3 Express One Zone | Highest performance, single-digit ms | 1 (you choose) | 1 hour | Milliseconds |
| S3 Glacier Instant Retrieval | Archives read about once a quarter | 3 or more | 90 days | Milliseconds, higher per-GB fee |
| S3 Glacier Flexible Retrieval | Archives; restore in minutes to hours | 3 or more | 90 days | Restore first: expedited minutes, standard hours, bulk longer |
| S3 Glacier Deep Archive | Long-term archives, compliance | 3 or more | 180 days | Restore within 12 hours (standard) or 48 hours (bulk) |

Going down the table, storage gets cheaper while reads get slower and more expensive. Deleting an object before its minimum duration still charges for the minimum. Standard-IA and One Zone-IA also bill small objects as at least 128 KB. Check the current pricing page for prices.

**S3 Intelligent-Tiering** moves each object between access tiers automatically, based on its own access history, so it suits data with unknown or changing patterns. **S3 Express One Zone** stores data in **directory buckets** in a single Availability Zone you choose, so you can place it next to your compute.

## Worked example

| Data | Pattern | Class |
|---|---|---|
| Product images | Read all day | S3 Standard |
| Invoices | Read occasionally, must open at once | S3 Standard-IA |
| Seven-year logs | Almost never read; hours to restore is fine | S3 Glacier Deep Archive |
| User uploads | Unknown popularity | S3 Intelligent-Tiering |

Lifecycle rules can move objects down the staircase automatically as they age.

## Everyday features

- **Static website hosting**: a bucket serves HTML, CSS, JavaScript and images from a website endpoint (HTTP only). Put **Amazon CloudFront** in front for HTTPS, caching and a private bucket.
- **S3 event notifications**: when objects are created, deleted or restored, S3 sends an event to **AWS Lambda**, **Amazon SQS**, **Amazon SNS** or **Amazon EventBridge**, which starts processing.

## Try it

1. In the Amazon S3 console, choose **Create bucket**, enter a globally unique name, keep the defaults and create it.
2. Upload a small file. Under **Properties**, set **Storage class** to **Standard-IA**.
3. Open the object and look at its key, size, storage class and ETag.
4. Clean up: delete the object, then the bucket.

## Exam tips

- "Unknown or changing access patterns" points to S3 Intelligent-Tiering.
- "Rarely accessed, retrieval within hours" points to Glacier Flexible Retrieval or Deep Archive; "within 12 to 48 hours, lowest cost" to Deep Archive.
- "Rarely accessed but needs millisecond retrieval" points to Glacier Instant Retrieval or Standard-IA.
- "Infrequent and easily re-created" points to One Zone-IA; never choose it for the only copy of important data.
- Watch minimum storage durations: short-lived objects in IA or Glacier classes can cost more than Standard.

## Key terms

- **Key**: the full name of an object in a bucket.
- **Prefix**: the start of a key, shown as a folder.
- **Storage class**: the price and access trade-off for an object.
- **Minimum storage duration**: the shortest period an object is billed for in a class.
- **Retrieval fee**: a per-GB charge to read data from an infrequent or archive class.
