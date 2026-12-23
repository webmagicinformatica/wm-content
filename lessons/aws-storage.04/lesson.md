# Amazon EBS: volume types, snapshots and performance

A database on EC2 slows down every afternoon. CPU is fine; the disk cannot keep up. Often the answer is not a bigger instance but the right **Amazon Elastic Block Store (EBS)** volume, sized for the workload's **IOPS** (input/output operations per second, which matters for many small random reads and writes) and **throughput** (MiB per second, which matters for large sequential reads).

## What an EBS volume is

- **Block storage** attached to an EC2 instance over the network. The instance formats it with a file system.
- A volume lives in **one Availability Zone** and attaches to instances in that AZ. To move it to another AZ or Region, create a snapshot and restore from it.
- Data **persists** when the instance stops, unlike instance store. A root volume is deleted on termination by default; additional volumes are kept by default.
- **Elastic Volumes**: increase size, change type or adjust performance while the volume is in use.
- Normally one volume attaches to one instance. **Multi-Attach** (io1 and io2 only) lets up to 16 Nitro-based instances in the same AZ share a volume; the application must manage concurrent writes, for example with a cluster-aware file system.
- Encryption uses AWS KMS; you can turn on **EBS encryption by default** for a Region.

## Volume types

| Type | Media | Performance model | Use for |
|---|---|---|---|
| **gp3** | SSD | Baseline **3,000 IOPS and 125 MiB/s** at any size; raise IOPS and throughput independently | Boot volumes, most databases and applications |
| **gp2** | SSD | 3 IOPS per GiB (small volumes can burst to 3,000) | Older volumes; move to gp3 |
| **io2 Block Express** | SSD | Provisioned IOPS, the highest performance, sub-millisecond latency; designed for 99.999% durability | Critical, I/O-heavy databases |
| **st1** Throughput Optimized | HDD | Throughput-based, for large sequential I/O | Log processing, data warehouses, big data |
| **sc1** Cold HDD | HDD | Lowest throughput and lowest cost | Rarely read data |

HDD types (st1, sc1) **cannot be boot volumes**. Check the current documentation for the maximum IOPS, throughput and size of each type.

## Instance limits

Each instance type has a maximum **EBS bandwidth and IOPS**. A volume faster than the instance can drive is held back. Current instance types are **EBS-optimized** by default, with dedicated bandwidth for EBS. If a volume is slow and its own limits are not reached, check the instance's EBS limits in CloudWatch.

## Snapshots

- A snapshot is a point-in-time backup stored in Amazon S3, managed by AWS (you do not see it in a bucket).
- Snapshots are **incremental**: the first copies all used blocks; later ones store only changed blocks. Deleting an older snapshot never breaks a newer one.
- **Copy** snapshots to another Region or account for disaster recovery, and encrypt an unencrypted volume by copying its snapshot with encryption.
- **Amazon Data Lifecycle Manager** creates, copies and deletes snapshots on a schedule using tags. **AWS Backup** does the same across many services.
- **Fast snapshot restore** gives restored volumes full performance at once, instead of loading blocks lazily on first read (charged per hour per AZ).
- **EBS Snapshots Archive** moves rarely needed snapshots to a lower-cost tier (minimum 90 days, restore takes hours).
- **Recycle Bin** can keep deleted snapshots for a period, in case of mistakes.

## Worked example

The afternoon database has a 500 GiB gp2 volume, giving 1,500 IOPS. Monitoring shows it needs about 6,000 IOPS and 250 MiB/s. Changing the volume to **gp3** with 6,000 IOPS and 250 MiB/s happens online, raises performance and typically costs less than growing gp2 to 2,000 GiB for the same IOPS. A Data Lifecycle Manager policy takes daily snapshots, keeps 14, and copies each to a second Region.

```bash
aws ec2 modify-volume --volume-id vol-0123456789abcdef0 \
  --volume-type gp3 --iops 6000 --throughput 250
aws ec2 describe-volumes-modifications --volume-ids vol-0123456789abcdef0
```

## Try it

1. In the EC2 console, choose **Elastic Block Store > Volumes > Create volume**: type gp3, size 8 GiB, any AZ.
2. Select it and choose **Actions > Create snapshot**. Wait for **Completed** under **Snapshots**.
3. Select the volume and choose **Actions > Modify volume**: change IOPS to 4000 and watch the modification state.
4. Clean up: delete the snapshot, then the volume (both are charged while they exist).

## Exam tips

- "Need more IOPS without more storage" points to gp3 with provisioned IOPS.
- "Highest IOPS for a critical database" points to io2 Block Express.
- "Large sequential reads at low cost" points to st1; "cheapest, rarely accessed block storage" to sc1. Neither can boot.
- "Reduce EBS cost with no downtime" often points to migrating gp2 to gp3.
- "Volume in another AZ or Region" points to a snapshot and restore or copy.

## Key terms

- **IOPS**: input/output operations per second.
- **Throughput**: data transferred per second, in MiB/s.
- **Incremental snapshot**: a snapshot storing only blocks changed since the previous one.
- **Multi-Attach**: one io1 or io2 volume attached to several instances in one AZ.
- **EBS-optimized**: dedicated instance bandwidth for EBS traffic.
