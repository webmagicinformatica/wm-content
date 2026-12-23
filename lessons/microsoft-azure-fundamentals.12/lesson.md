# Moving files and migrating to Azure: AzCopy, Storage Explorer, Azure File Sync, Azure Migrate and Azure Data Box

A media company is moving to Azure. A developer wants to script a nightly copy of log files. A designer wants to drag and drop images into storage. The office file server must stay, but its files should also be in the cloud. The IT team must plan the move of 200 servers. And the video archive is 80 terabytes on a slow internet link. Each of these jobs has its own Azure tool.

## Moving files

### AzCopy

**AzCopy** is a **command-line tool** for copying blobs or files **to, from or between** storage accounts. It is fast, can resume interrupted transfers, and suits **scripts and large transfers**. It runs on Windows, Linux and macOS, and comes preinstalled in Azure Cloud Shell.

```bash
azcopy copy "./logs" "https://<account>.blob.core.windows.net/logs" --recursive
```

AzCopy can also **sync** a folder with a container, copying only what changed. Sync is one-way: from source to destination.

### Azure Storage Explorer

**Azure Storage Explorer** is a free **desktop application** (Windows, macOS and Linux) with a graphical interface for managing Azure Storage: upload, download, copy and delete blobs, files, queues and tables. It uses **AzCopy** underneath for transfers. It suits people who prefer clicking to typing.

### Azure File Sync

**Azure File Sync** **centralises file shares in Azure Files** while keeping the flexibility and performance of an **on-premises Windows file server**.

- An agent on the Windows Server keeps its files **in sync** with an Azure file share, in both directions.
- **Cloud tiering** keeps frequently used files on the local server and moves the rest to Azure, leaving a pointer behind, so a small server can hold a large share.
- Several servers, for example in different offices, can sync with the same share.
- Users keep using the local server with SMB, NFS or FTPS as before.

## Migrating to Azure

### Azure Migrate

**Azure Migrate** is a **hub** for migrating to Azure. From one dashboard it helps you:

- **discover** your on-premises servers, databases, web apps and virtual desktops,
- **assess** them: readiness for Azure, recommended sizes and estimated monthly cost (a **business case** compares on-premises and Azure costs),
- **migrate** them, with integrated tools such as server migration, Azure Database Migration Service and web app migration.

It works with servers on VMware, Hyper-V and physical machines, and with other clouds.

### Azure Data Box

**Azure Data Box** is a **physical** migration service. Microsoft ships you a **secure, rugged device** (the Data Box family has devices of several sizes, from disks to large appliances; check the current capacities); you copy data onto it, ship it back, and Microsoft uploads it into your storage account. The data is encrypted, and the device is wiped afterwards.

Use Data Box when:

- the amount of data is large (tens of terabytes and more),
- your network is **slow, expensive or unreliable**, or there is **no connectivity**,
- you need a one-time migration, initial bulk transfer, or an **export** of data out of Azure (for example for disaster recovery or compliance).

## Choosing

| Job | Tool |
|---|---|
| Script a copy, large transfer | **AzCopy** |
| Graphical tool for storage | **Azure Storage Explorer** |
| Keep an on-premises file server in sync with Azure Files | **Azure File Sync** |
| Discover, assess and migrate servers and databases | **Azure Migrate** |
| Huge data, slow or no network | **Azure Data Box** |

## A worked example

The media company: the developer schedules **AzCopy** to copy logs nightly; the designer uses **Storage Explorer**; the office file server runs **Azure File Sync** with cloud tiering; the IT team assesses the 200 servers in **Azure Migrate** before moving them; and the 80 TB archive goes on an **Azure Data Box**.

## Try it

1. Open Azure Cloud Shell and run `azcopy --version` to see that AzCopy is installed.
2. Search the Azure portal for **Azure Migrate** and open its overview (don't create a project).
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- **AzCopy** = command line; **Storage Explorer** = graphical app (uses AzCopy).
- **Azure File Sync** keeps an on-premises Windows file server in sync with **Azure Files**, with cloud tiering.
- **Azure Migrate** = discover, assess and migrate; **Data Box** = ship data on a physical device.
- "80 TB over a slow link" points to **Azure Data Box**.

## Key terms

- **AzCopy**: a command-line copy tool for Azure Storage.
- **Cloud tiering**: keeping hot files locally and colder files only in Azure.
- **Assessment**: Azure Migrate's readiness, sizing and cost estimate for a workload.
- **Offline transfer**: moving data on a shipped device instead of over the network.
