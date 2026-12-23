# Amazon EBS performance: volume types, IOPS, throughput and troubleshooting

A database server feels fast in the morning and slow by lunchtime. The CPU is idle, memory is fine, and the application team blames the network. Often the answer is the disk: an Amazon EBS volume that ran out of burst credits, a volume type that doesn't fit the workload, or an instance that can't push any more bandwidth to EBS. This lesson covers how to choose, read and change EBS volumes.

## Volume types

| Type | Media | Performance model | Typical use |
|---|---|---|---|
| **gp3** | SSD | baseline 3,000 IOPS and 125 MiB/s at any size; raise IOPS and throughput separately | most workloads, boot volumes |
| **gp2** | SSD | 3 IOPS per GiB (minimum 100); small volumes burst to 3,000 IOPS using credits | older default |
| **io2 Block Express** | SSD | provisioned IOPS, sustained, very low latency, 99.999% durability | large or critical databases |
| **io1** | SSD | provisioned IOPS | older critical workloads |
| **st1** | HDD | throughput, burst credits | big sequential reads: logs, data warehouses |
| **sc1** | HDD | lowest cost throughput | cold, rarely read data |

HDD types can't be boot volumes. Maximum IOPS, throughput and size change over time: check the current EBS volume types page.

### gp2 versus gp3

On **gp2**, performance is tied to size. A 100 GiB volume has a 300 IOPS baseline and bursts to 3,000 while its **burst credits** last. When `BurstBalance` reaches zero, it drops to 300 IOPS, which is the "slow by lunchtime" pattern. The old fix was to make the volume bigger just to get more IOPS.

On **gp3**, every volume gets 3,000 IOPS and 125 MiB/s, and you pay to add more of either without adding size. gp3 is also cheaper per GiB, so **moving gp2 to gp3 usually cuts cost and removes the burst problem**.

## Elastic Volumes

You can change a volume's **type, size, IOPS and throughput while it is attached and in use**:

1. Modify the volume in the console or with `aws ec2 modify-volume`.
2. The state goes **modifying**, then **optimizing**, then **completed**. During optimizing, performance is between the old and new settings; it reaches the new settings at completed. Size increases apply once optimizing starts.
3. If you grew the size, extend the partition and file system inside the OS (`growpart`, then `xfs_growfs` or `resize2fs`).

A new change can start only after the previous one is **completed**, and you can modify a volume **up to four times in a rolling 24 hours**. You can't shrink a volume; copy the data to a new, smaller one instead.

## Reading EBS metrics

| Metric | Meaning |
|---|---|
| `VolumeReadOps`, `VolumeWriteOps` | operations in the period; divide by seconds for IOPS |
| `VolumeReadBytes`, `VolumeWriteBytes` | data moved; gives throughput |
| `VolumeQueueLength` | requests waiting; high and rising means the volume is the bottleneck |
| `BurstBalance` | percent of burst credits left (gp2, st1, sc1) |
| `VolumeThroughputPercentage` | delivered versus provisioned IOPS (Provisioned IOPS volumes) |
| `VolumeIdleTime` | seconds with no activity |

Also check the **instance**. Each instance type has a maximum EBS bandwidth and IOPS, and smaller types use burst credits for EBS too (`EBSIOBalance%` and `EBSByteBalance%`). A 16,000 IOPS volume on an instance that can only deliver a fraction of that will never reach 16,000.

## Volumes restored from snapshots

A volume created from a snapshot is usable at once, but its blocks load from Amazon S3 the **first time they are read**, so first reads are slow. Options:

- **Initialise** the volume by reading every block (`fio` or `dd`) before production use.
- Turn on **Fast Snapshot Restore** for that snapshot in chosen Availability Zones, so volumes are fully initialised at creation (charged per hour per AZ).
- Set a **volume initialisation rate** when creating the volume, so it is fully loaded within a predictable time.

## RAID 0

Striping several volumes with RAID 0 adds their IOPS and throughput together, but losing one volume loses everything. With gp3 and io2 Block Express offering high performance on one volume, RAID 0 is now rare.

## Troubleshooting checklist

1. Is `BurstBalance` at zero? Move to gp3 or provision more IOPS.
2. Is `VolumeQueueLength` high with IOPS at the volume's limit? Raise IOPS or throughput with Elastic Volumes.
3. Is the volume below its limit but the **instance** at its EBS limit? Use a larger or different instance type.
4. Is it a newly restored volume? Initialise it or use Fast Snapshot Restore.

## Try it

1. In **EC2 > Volumes**, choose a gp2 volume and note its IOPS.
2. Open its **Monitoring** tab and find **Burst balance**.
3. Choose **Actions > Modify volume**, pick **gp3**, keep 3,000 IOPS and 125 MiB/s, and watch the modification state.

## Exam tips

- gp2 slowing down after a while: `BurstBalance` empty; move to gp3.
- Change type or size without downtime: Elastic Volumes, wait for completed before the next change (up to four changes in 24 hours).
- Slow first reads after restore: initialise, or Fast Snapshot Restore.
- Volume fine but still slow: check the instance's EBS bandwidth.

## Key terms

- **IOPS**: input/output operations per second.
- **Throughput**: data moved per second, in MiB/s.
- **Elastic Volumes**: changing EBS volumes while attached.
- **Fast Snapshot Restore**: snapshots that create fully initialised volumes.
