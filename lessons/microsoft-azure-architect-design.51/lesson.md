# Migrating unstructured data: AzCopy, Azure Storage Mover, Azure Data Box and Azure File Sync

A media company must move 500 TB of video archives to Azure Blob Storage within two weeks, over a 1 Gbps internet link it shares with the whole office. Its finance team also has a Windows file server that people use all day, and it can't be switched off for a weekend copy. And a few buckets of images sit in another cloud. Four different situations, four different tools, and one simple sum decides most of it.

## The bandwidth sum

Divide the data size by the bandwidth you can really use:

- 1 Gbps is about 125 MB per second, or roughly 10.8 TB per day at full speed.
- If you can use 80% of the link, that is about 8.6 TB per day.
- 500 TB ÷ 8.6 TB per day ≈ 58 days. The deadline is 14 days, so an online copy won't make it.
- 20 TB on the same link takes under three days, so an online copy is fine.

Always use the bandwidth you can actually spare, not the link's headline speed.

## AzCopy

**AzCopy** is a command-line tool for copying data to and from **Azure Blob Storage** and **Azure Files**.

- Scripted, resumable copies with parallel transfers; `azcopy sync` copies only changes.
- Copies from **Amazon S3** and **Google Cloud Storage** directly into Blob Storage, server to server.
- Authenticates with Microsoft Entra ID or SAS tokens (keep SAS tokens out of scripts and logs).
- Good for one-off or scheduled copies when someone is happy to run and watch a script.

## Azure Storage Mover

**Azure Storage Mover** is a managed migration service for moving **NFS** and **SMB** file shares to **Azure Files** and **Azure Blob Storage**.

- You deploy a **migration agent** (a VM) near the source; it does the copying.
- **Projects** and **job definitions** organise many shares; you run, track and repeat jobs from the portal.
- Repeated runs copy only changes, so a final run before cut-over is short.
- It suits large, multi-share migrations that need tracking more than a script.

## Azure File Sync

**Azure File Sync** keeps a Windows Server file share in sync with an **Azure Files** share.

- Users keep working on the file server while data syncs to Azure in the background.
- **Cloud tiering** keeps frequently used files on the server and leaves only pointers for the rest, so a small server can front a large share.
- Use it to **migrate** (sync, then cut users over to Azure Files or a new server) or to keep a **hybrid cache** for branch offices permanently.

## Azure Data Box

When the network is too slow for the size and deadline, ship the data. **Azure Data Box** devices are rugged, encrypted appliances Microsoft sends you: copy the data locally, ship the device back, and Microsoft uploads it into your storage account. Devices come in different sizes; check the current documentation for capacities and supported regions. Data Box is an offline transfer: plan a final online sync (for example with AzCopy) for changes made after the copy.

## Choosing the tool

| Situation | Tool |
|---|---|
| Scripted copy, or from Amazon S3 or Google Cloud Storage | AzCopy |
| Many NFS or SMB shares, managed and tracked | Azure Storage Mover |
| Users must keep working on a Windows file server | Azure File Sync |
| Too much data for the link and the deadline | Azure Data Box |

## Worked example

1. **Video archive, 500 TB, two weeks:** the sum says about 58 days online, so the company orders **Data Box** devices, copies locally and ships them; a final **AzCopy sync** catches files added later.
2. **Finance file server:** **Azure File Sync** syncs it to Azure Files while people work; at cut-over users move to the Azure file share.
3. **Images in another cloud:** **AzCopy** copies them server-to-server from the other cloud's storage into Blob Storage.
4. Thirty departmental NFS shares on a NAS move with **Storage Mover** jobs tracked in one project.

## Try it

1. In Cloud Shell: `az group create -n rg-az305-move -l <region>` and `az storage account create -n <unique> -g rg-az305-move --sku Standard_LRS`.
2. Give yourself data access, because Owner doesn't include it: `az role assignment create --role "Storage Blob Data Contributor" --assignee $(az ad signed-in-user show --query id -o tsv) --scope $(az storage account show -n <unique> --query id -o tsv)`, wait a minute, then create a container: `az storage container create -n demo --account-name <unique> --auth-mode login`.
3. Make a small folder and upload it: `mkdir demo && echo hi > demo/a.txt`, then `az storage blob upload-batch -d demo -s demo --account-name <unique> --auth-mode login`. For larger copies AzCopy (`azcopy copy`) is preinstalled in Cloud Shell; check the AzCopy documentation for signing in.
4. Clean up: `az group delete -n rg-az305-move --yes`.

## Exam tips

- "Hundreds of terabytes, slow link, tight deadline" points to Azure Data Box.
- "Users keep working on the file server during the migration" points to Azure File Sync.
- "Managed migration of many NFS or SMB shares with job tracking" points to Azure Storage Mover.
- "Copy from Amazon S3 into Blob Storage" points to AzCopy.

## Key terms

- **AzCopy:** a command-line tool for copying data to and from Azure Storage.
- **Azure Storage Mover:** a managed service for migrating file shares with agents and jobs.
- **Azure File Sync:** sync between Windows file servers and Azure Files.
- **Cloud tiering:** keeping only frequently used files on the local server.
- **Azure Data Box:** a physical device for offline data transfer.
