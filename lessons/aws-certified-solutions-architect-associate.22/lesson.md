# Moving data: AWS DataSync, AWS Transfer Family, AWS Snow Family and AWS Storage Gateway

Getting data into AWS is a question of amount, bandwidth, deadline and what happens afterwards. Some data moves once; some keeps arriving from partners; some must stay usable on premises while it lives in AWS. Each case has its own service.

## Work out the transfer time first

**Transfer time = data size / usable bandwidth.**

Example: 50 TB over a 100 Mbps line.

- 50 TB = 400 terabits = 400,000,000 megabits.
- 400,000,000 / 100 = 4,000,000 seconds, about **46 days** at full line speed, with nothing else using the line.
- In practice the line is shared and runs below its rated speed, so plan for longer.

If the result is longer than the deadline, transfer the data **offline**. If you will move large amounts regularly, consider **AWS Direct Connect** for a dedicated, consistent private connection (it takes time to provision and is charged per port hour and per GB out; check the current pricing page).

## Offline transfer

The exam guide lists the **AWS Snow Family**: rugged devices that AWS ships to you; you copy data locally and ship the device back for loading into S3. The family has changed:

- **AWS Snowmobile** and **AWS Snowcone** are discontinued.
- **AWS Snowball Edge** has been open only to existing customers since 7 November 2025.
- **New customers** use **AWS Data Transfer Terminal** (bring your own storage devices to an AWS location and upload over a high-speed connection) or devices and services from AWS partners.

In design questions, offline transfer is still the answer when the network can't meet the deadline.

## AWS DataSync

- Online transfer service. An **agent** (a VM near the source) reads from **NFS**, **SMB**, **HDFS** or object storage, including other clouds; AWS-to-AWS transfers need no agent.
- Destinations: **Amazon S3** (any storage class), **Amazon EFS** and **Amazon FSx**.
- Scheduled **tasks**, incremental copies, **data integrity verification**, encryption in transit, and a **bandwidth limit** so business traffic isn't affected.
- Uses: one-time migration, regular replication, moving cold data to S3.

## AWS Transfer Family

- Fully managed endpoints for **SFTP**, **FTPS**, **FTP** and **AS2**, storing files in **S3** or **EFS**.
- Partners keep their existing clients and scripts; you run no file transfer servers.
- Users authenticate with service-managed keys or a custom identity provider. FTP (unencrypted) is available only inside a VPC.

## AWS Storage Gateway

Runs on premises (VM or hardware appliance) and gives local applications access to AWS storage, with a local cache.

| Type | Protocol on premises | Stored in AWS | Use |
|---|---|---|---|
| **S3 File Gateway** | NFS, SMB | Objects in S3 | File shares backed by S3; backups and archives |
| **FSx File Gateway** | SMB | Amazon FSx for Windows File Server | Low-latency local access to FSx; no longer offered to new customers, so check the documentation |
| **Volume Gateway** | iSCSI | S3, with EBS snapshots | Block volumes: **cached** (primary data in AWS) or **stored** (primary data on premises, backed up to AWS) |
| **Tape Gateway** | iSCSI virtual tape library | S3, archived to S3 Glacier storage classes | Replace physical tapes without changing backup software |

## DataSync vs Storage Gateway

| | AWS DataSync | AWS Storage Gateway |
|---|---|---|
| Purpose | Move or replicate data into AWS | Keep using AWS storage from on premises |
| Pattern | Scheduled copy jobs | Always-on local access with a cache |
| Typical requirement | "Migrate", "replicate nightly" | "Hybrid", "local access", "replace tapes" |

## Worked example

1. 50 TB video archive: about 46 days over the line, deadline is three weeks, so it goes offline through AWS Data Transfer Terminal.
2. New files after the bulk copy: DataSync runs nightly from the file server to S3, limited to half the bandwidth during office hours.
3. Partners: Transfer Family SFTP endpoint writing to an S3 bucket.
4. Office staff: S3 File Gateway presents an SMB share backed by S3, with recent files cached locally.

## Try it

1. Open **AWS DataSync > Tasks > Create task** and look at the source location types. Cancel.
2. Open **AWS Transfer Family > Create server** and look at the protocol and identity provider options. Cancel.
3. Open **AWS Storage Gateway > Create gateway** and compare the gateway types. Cancel.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- Scenario questions give data size and bandwidth: calculate the time first; if it misses the deadline, choose offline transfer.
- "Migrate or regularly sync NFS or SMB file shares to S3, EFS or FSx" points to DataSync.
- "Partners must keep using SFTP" points to AWS Transfer Family.
- "On-premises applications need local access to data stored in S3" points to S3 File Gateway; "replace physical tape" points to Tape Gateway.
- "Ongoing large transfers with consistent performance" points to Direct Connect.

## Key terms

- **Usable bandwidth**: the share of a line's speed available for the transfer.
- **DataSync agent**: a VM that reads source storage for DataSync.
- **AS2**: a protocol for business-to-business document exchange.
- **Cached volume**: Volume Gateway mode with primary data in AWS and hot data cached locally.
- **Virtual tape library (VTL)**: tape drives and tapes presented by Tape Gateway.
