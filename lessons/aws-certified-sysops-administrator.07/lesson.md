# Amazon S3 performance and data transfer: multipart, Transfer Acceleration, DataSync and lifecycle

Amazon S3 scales almost without limit, but how you use it still decides how fast uploads finish and how much the bill is. A 50 GB backup that crawls from another continent, an application that hammers a single prefix, and millions of objects sitting in S3 Standard years after anyone read them are all fixable with the right features.

## Request rates and prefixes

S3 supports at least **3,500 PUT/COPY/POST/DELETE** and **5,500 GET/HEAD requests per second per prefix** in a bucket, and there is no limit to the number of prefixes. A prefix is the part of the key before the object name, such as `logs/2026/12/`.

- Spread heavy workloads across **several prefixes** to multiply the request rate.
- S3 scales up gradually; a sudden jump can return **503 Slow Down** errors for a while. SDKs retry with backoff.
- **Byte-range fetches** (`Range` header) download parts of a large object in parallel, or just the part you need.

## Multipart upload

Multipart upload splits an object into parts that upload in parallel and can be retried one at a time.

- Recommended for objects over **100 MB**; required over **5 GB** (a single PUT is limited to 5 GB). Up to 10,000 parts and objects up to the current maximum object size.
- The AWS CLI (`aws s3 cp`) and SDKs use multipart automatically above a threshold. The ETag of a multipart object ends in `-N`, the number of parts.
- **Incomplete uploads still cost storage.** Add a lifecycle rule: **AbortIncompleteMultipartUpload** after a few days.

## S3 Transfer Acceleration

Transfer Acceleration routes uploads and downloads through the nearest **Amazon CloudFront edge location**, then over the AWS network to the bucket's Region.

- Turn it on per bucket and use the endpoint `bucketname.s3-accelerate.amazonaws.com`.
- Helps most for **long distances** and large objects; you pay only when it is faster. The bucket name can't contain periods.
- Combine it with multipart upload for big files from far away.

## AWS DataSync

DataSync is a managed service for **moving large amounts of data online**, once or on a schedule.

- **Sources**: NFS and SMB shares, HDFS, object storage, other clouds, and AWS storage.
- **Destinations**: Amazon S3, Amazon EFS and the Amazon FSx family.
- For on-premises sources you deploy a **DataSync agent** (a VM) near the data; it uses parallel transfers, encryption in transit, **integrity verification**, filters, scheduling and bandwidth limits.

Choose DataSync to migrate a file server or keep copies in sync. Choose **AWS Snowball Edge** when the network is too slow for the volume of data, and **AWS Transfer Family** when partners need SFTP, FTPS or FTP into S3.

## Storage classes

| Class | Use for | Notes |
|---|---|---|
| S3 Standard | frequently accessed data | default |
| S3 Intelligent-Tiering | unknown or changing access | moves objects between tiers automatically for a small monitoring fee |
| S3 Standard-IA | infrequent access, fast retrieval | per-GB retrieval fee, 30-day minimum |
| S3 One Zone-IA | re-creatable infrequent data | one Availability Zone |
| S3 Glacier Instant Retrieval | archive read about once a quarter | millisecond access |
| S3 Glacier Flexible Retrieval | archive, minutes to hours | |
| S3 Glacier Deep Archive | long-term archive, hours | lowest cost |
| S3 Express One Zone | single-digit millisecond access | directory buckets in one AZ |

## S3 Lifecycle

Lifecycle rules act on objects by prefix, tag or size:

- **Transitions**: for example, Standard to Standard-IA after 30 days, to Glacier Flexible Retrieval after 90.
- **Expirations**: delete objects, or noncurrent versions, after a number of days.
- **Abort incomplete multipart uploads**.

Rules run once a day, asynchronously, so changes are not instant.

## S3 Storage Lens

Storage Lens gives usage and activity metrics across accounts and Regions, with a free default dashboard and recommendations, such as buckets without a lifecycle rule for incomplete uploads, or buckets growing fastest.

## Try it

1. In CloudShell, create a 200 MB file with `dd` and upload it with `aws s3 cp`.
2. Run `aws s3api head-object` on it and look for `-N` at the end of the ETag.
3. Add a lifecycle rule that aborts incomplete uploads after 1 day.
4. Clean up: empty and delete the bucket.

## Exam tips

- Big upload from far away: Transfer Acceleration plus multipart upload.
- Big file, flaky network: multipart upload (retry one part, not the whole file).
- Migrate or sync a file share to S3, EFS or FSx: DataSync.
- Unknown access patterns: Intelligent-Tiering. Hidden storage cost: incomplete multipart uploads.
- Many 503 Slow Down errors: spread keys across prefixes and retry with backoff.

## Key terms

- **Prefix**: the key path before an object's name.
- **Multipart upload**: uploading an object in parallel parts.
- **Transfer Acceleration**: S3 uploads and downloads through CloudFront edge locations.
- **Lifecycle rule**: an automatic transition or expiration.
