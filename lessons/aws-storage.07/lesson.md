# Hybrid storage and instance store: AWS Storage Gateway, EC2 instance store and AWS Elastic Disaster Recovery

Not every storage need is "put it in Amazon S3". An application may need a very fast scratch disk that it can afford to lose. An office may keep its file servers but want their data to live in AWS. And a business may want its servers back within minutes after a failure. This lesson covers three services for those needs.

## EC2 instance store: fast, temporary block storage

An **instance store** is block storage on disks **physically attached to the host computer** that runs your Amazon EC2 instance. Because the disk is local, it is very fast.

The catch is that it is **temporary**. Data on an instance store is lost when:

- the instance **stops**, **hibernates** or **terminates**;
- the underlying **disk fails**.

A reboot keeps the data. Use instance store for **caches, buffers, scratch data** and data that is copied across several instances, never for the only copy of something important. Only some instance types include it, and its size is fixed by the instance type.

## Amazon EBS or instance store?

| | Amazon EBS volume | Instance store |
|---|---|---|
| Where | Network-attached, in one Availability Zone | Local disk on the host |
| Data after stop | Kept | Lost |
| Snapshots | Yes, to back up and copy | No |
| Use for | Boot disks, databases, anything persistent | Caches, buffers, temporary files |

## AWS Storage Gateway: a bridge from on-premises

**AWS Storage Gateway** lets on-premises applications keep using files, volumes or tapes while the data is stored in AWS. The gateway runs in your data centre (as a virtual machine or hardware appliance) and keeps a **local cache** of recently used data, so access stays fast.

- **Amazon S3 File Gateway**: applications save files over NFS or SMB; they are stored as objects in **Amazon S3**.
- **Amazon FSx File Gateway**: low-latency office access to **Amazon FSx for Windows File Server** shares (no longer available to new customers since October 2024; existing gateways keep working).
- **Tape Gateway**: backup software writes to **virtual tapes** kept in Amazon S3 and archived to S3 Glacier storage classes, replacing physical tapes.
- **Volume Gateway**: servers use **iSCSI block volumes** whose data is backed up to AWS as **EBS snapshots**.

Typical uses are moving backups to the cloud, replacing tape libraries, and giving offices more storage without buying more disks.

## AWS Elastic Disaster Recovery

**AWS Elastic Disaster Recovery (AWS DRS)** **continuously replicates** your servers, on premises or in another cloud or Region, to a **low-cost staging area** in AWS. If a disaster strikes, it **launches recovered servers within minutes**, and you pay for full-size servers only when you use them. When the original site is back, you can fail back.

Central backup plans across services are handled by **AWS Backup**.

## Choosing

| Need | Choose |
|---|---|
| Temporary, very fast local disk | EC2 instance store |
| Persistent block disk for one instance | Amazon EBS |
| Shared file system | Amazon EFS or Amazon FSx |
| On-premises apps using AWS storage with a local cache | AWS Storage Gateway |
| Recover whole servers in minutes | AWS Elastic Disaster Recovery |

## Worked example

A design studio renders video on EC2 instances that use **instance store** for temporary frames, because the frames can be rebuilt. The finished files go to **Amazon S3**. Its office file server is replaced by an **S3 File Gateway**, so staff still see a normal network drive. Its accounting server is protected by **Elastic Disaster Recovery**, so it can run in AWS within minutes if the office floods.

## Try it

1. Open the **Amazon EC2** console, choose **Instance types**, and filter on **Instance storage: Yes** to see which types include instance store.
2. Open **AWS Storage Gateway** and choose **Create gateway** to read the gateway types offered. Cancel without creating one.
3. Nothing to clean up.

## Exam tips

- "Temporary", "lost when the instance stops", "very fast local disk" means **instance store**.
- "On-premises applications", "local cache", "replace tapes" means **AWS Storage Gateway**.
- "Recover servers in minutes with continuous replication" means **AWS Elastic Disaster Recovery**.
- Persistent data that must survive a stop belongs on **Amazon EBS**, not instance store.

## Key terms

- **Instance store**: temporary block storage on the host's local disks.
- **Hybrid storage**: on-premises systems using cloud storage.
- **Storage Gateway types**: S3 File, FSx File, Tape and Volume Gateway.
- **Staging area**: low-cost replicated copies waiting to be launched.
