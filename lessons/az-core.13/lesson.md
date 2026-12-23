# Azure Storage services compared: Blob Storage, Azure Files, Queue Storage, Table Storage and Azure Disk Storage

A photo-sharing start-up has five storage needs. It stores millions of uploaded photos. Its old reporting tool reads files from a shared network drive. Its upload service hands work to a resizing service without waiting. It keeps a simple list of user settings. And its virtual machines need disks. Azure has one storage service for each need, and the exam expects you to match them.

## The Azure Storage platform

Azure Storage is Microsoft's cloud storage platform. Its services are **durable** (data is copied several times), **secure** (encrypted at rest by default), **scalable** and **managed** (Microsoft handles hardware and updates). Most of them live in a **storage account** and are reached over HTTP or HTTPS from anywhere, with authentication.

## Azure Blob Storage

**Azure Blob Storage** is **object storage** for massive amounts of **unstructured data**: data that doesn't follow a fixed model, such as images, video, audio, documents, backups, log files and data for analytics. Objects (blobs) are stored in **containers** and reached by URL, by the Azure Storage REST API, by tools or by client libraries.

Use it for serving images and documents to a browser, streaming media, storing backups and archives, and data lakes.

## Azure Files

**Azure Files** offers fully managed **file shares** in the cloud, reached with the standard **SMB** protocol (and NFS for Linux). Windows, Linux and macOS computers can **mount** a share at the same time, in the cloud or on-premises.

Use it to replace or extend on-premises file servers, for lift-and-shift apps that expect a shared drive, and for shared configuration files. **Azure File Sync** can cache a share on a Windows Server on-premises.

## Azure Queue Storage

**Azure Queue Storage** stores large numbers of **messages**. One part of an app puts a message on the queue; another part takes it off and processes it later. This lets components work **asynchronously** and absorb bursts. A message can be up to 64 KB.

## Azure Table Storage

**Azure Table Storage** stores large amounts of **structured, non-relational (NoSQL) data** as key-attribute entities, with no fixed schema. It suits simple data such as user settings, device information or address books. (Azure Cosmos DB for Table offers the same API with more features.)

## Azure Disk Storage

**Azure Disk Storage** provides **block-level storage volumes** (managed disks) for **Azure virtual machines**. A disk works like a physical disk in a server: it holds the operating system or data. Disk types range from Standard HDD to Premium SSD and Ultra Disk.

## Choosing

| Need | Service |
|---|---|
| Millions of images, videos or backups | **Blob Storage** |
| A shared drive many machines mount | **Azure Files** |
| Pass work between components later | **Queue Storage** |
| Simple structured data without a schema | **Table Storage** |
| A disk for a virtual machine | **Disk Storage** |

## A worked example

The start-up stores photos in **Blob Storage**, moves the reporting tool's shared drive to **Azure Files**, has the upload service put a message on a **queue** for each photo so the resizer processes them at its own pace, keeps user settings in **Table Storage**, and gives its VMs **managed disks**.

## Try it

1. In the Azure portal, open a storage account (or start creating one) and find **Containers**, **File shares**, **Queues** and **Tables** in its menu.
2. Note that disks are created with VMs, not inside the storage account.
3. If you created anything, delete it.

## Exam tips

- **Blob**: unstructured objects, by URL; **Files**: SMB/NFS shares you mount.
- **Queue**: messages between components; **Table**: NoSQL key-attribute data.
- **Disk**: block storage for VMs.
- "Lift-and-shift app needs a shared drive" points to **Azure Files**.

## Key terms

- **Unstructured data**: data with no fixed model, such as images and video.
- **Container (Blob Storage)**: a group of blobs, like a folder.
- **SMB**: the file-sharing protocol Windows uses, supported by Azure Files.
- **Asynchronous**: work that is handed off and done later, not while the caller waits.
