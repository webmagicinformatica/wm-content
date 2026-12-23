# Choosing unstructured storage: Blob Storage, Data Lake Storage, Azure Files, Azure NetApp Files and managed disks

Images, videos, backups, log files, home folders, SAP data volumes, VM operating system disks: all of it is unstructured data, and Azure has a different service for each access pattern. The architect starts with one question: is this **objects**, **files**, **disks** or **analytics**?

## Objects: Azure Blob Storage

**Azure Blob Storage** stores objects of any size, reached over **HTTPS** with REST APIs and SDKs. Use it for images and video, documents, backups, logs and static website content. Three blob types:

- **Block blobs:** most files, uploaded in blocks.
- **Append blobs:** logs that only ever grow.
- **Page blobs:** random read/write pages, used by older unmanaged VM disks.

Blob Storage also supports **NFS 3.0** and **SFTP** for apps that can't use REST.

## Analytics: Azure Data Lake Storage

**Azure Data Lake Storage** is Blob Storage with the **hierarchical namespace** turned on. It adds real directories, **atomic directory rename and delete** (fast for analytics jobs) and **POSIX-style access control lists** on folders and files. It's the storage layer for Spark, Azure Databricks, Microsoft Fabric shortcuts, Synapse and data lakes in general.

## Files: Azure Files

**Azure Files** provides fully managed **SMB** and **NFS** file shares.

- **Standard** shares (HDD) for general file sharing; **premium** shares (SSD) for low latency and high IOPS, including NFS.
- Identity-based access with **Active Directory Domain Services**, **Microsoft Entra Domain Services** or **Microsoft Entra Kerberos** for hybrid identities.
- **Azure File Sync** keeps a share in Azure and **caches** the most-used files on Windows Servers on premises (**cloud tiering**), so branch offices keep fast local access while the full data set lives in Azure.

## High-performance files

- **Azure NetApp Files:** enterprise-grade **NFS and SMB** with **sub-millisecond latency** and high throughput, for **SAP HANA**, Oracle, high-performance computing, VDI and databases on file shares. Service levels Standard, Premium, Ultra and Flexible.
- **Azure Managed Lustre:** a parallel file system for **HPC scratch** and AI training, with integration to Blob Storage.

## Disks: Azure managed disks

Block storage attached to VMs:

| Disk | Use |
|---|---|
| **Standard HDD** | Backups, dev/test, infrequent access |
| **Standard SSD** | Web servers, light production |
| **Premium SSD** | Production and databases |
| **Premium SSD v2** | Sub-millisecond latency, with IOPS, throughput and size set separately |
| **Ultra Disk** | The most demanding I/O: SAP HANA, top-tier databases, transaction-heavy workloads |

## Storage account types

- **Standard general-purpose v2:** blobs, files, queues and tables; the default for most needs.
- **Premium block blobs:** low latency for small objects and high transaction rates.
- **Premium file shares:** SSD file shares (SMB and NFS).
- **Premium page blobs:** page blobs only.

## Exam patterns

- "**Lift a Windows file server, keep a local cache in branches**": **Azure Files** with **Azure File Sync**.
- "**Spark analytics** on files with **folder-level ACLs**": **Data Lake Storage**.
- "SAP HANA on Azure needs shared NFS with sub-millisecond latency": **Azure NetApp Files**.
- "Store millions of product images for a website": **Blob Storage**.
- "Highest IOPS for a VM database disk": **Ultra Disk** or **Premium SSD v2**.

## Worked example

An engineering firm has a file server in each of six offices, a Linux render farm, and a data science team. The design: consolidate the file servers into **Azure Files** with **Azure File Sync**, keeping a cache on a small server in each office and **Entra Kerberos** for access; give the render farm **Azure NetApp Files** NFS volumes for low-latency shared access; land raw sensor data in **Data Lake Storage** with folder ACLs for the data scientists' Spark jobs; and store project archives as block blobs in **Blob Storage**.

## Try it

1. Create a general-purpose v2 storage account. On the **Advanced** tab, note the **Enable hierarchical namespace** option (that's Data Lake Storage).
2. After creation, open **File shares**, create a share, and select **Connect** to see the mount script for Windows, Linux and macOS.
3. Open **Containers**, create one, and upload a file.
4. Clean up: delete the resource group.

## Exam tips

- Objects over HTTPS: **Blob Storage**. Analytics with directories and ACLs: **Data Lake Storage**.
- SMB or NFS shares: **Azure Files**; with local caches on premises: **Azure File Sync**.
- Sub-millisecond enterprise NFS for SAP and HPC: **Azure NetApp Files**.
- VM disks by performance: Standard HDD, Standard SSD, Premium SSD, Premium SSD v2, Ultra.

## Key terms

- **Hierarchical namespace:** real directories in Blob Storage, enabling Data Lake Storage.
- **Azure File Sync:** syncs and caches Azure file shares on Windows Servers.
- **Cloud tiering:** keeping only hot files locally and the rest in Azure.
- **Azure NetApp Files:** high-performance enterprise file storage.
- **Managed disk:** block storage for Azure VMs.
