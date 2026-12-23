# Shared file storage: Amazon EFS, Amazon FSx and Amazon S3 Files

EBS volumes attach to one instance at a time (Multi-Attach aside). When many servers, containers or functions need the **same files**, you need shared file storage. AWS offers several, and exam questions usually give you one clue that picks the right one: Windows, high-performance computing, several protocols, or data that already lives in Amazon S3.

## Amazon EFS

Amazon Elastic File System is a managed **NFS** file system for Linux workloads on EC2, containers (ECS, EKS) and Lambda.

- **Regional** file systems store data across several Availability Zones; **One Zone** file systems cost less and use one AZ.
- It grows and shrinks automatically; you pay for storage used.
- **Throughput modes**: **Elastic** (scales with the workload, the recommended default), **Provisioned** (a fixed throughput you set), **Bursting** (throughput grows with stored size, using credits).
- **Storage classes**: Standard, Infrequent Access and Archive, with **lifecycle policies** that move files not read for a number of days and can move them back on access.
- **Access points** give an application its own root directory and a fixed POSIX user and group, which is useful for containers and Lambda.
- Encryption at rest with AWS KMS, and in transit with TLS using the EFS mount helper.

### Mount targets

An EFS file system is reached through **mount targets**, one per Availability Zone, each with an IP address in a subnet and its own **security groups**. The security group must allow **inbound TCP 2049 (NFS)** from the clients.

## The Amazon FSx family

| Service | Protocols | Pick it when |
|---|---|---|
| **FSx for Windows File Server** | SMB | Windows applications, Active Directory integration, DFS namespaces |
| **FSx for Lustre** | Lustre client | HPC, machine learning training, media rendering; links to an S3 bucket as a data repository |
| **FSx for NetApp ONTAP** | NFS, SMB, iSCSI, NVMe/TCP | several protocols, migrating NetApp, snapshots, replication, automatic tiering |
| **FSx for OpenZFS** | NFS | migrating ZFS or Linux file servers, very low latency |

FSx for Windows File Server joins AWS Managed Microsoft AD or your self-managed Active Directory, and supports Multi-AZ deployments. FSx for Lustre has **scratch** file systems (temporary, cheapest) and **persistent** ones (replicated within an AZ).

## Amazon S3 Files

Amazon S3 Files, launched in April 2026, gives **NFS file system access to data in an S3 bucket**. EC2 instances, containers and Lambda functions mount it like a file system, while the data stays as objects in the bucket, so applications that need files and tools that use the S3 API can work on the same data. It is built on Amazon EFS technology. Pick it when the data **already lives in S3** and an application needs file access without copying it. Features and Regions are new and changing: check the current S3 Files documentation.

## Choosing quickly

1. Windows or SMB with Active Directory: **FSx for Windows File Server**.
2. HPC or ML training at very high throughput, often with data in S3: **FSx for Lustre**.
3. Several protocols, or NetApp features: **FSx for NetApp ONTAP**.
4. Shared Linux files for EC2, containers or Lambda: **Amazon EFS**.
5. Data already in S3 that needs file access: **Amazon S3 Files**.

## Troubleshooting mounts

When `mount` hangs or times out:

- **Security group**: the mount target's group must allow TCP 2049 from the client (best: from the client's security group).
- **Network ACLs**: allow 2049 in and the return ephemeral ports out.
- **DNS**: the file system DNS name needs **DNS resolution and DNS hostnames** turned on in the VPC, and a mount target in the client's Availability Zone (or use the mount target IP).
- **Mount helper**: install `amazon-efs-utils` and mount with `-t efs -o tls`.
- **Permissions**: if the file system policy requires IAM authorisation, the client role needs `elasticfilesystem:ClientMount` (and `ClientWrite`), and mount with `-o tls,iam`.

## Performance tips

- Use **Elastic** throughput unless you have a steady, known need.
- Many small files and lots of metadata operations are slower than large sequential reads; parallelise across clients and threads.
- Watch `PercentIOLimit`, `BurstCreditBalance` (Bursting mode) and `ClientConnections` in CloudWatch.

## Try it

1. Create an EFS file system with the defaults in the default VPC.
2. Open its **Network** tab and check the mount targets and their security groups.
3. Choose **Attach** to see the mount commands for the mount helper and NFS client.
4. Delete the file system when done.

## Exam tips

- Windows plus Active Directory: FSx for Windows File Server.
- HPC with S3 data: FSx for Lustre.
- NFS, SMB and iSCSI from one service: FSx for NetApp ONTAP.
- Mount timing out: security group on TCP 2049 first.
- File access to existing S3 data without copying: S3 Files.

## Key terms

- **Mount target**: an EFS network endpoint in one Availability Zone.
- **Access point**: an EFS entry point with a fixed root directory and user.
- **Throughput mode**: how EFS decides how much throughput you get.
