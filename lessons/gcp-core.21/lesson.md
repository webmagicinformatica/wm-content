# Cloud Storage: buckets, objects, storage classes and locations

A team keeps nightly database exports, product photos for a website, and seven years of invoices that auditors might ask for once. All three are files, but they are used very differently. Cloud Storage can hold all of them, and two choices you make up front, the location and the storage class, decide how available the data is and what it costs.

## What Cloud Storage is

Cloud Storage is Google Cloud's **object storage** service. You don't attach it to a VM like a disk. You put files in and get them back over an API, the console or the `gcloud storage` command.

- A **bucket** is a container for your data. It belongs to one project.
- An **object** is a file plus its **metadata**, such as content type, size and custom key-value pairs.
- Objects are addressed as `gs://BUCKET/OBJECT`, for example `gs://example-reports-2731/daily/sales.csv`.

By default the namespace is **flat**. The `/` in `daily/sales.csv` is part of the object's name; the console simply shows it as a folder. If you need real folders, for example for file-system style tools or analytics workloads that rename directories, you can create a bucket with **hierarchical namespace** turned on.

Cloud Storage replaces the older `gsutil` tool with `gcloud storage`. Use `gcloud storage` for new work.

## Bucket names and locations

Bucket names are **globally unique** across all of Google Cloud, not just your project. They are also visible in URLs, so never put personal or secret information in a name.

When you create a bucket you choose a **location type**:

| Location type | What it means | Typical use |
|---|---|---|
| Region | Data stored in one region, such as `europe-west1` | Data used by compute in the same region; lowest latency for it |
| Dual-region | Data stored in two specific regions | Higher availability with a known pair of regions; optional **turbo replication** for faster replication between them |
| Multi-region | Data spread across a large area, such as `US` or `EU` | Content served to users across a continent |

You choose the location when you create the bucket, so plan it up front. Changing it later is not a simple setting.

## Storage classes

Every object has a **storage class**. All classes give the same millisecond access and the same durability. What changes is the price of storing data compared with the price of reading it.

| Class | Minimum storage duration | Good for |
|---|---|---|
| Standard | None | Data used often |
| Nearline | 30 days | Data read about once a month or less |
| Coldline | 90 days | Data read about once a quarter or less |
| Archive | 365 days | Data kept for years and rarely read |

Colder classes have a **lower storage price** but **higher retrieval costs**, and if you delete or move an object before its minimum duration, you are charged as if it stayed that long. Check the current pricing page for the numbers.

A bucket has a **default storage class** that new objects get. If you don't know how often data will be read, turn on **Autoclass**: it moves each object between classes automatically, based on how it is actually used.

## The commands

```bash
gcloud storage buckets create gs://example-reports-2731 \
    --location=europe-west1 --default-storage-class=STANDARD

gcloud storage cp sales.csv gs://example-reports-2731/daily/
gcloud storage ls gs://example-reports-2731/daily/
gcloud storage objects describe gs://example-reports-2731/daily/sales.csv

gcloud storage rsync ./photos gs://example-reports-2731/photos --recursive
gcloud storage rm gs://example-reports-2731/daily/sales.csv
```

- `cp` copies files in either direction, `ls` lists, `rm` deletes.
- `rsync` makes a destination match a source, copying only what changed.
- `objects describe` shows an object's metadata, including its storage class.

## Moving a lot of data

- **`gcloud storage`** can split a large file into parts and upload them in parallel (parallel composite uploads).
- **Storage Transfer Service** copies data from other clouds, from lists of URLs, from on-premises file systems or between buckets, once or on a schedule.
- **Transfer Appliance** is a physical device Google ships to you for very large offline transfers when the network would take too long.

## When you need a file system instead

Object storage is not a mounted disk. If an app needs a shared file system:

- **Filestore** is managed NFS file storage.
- **Google Cloud NetApp Volumes** offers managed NetApp file storage.
- **Managed Lustre** serves high-performance workloads such as AI training and HPC.

## Worked example

The team creates a regional bucket in `europe-west1` with Standard as the default class for the nightly exports, because the analytics jobs run in that region. Product photos go in a multi-region `EU` bucket, close to customers across Europe. The invoices go in a bucket whose default class is Archive, because they must be kept for years and are almost never read.

## Try it

1. Open Cloud Shell and create a bucket with a unique name: `gcloud storage buckets create gs://YOUR-UNIQUE-NAME --location=us-central1`.
2. Create a file and copy it in: `echo hello > hello.txt` then `gcloud storage cp hello.txt gs://YOUR-UNIQUE-NAME/test/`.
3. List it with `gcloud storage ls gs://YOUR-UNIQUE-NAME/test/` and check its storage class with `gcloud storage objects describe gs://YOUR-UNIQUE-NAME/test/hello.txt`.
4. Open **Cloud Storage > Buckets** in the console and browse the `test/` folder.
5. Clean up: `gcloud storage rm --recursive gs://YOUR-UNIQUE-NAME` deletes the objects and the bucket.

## Exam tips

- Rarely read data with a long retention points to Archive or Coldline; data read about monthly points to Nearline; unknown patterns point to Autoclass.
- Remember the minimum durations: Nearline 30 days, Coldline 90 days, Archive 365 days. Early deletion is charged.
- All classes have the same millisecond access; colder classes trade storage price for retrieval cost.
- Large transfers from another cloud or on a schedule mean Storage Transfer Service; huge offline transfers mean Transfer Appliance.
- A shared POSIX file system for VMs means Filestore, not Cloud Storage.

## Key terms

- **Bucket**: a globally uniquely named container for objects.
- **Object**: a file plus metadata, addressed as `gs://bucket/object`.
- **Location type**: region, dual-region or multi-region.
- **Storage class**: Standard, Nearline, Coldline or Archive.
- **Autoclass**: automatic class changes based on access.
- **Storage Transfer Service**: managed data copying into Cloud Storage.
