# Block, file and object storage: what each is for

A team moves three things to the cloud: a database server, a shared folder that several servers use, and millions of photos that users upload. If they put all three on the same kind of storage, at least two will be slow, expensive or awkward. Cloud storage comes in three main types, **block**, **file** and **object**, and each fits a different job.

Think of it this way: block storage is your laptop's own drive, file storage is the shared office drive, and object storage is a huge warehouse where every box has a label and an address.

## Block storage

**Block storage** is a raw disk for one machine. The operating system formats it with a file system and uses it like a local drive. It is fast and has low latency, which is the delay before each read or write starts.

- Used for: operating system disks and databases.
- Usually attached to **one VM at a time** (some services allow limited sharing for special cases).
- You can change part of a file in place, because the system reads and writes small blocks.
- Examples: **Amazon EBS**, **Azure managed disks**, **Persistent Disk** and **Hyperdisk** on Google Cloud.

## File storage

**File storage** is a shared network folder. Many machines mount it at the same time over standard protocols: **NFS**, common on Linux, or **SMB**, common on Windows. Everyone sees the same folders and files, and the service handles the file locking that stops two machines from damaging the same file.

- Used for: shared content for a group of web servers, home directories, and applications that expect a shared drive.
- Examples: **Amazon EFS** and **Amazon FSx** on AWS, **Azure Files**, and **Filestore** on Google Cloud.

## Object storage

**Object storage** keeps each file as an **object**: the data itself, a **key** (its name, such as `photos/2026/beach.jpg`), and **metadata** describing it. Objects live in a **bucket**, or a **container** on Azure. You reach them over HTTPS with API calls, not by mounting a drive.

- Practically unlimited in size, cheap per gigabyte and designed to be very durable, with several copies kept for you.
- You replace a whole object to change it; you don't edit part of it in place.
- Used for: backups, images and video, logs, data lakes and static websites.
- Examples: **Amazon S3**, **Azure Blob Storage**, **Cloud Storage** on Google Cloud.

## How they differ

| | Block | File | Object |
|---|---|---|---|
| Who attaches | One machine | Many machines at once | Any client with permission, over the network |
| How you reach it | As a local disk | A mounted folder (NFS or SMB) | HTTPS requests and APIs |
| Edit part of a file | Yes | Yes | No, replace the whole object |
| How big it grows | The size you set | Grows with use, within service limits | Practically unlimited |
| Relative price per GB | Middle | Usually highest | Lowest |

Prices differ by provider, region and performance tier, so check the current pricing pages before you compare.

## Temporary local disks versus persistent storage

Some VM sizes include a fast **local SSD** physically attached to the host. It is very quick, but the data on it is temporary: it can vanish when the VM stops or moves to another host. Persistent block storage, such as Amazon EBS, Azure managed disks or Persistent Disk, survives stops and restarts. Use local SSDs only for caches and scratch files.

## A quick picker

| Need | Choose |
|---|---|
| A database server's disk | Block |
| A shared drive for several servers | File |
| User uploads, media and backups | Object |
| A static website's files | Object |

## A worked example

An online learning site has three storage needs:

1. Its database runs on a VM with a **block** storage disk, for fast, small reads and writes.
2. Its three web servers share uploaded course templates through a **file** share mounted on each one.
3. Learners' video submissions and nightly database backups go into **object** storage, where they can grow for years at a low price.

## Try it

1. Open the storage section of a cloud console you have access to.
2. Find the block, file and object storage services, using the names above.
3. For each one, note how it is reached: attached to a VM, mounted as a folder or accessed over HTTPS.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Keeping important data on a temporary local SSD.
- Using block storage for files many servers must share.
- Trying to mount object storage like a normal disk and expecting it to behave like one.
- Choosing file storage for backups that object storage would keep far more cheaply.

## Key terms

- **Block storage**: a raw disk for one machine, formatted with a file system.
- **File storage**: a shared network folder mounted by many machines.
- **Object storage**: data stored as objects with keys and metadata in buckets, reached over HTTPS.
- **NFS and SMB**: the standard protocols for sharing files over a network.
- **Bucket**: a container for objects.
- **Latency**: the delay before a read or write starts.
- **Local SSD**: fast storage attached to the host, whose data is temporary.
