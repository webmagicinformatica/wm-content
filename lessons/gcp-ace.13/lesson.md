# File storage on Google Cloud: Filestore, NetApp Volumes and Managed Lustre

A team moves a legacy app to Compute Engine. Ten VMs must read and write the same folder of images, the code opens files by path, and it locks them while it writes. A bucket doesn't behave like that, and a Persistent Disk can't be written by ten VMs at once. What the app needs is a shared **file system**.

## Object, block or file

| Kind | Google Cloud product | Shape | Typical use |
|---|---|---|---|
| Object | Cloud Storage | Whole objects over an API | Media, backups, data lakes |
| Block | Persistent Disk, Hyperdisk | A disk attached to a VM | Boot disks, databases |
| File | Filestore, NetApp Volumes, Managed Lustre | A shared folder tree over NFS or SMB | Shared content, home directories, HPC |

Choose file storage when many clients need the same files at once with normal file-system behaviour (POSIX semantics: paths, permissions, locks, in-place edits), usually over **NFS** for Linux or **SMB** for Windows.

## Filestore

Filestore is managed NFS. You create an instance with a file share, then mount it from VMs or GKE.

- **Tiers**: Basic HDD and Basic SSD (legacy) with fixed performance; Zonal for higher performance in one zone; Regional for a share that survives a zone failure; Enterprise for critical workloads. Zonal and Regional are the current general choices. Each tier has its own capacity range and price, so check the current documentation.
- **Performance scales with capacity** on the Zonal, Regional and Enterprise tiers: a bigger instance gets more throughput and IOPS. To go faster, you often grow the instance.
- **Data protection**: backups, on every tier, copy a share to a regional backup you can restore to a new or the same instance; snapshots on the Zonal, Regional and Enterprise tiers give quick in-place recovery points. The Basic tiers support backups but not snapshots.

```bash
gcloud filestore instances create nfs-1 \
  --zone=us-central1-a --tier=BASIC_HDD \
  --file-share=name=vol1,capacity=1TB \
  --network=name=default
```

`BASIC_HDD` is the cheapest choice for a test, but it is a legacy tier; prefer Zonal or Regional for new shares.

## Google Cloud NetApp Volumes

NetApp Volumes is a managed service built on NetApp ONTAP technology. It serves **NFS and SMB**, so it fits Windows file shares and enterprise apps that were built around NetApp on premises.

- You create a **storage pool** with a **service level** (such as Flex, Standard, Premium or Extreme) and capacity, then carve **volumes** out of the pool.
- Snapshots, backups and volume **replication** to another region come built in.
- Choose it for SMB shares joined to Active Directory, or when a lifted app expects ONTAP features.

## Google Cloud Managed Lustre

Managed Lustre is a managed **parallel file system**. Data is spread across many servers, so thousands of clients can read and write at very high throughput. Choose it for AI training that reads large datasets in every pass and for HPC jobs. You can import data from Cloud Storage and export results back. It is a performance tier, not a general office file share.

## Mounting the share

From a Linux VM in the same VPC:

```bash
sudo apt-get install -y nfs-common
sudo mkdir -p /mnt/vol1
sudo mount -t nfs 10.0.0.2:/vol1 /mnt/vol1
```

Use the share's IP address from the instance details, and add an `/etc/fstab` entry so it mounts after a reboot.

In GKE, the **Filestore CSI driver** creates instances for you. A PersistentVolumeClaim with access mode `ReadWriteMany` and a Filestore StorageClass such as `standard-rwx` gets a share that many Pods can mount. GKE Autopilot has the driver turned on; on Standard clusters you enable the `GcpFilestoreCsiDriver` add-on.

## Networking and location

These services live in a Google-managed network and reach your VPC privately, through **private services access** or VPC peering, depending on the product and setting. Reserve an internal range that doesn't overlap your subnets. Create the share in the **same region** as its clients (the same zone for zonal tiers), because file access is sensitive to latency.

## Comparing the options

- **Persistent Disk and Hyperdisk**: cheapest and fastest for one VM; durable within a zone or a region; not a general shared file system.
- **Cloud Storage FUSE**: mounts a bucket as a folder. It is good for reading large files cheaply, but it isn't fully POSIX: no real file locks and slow small in-place edits.
- **Filestore and NetApp Volumes**: true shared file systems at a higher price per gigabyte. You pay for provisioned capacity, used or not.
- **Managed Lustre**: the highest throughput, for jobs that keep many accelerators busy.

## Worked example

Ten web VMs need a shared `uploads` folder, and a GKE batch job reads the same images. You create a Filestore Zonal instance in the VMs' region, mount it on each VM with `mount -t nfs`, and create a PersistentVolume in GKE that points to the same share. A nightly backup policy gives you restore points.

## Try it

1. In the console, open **Filestore > Instances > Create instance**, choose Basic HDD, the smallest allowed capacity and your default network.
2. Create a small Linux VM in the same zone and install `nfs-common`.
3. Mount the share with `sudo mount -t nfs IP:/vol1 /mnt/vol1` and write a test file.
4. Run `df -h /mnt/vol1` to see the share's size.
5. Clean up: unmount, then delete the Filestore instance and the VM. Filestore bills while it exists.

## Exam tips

- "Many VMs share files with POSIX or NFS semantics" points to Filestore, not Cloud Storage or a Persistent Disk.
- "Windows SMB shares" or "an app that used NetApp on premises" points to NetApp Volumes.
- "AI training or HPC needing very high parallel throughput" points to Managed Lustre.
- In GKE, shared `ReadWriteMany` storage comes from the Filestore CSI driver.
- On the Zonal, Regional and Enterprise tiers, Filestore performance scales with capacity, so the fix for a slow share is often a larger instance or a higher tier.

## Key terms

- **NFS / SMB**: network file-sharing protocols for Linux and Windows clients.
- **POSIX semantics**: file-system behaviour such as paths, permissions and locks.
- **Storage pool**: NetApp Volumes capacity at one service level, divided into volumes.
- **Parallel file system**: a file system that spreads data over many servers for throughput.
- **ReadWriteMany**: a Kubernetes access mode that lets many Pods mount a volume for writing.
