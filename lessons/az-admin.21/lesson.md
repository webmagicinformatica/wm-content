# Managed disks and encryption at host: disk types, data disks, snapshots and server-side encryption

A database server is running out of space, its queries are slow, and the security team asks whether its data is encrypted, including the temporary files. All three questions are about the virtual machine's **managed disks**: block storage volumes that Azure creates, stores and replicates for you.

## Disk roles

Every VM has up to three kinds of disk:

- **OS disk**: holds the operating system and boots the VM.
- **Data disks**: extra managed disks for applications and data. The number you can attach depends on the VM size.
- **Temporary disk**: local storage on the host, provided by many sizes. It is **not persistent**: its contents can be lost during maintenance, a redeploy or a deallocation. Use it only for page files, swap or scratch data.

## Disk types

| Disk type | Typical use | Performance |
|---|---|---|
| **Ultra Disk** | The most demanding databases and transaction-heavy work | IOPS and throughput set independently of size |
| **Premium SSD v2** | Production databases needing low latency | IOPS and throughput set independently of size |
| **Premium SSD** | Production workloads | Fixed by size tier (for example P10, P30) |
| **Standard SSD** | Web servers, light production, dev and test | Fixed by size tier |
| **Standard HDD** | Backups, rarely used data | Fixed by size tier |

With Premium SSD, a bigger tier gives more performance, so sometimes you grow a disk to make it faster. With Premium SSD v2 and Ultra Disk you can change IOPS and throughput without changing the size. Ultra Disk and Premium SSD v2 can't be used as OS disks, and not every size and region supports them. Check the current documentation for the exact figures per tier.

## Adding a data disk

In the portal, open the VM, go to **Disks > Create and attach a new disk**, or attach an existing one. With the Azure CLI:

```bash
az vm disk attach --resource-group rg-az104-labs --vm-name vm-web01 \
  --name vm-web01-data1 --new --size-gb 64 --sku Premium_LRS
```

The new disk is empty and raw. You must **partition and format it inside the operating system** (Disk Management on Windows, `parted` and `mkfs` on Linux) and mount it.

**Host caching** is set per disk: **None**, **ReadOnly** or **ReadWrite**. ReadOnly suits read-heavy data, None suits write-heavy disks such as database logs.

## Expanding and changing a disk

- You can **expand** a disk (`az disk update --size-gb`), but you **can't shrink** it.
- Many data disks can be expanded while the VM runs. Other expansions, such as the OS disk, need the VM **deallocated**.
- After expanding, extend the partition and file system inside the OS.
- To **change the disk type**, for example Standard SSD to Premium SSD, deallocate the VM and update the disk's SKU.

## Snapshots, images and shared disks

A **snapshot** is a point-in-time, read-only copy of a disk. A **full** snapshot copies the whole disk; an **incremental** snapshot stores only the changes since the last one, which costs less. You can create a new disk from a snapshot. An **image** captures a whole VM (OS and data disks) to create new VMs. **Shared disks** let you attach one managed disk to several VMs for clustered applications.

## Encryption

| Option | What it protects | Keys |
|---|---|---|
| **Server-side encryption (SSE)** | Disk data at rest in storage; always on | Platform-managed keys by default, or **customer-managed keys** through a **disk encryption set** |
| **Encryption at host** | Also the temporary disk and the disk caches on the host, end to end | Same keys as SSE |
| Azure Disk Encryption (ADE) | BitLocker or dm-crypt inside the guest | Key Vault; **retires on 15 September 2028** |

For new deployments, use **encryption at host** rather than ADE. To use it:

1. Register the feature once per subscription: `az feature register --namespace Microsoft.Compute --name EncryptionAtHost`, then `az provider register --namespace Microsoft.Compute`.
2. Choose a VM size that supports it.
3. Create the VM with `--encryption-at-host true`, or, for an existing VM, **deallocate** it, run `az vm update --encryption-at-host true`, and start it.

## Worked example

The database server: you attach a 256 GiB Premium SSD v2 data disk and set its IOPS for the query load, keep logs on a separate disk with host caching None, and format both inside the OS. The security team wants keys it controls, so you create a disk encryption set with a key in Azure Key Vault and use it for the disks. You deallocate the VM during a maintenance window and turn on encryption at host, so the temporary disk and caches are encrypted too. Every night an incremental snapshot protects the data disk.

## Try it

1. Create a resource group and a VM: `az group create --name rg-az104-labs --location eastus`, then `az vm create --resource-group rg-az104-labs --name vm-web01 --image Ubuntu2404 --size Standard_D2s_v5 --admin-username azureuser --generate-ssh-keys` (add `--encryption-at-host true` once the feature is registered).
2. Attach a data disk: the `az vm disk attach` command above.
3. Snapshot it: `az snapshot create --resource-group rg-az104-labs --name snap-data1 --source vm-web01-data1 --incremental true`.
4. Expand it: `az disk update --resource-group rg-az104-labs --name vm-web01-data1 --size-gb 128`.
5. Check encryption: `az vm show --resource-group rg-az104-labs --name vm-web01 --query securityProfile`.
6. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- The temporary disk is not persistent; never keep data there.
- Disks can be expanded but not shrunk; changing the disk type needs the VM deallocated.
- SSE is always on. Customer-managed keys need a **disk encryption set**.
- Encryption at host also covers temp disks and caches; register **EncryptionAtHost** and deallocate an existing VM to enable it.
- Premium SSD v2 and Ultra Disk set performance independently of size.

## Key terms

- **Managed disk**: a block storage volume that Azure manages for a VM.
- **Host caching**: caching of disk reads (and optionally writes) on the VM's host.
- **Incremental snapshot**: a snapshot that stores only changes since the previous one.
- **Disk encryption set**: links disks to a customer-managed key in Key Vault.
- **Encryption at host**: encryption of data on the VM host, including temp disks and caches.
