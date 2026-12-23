# Shared file storage: Amazon EFS and Amazon FSx

Ten web servers need to read and write the same folder of uploads. An EBS volume belongs to one instance (or a few, with Multi-Attach, in one AZ), and Amazon S3 is object storage, not a file system that applications open and edit files on. **Shared file storage** fills that gap: **Amazon EFS** for Linux, and the **Amazon FSx** family for Windows, high-performance and specialist file systems.

## Amazon EFS

- A managed **NFS** (v4.0 and v4.1) file system for **Linux** clients: EC2 instances, Amazon ECS and Amazon EKS containers, and AWS Lambda functions.
- Clients in several Availability Zones mount it at once through a **mount target** in each AZ. All see the same files.
- **Elastic**: no size to set. It grows and shrinks with your files, and you pay for storage used.
- **File system types**: **Regional** (data stored across multiple AZs, for production) or **One Zone** (one AZ, lower cost, for re-creatable data or development).
- **Storage classes**: **Standard**, **Infrequent Access (IA)** and **Archive**. **Lifecycle management** moves files not accessed for a chosen period to IA or Archive, and can move them back on access. Reads from IA and Archive have a per-GB charge.
- **Throughput modes**: **Elastic** (scales automatically with the workload, pay for what you use; the recommended default), **Provisioned** (a fixed level you set) and **Bursting** (scales with the amount stored).
- Security: security groups on mount targets, IAM authorization, **EFS access points** for per-application root directories and users, and encryption at rest with KMS and in transit with TLS.
- **AWS Backup** protects EFS; **EFS replication** copies a file system to another Region or AZ.

## Amazon FSx

| File system | Protocols | Built for |
|---|---|---|
| **FSx for Windows File Server** | SMB | Windows applications and users; integrates with Microsoft Active Directory (AWS Managed Microsoft AD or self-managed), NTFS permissions, DFS namespaces, shadow copies; Single-AZ or Multi-AZ |
| **FSx for Lustre** | Lustre client | High-performance computing, machine learning training, media rendering; sub-millisecond latency and very high throughput; links to an **S3 bucket** to present objects as files and write results back; scratch (temporary) or persistent deployments |
| **FSx for NetApp ONTAP** | NFS, SMB, iSCSI | Moving NetApp workloads; multi-protocol access to the same data, NetApp snapshots, cloning, SnapMirror replication, compression and deduplication, automatic tiering to a lower-cost capacity pool |
| **FSx for OpenZFS** | NFS | Moving ZFS-based Linux file servers; ZFS snapshots and clones, low latency |

With FSx you choose a storage capacity and throughput when you create the file system, and can increase them later.

## Choosing storage

| Requirement | Choose |
|---|---|
| Objects at any scale over HTTPS: media, backups, data lakes, static sites | Amazon S3 |
| A disk for one instance: boot volume, database files | Amazon EBS |
| A shared file system for many Linux clients across AZs | Amazon EFS |
| A Windows SMB share with Active Directory | FSx for Windows File Server |
| HPC or ML that needs very fast file access to S3 data | FSx for Lustre |
| NFS, SMB and iSCSI from one system, or moving from NetApp | FSx for NetApp ONTAP |
| Moving a ZFS file server | FSx for OpenZFS |

## EFS vs FSx for Windows File Server

| | Amazon EFS | FSx for Windows File Server |
|---|---|---|
| Protocol | NFS | SMB |
| Clients | Linux | Windows (and SMB clients) |
| Permissions | POSIX (Linux users and groups) | Active Directory users, NTFS ACLs |
| Capacity | Grows automatically | You set it, and can grow it |

## Worked example

A company runs a Linux web tier of ten instances across three AZs that share uploaded images, a Windows-based finance application with a shared drive, and a weekly ML training job reading 50 TB from S3. It uses **EFS** (Regional, elastic throughput, lifecycle to IA after 30 days) for the web tier, **FSx for Windows File Server** (Multi-AZ, joined to its AWS Managed Microsoft AD) for finance, and **FSx for Lustre** (scratch, linked to the training bucket) created for each training run and deleted afterwards.

## Try it

1. In the Amazon EFS console, choose **Create file system**, keep the default VPC and **Regional** type, and create it.
2. Open it and look at **Network**: one mount target per AZ. Under **General**, note the throughput mode and lifecycle policy.
3. Choose **Attach** to see the mount command for an instance.
4. Clean up: delete the file system (type its ID to confirm).

## Exam tips

- "Shared file system for Linux instances in several AZs" points to Amazon EFS.
- "Windows file share with Active Directory" or "SMB" points to FSx for Windows File Server.
- "High-performance computing" or "ML training reading from S3 with sub-millisecond latency" points to FSx for Lustre.
- "Migrate NetApp" or "NFS, SMB and iSCSI from the same storage" points to FSx for NetApp ONTAP.
- "Reduce EFS cost for files rarely accessed" points to lifecycle management to Infrequent Access or Archive.

## Key terms

- **NFS**: Network File System, the Linux file-sharing protocol.
- **SMB**: Server Message Block, the Windows file-sharing protocol.
- **Mount target**: an EFS network endpoint in one AZ.
- **Lifecycle management**: moving cold files to cheaper storage classes automatically.
- **Lustre**: a parallel file system for high-performance computing.
