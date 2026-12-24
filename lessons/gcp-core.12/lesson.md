# Storage for VMs: Persistent Disk, Hyperdisk and Local SSD, with snapshots and schedules

A VM's data disk fills up at 2 a.m. and the database stops. The next week someone deletes a folder by mistake and asks if it can be restored. Both are disk questions: which type to use, how to grow it, and how to protect it with snapshots.

## Network-attached block storage

Most VM disks in Google Cloud are **network-attached**: they live separately from the VM and talk to it over Google's storage network. That means:

- a disk **survives** when you stop or even delete the VM (unless you chose auto-delete, which is the default for boot disks);
- you can **detach** a disk from one VM and **attach** it to another in the same zone;
- you can **resize** it while the VM runs.

## Persistent Disk

**Persistent Disk** is the long-standing block storage, in several types:

| Type | Good for |
|---|---|
| `pd-standard` (HDD) | Large, sequential, low-cost storage |
| `pd-balanced` (SSD) | Most workloads: the usual default |
| `pd-ssd` | Databases needing more IOPS |
| `pd-extreme` | Very high, provisioned IOPS on some machine types |

Persistent disks are **zonal** by default. A **regional persistent disk** keeps a synchronous copy in a second zone of the region, so you can recover the VM in the other zone if one zone fails.

## Hyperdisk

**Hyperdisk** is the newer generation. Its key difference: you set **capacity, IOPS and throughput separately**, and can change performance later without resizing. Types include Hyperdisk Balanced (general use), Hyperdisk Balanced High Availability (synchronously replicated across two zones), Hyperdisk Extreme (highest IOPS), Hyperdisk Throughput (large sequential workloads such as analytics) and Hyperdisk ML (read-mostly model data shared by many VMs). The newest machine series, such as C4 and N4, support only Hyperdisk, so new designs often start there. Hyperdisk Balanced can also be attached to several VMs at once in multi-writer mode, for clustered applications.

## Local SSD

**Local SSD** is physically attached to the server running your VM. It is much faster than network storage, but its data is **temporary**: it is lost when the VM is deleted, and normally when it is stopped or moved. Use it for caches, scratch space and temporary processing, never as the only copy of important data.

## Growing a disk

Disks can grow but never shrink. Grow it online, then grow the filesystem inside the VM:

```bash
gcloud compute disks resize data-1 --size=200GB --zone=us-central1-a
# then, on the VM, for an ext4 filesystem on the whole disk:
sudo resize2fs /dev/sdb
```

Boot disks on most public images grow their partition and filesystem automatically on the next boot.

## Snapshots

A **snapshot** is a point-in-time backup of a disk.

- Snapshots are **incremental**: the first one copies all the data, later ones only the blocks that changed. Deleting an old snapshot never breaks the newer ones.
- They are stored in Cloud Storage-backed locations: **multi-regional** by default (the one closest to the disk) or **regional** if you choose a region, for example for data residency.
- **Archive snapshots** cost less to keep and more to restore, for long-term retention.
- You can create a new disk from a snapshot in any zone, which also makes snapshots a way to move or copy data.

**Snapshot schedules** take snapshots automatically. A schedule is a **resource policy**: how often, at what time, and how long to keep them.

Compare the other copies you can make:

- **Image**: a bootable template for many new VMs.
- **Machine image**: a whole VM, every disk plus its settings.
- **Snapshot**: one disk's data at a moment, ideal for backup and restore.

## Encryption

Every disk and snapshot is encrypted at rest. By default Google manages the keys. With **customer-managed encryption keys (CMEK)** in Cloud KMS, you control and can disable the keys; for a disk or snapshot that already uses CMEK, you can rotate or change its key without downtime. To move an existing disk that uses Google-managed keys or CSEK to CMEK, create a new disk from a snapshot. Customer-supplied encryption keys (CSEK), where you send your own raw key with each request, are deprecated.

## Worked example: protect and restore a data disk

```bash
# A balanced data disk, attached to a VM
gcloud compute disks create data-1 --size=50GB --type=pd-balanced --zone=us-central1-a
gcloud compute instances attach-disk web-1 --disk=data-1 --zone=us-central1-a

# Daily snapshots at 04:00 UTC, kept for 14 days
gcloud compute resource-policies create snapshot-schedule daily-14 \
  --region=us-central1 --daily-schedule --start-time=04:00 --max-retention-days=14
gcloud compute disks add-resource-policies data-1 \
  --resource-policies=daily-14 --zone=us-central1-a

# A manual snapshot now, and a new disk from it
gcloud compute snapshots create data-1-before-upgrade \
  --source-disk=data-1 --source-disk-zone=us-central1-a
gcloud compute disks create data-1-restored \
  --source-snapshot=data-1-before-upgrade --zone=us-central1-a
```

To restore the deleted folder, attach `data-1-restored` to the VM, mount it read-only and copy the folder back.

## Try it

1. Create a 10 GB `pd-balanced` disk in your zone.
2. Snapshot it with `gcloud compute snapshots create`.
3. Create a new disk from the snapshot and list both disks.
4. Clean up: delete both disks and the snapshot (`gcloud compute disks delete`, `gcloud compute snapshots delete`).

## Exam tips

- Survive a zone failure with a disk: regional persistent disk or Hyperdisk Balanced High Availability.
- Need to change IOPS or throughput without changing size: Hyperdisk.
- Local SSD is fast but temporary; never the only copy of data.
- Automatic backups: snapshot schedules (resource policies). Snapshots are incremental; disks can grow but not shrink.

## Key terms

- **Persistent Disk**: network-attached block storage, zonal or regional.
- **Hyperdisk**: block storage with capacity, IOPS and throughput set separately.
- **Local SSD**: fast, physically attached, temporary storage.
- **Snapshot**: an incremental point-in-time copy of a disk.
- **Snapshot schedule**: a resource policy that takes and expires snapshots automatically.
- **CMEK**: customer-managed encryption keys in Cloud KMS.
