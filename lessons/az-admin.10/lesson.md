# Moving data with Azure Storage Explorer and AzCopy

A team has to upload 40,000 product images to Blob Storage, keep a nightly folder of reports in step with a container, and copy a container to another account for testing. Clicking **Upload** in the portal works for a handful of files, not for this. Azure gives you two tools for real data work: **Azure Storage Explorer**, a desktop app, and **AzCopy**, a command-line tool.

## Azure Storage Explorer

A free app for **Windows, macOS and Linux** to browse and manage storage:

- Blob containers, file shares, queues and tables, across all your subscriptions.
- Connect by **signing in with Microsoft Entra ID**, or attach a single resource with a **SAS URL**, an **account name and key**, or a connection string.
- Upload, download, copy and delete with drag and drop; change access tiers; manage snapshots and soft-deleted blobs; generate SAS tokens; edit properties and metadata.
- Transfers run through **AzCopy** underneath, so they are fast and resumable.

It is the right tool when you want to look around, fix a few things by hand, or give a colleague a visual way to work with a container.

## AzCopy

AzCopy is a single executable for Windows, Linux and macOS, built for fast, parallel transfers. It is **already installed in Azure Cloud Shell**.

**Authorizing.** Two common ways:

- **Microsoft Entra ID**: `azcopy login` (device code, or a service principal or managed identity in automation). Your identity needs a **data role** such as **Storage Blob Data Contributor**; Owner or Contributor alone isn't enough to read or write blob data. In Cloud Shell, `export AZCOPY_AUTO_LOGIN_TYPE=AZCLI` lets AzCopy reuse your Azure CLI sign-in.
- **SAS token**: append it to the URL. Works everywhere, including Azure Files; recent AzCopy versions also support Microsoft Entra ID for Azure Files (check the current documentation).

**Commands.**

```bash
# upload a folder
azcopy copy './images' 'https://stcontoso.blob.core.windows.net/products' --recursive

# download one blob
azcopy copy 'https://stcontoso.blob.core.windows.net/products/images/a.jpg' './a.jpg'

# keep a container in step with a local folder (only new or changed files)
azcopy sync './reports' 'https://stcontoso.blob.core.windows.net/reports' --recursive

# copy a container to another account, server to server
azcopy copy 'https://stcontoso.blob.core.windows.net/products?<SAS>' \
            'https://sttest.blob.core.windows.net/products?<SAS>' --recursive

# delete blobs under a prefix
azcopy remove 'https://stcontoso.blob.core.windows.net/products/old' --recursive
```

| Command | Use it for |
|---|---|
| `copy` | Uploads, downloads and account-to-account copies |
| `sync` | Copying only what is new or changed, by last-modified time; `--delete-destination` also removes files that no longer exist at the source |
| `remove` | Deleting blobs or files |
| `jobs list` / `jobs resume` | Seeing past transfers and resuming one that was interrupted |

**Server-to-server copies** between storage accounts go directly from one account to the other; the data does not pass through your machine, so they are fast even from a laptop.

## When to use something else

- **Azure Data Box**: a physical device shipped to you for very large data sets or slow networks (offline transfer).
- **Azure Storage Mover**: managed migration of file shares to Azure.
- **Azure Data Factory**: scheduled data pipelines with transformation.

## Worked example

The team signs in with `azcopy login`; each engineer has **Storage Blob Data Contributor** on the account. One `azcopy copy --recursive` uploads the 40,000 images. A scheduled job runs `azcopy sync` for the reports folder every night, sending only changed files. A server-to-server `azcopy copy` with SAS tokens on both URLs fills the test account in minutes. A support engineer uses **Storage Explorer** to look at a single blob's properties when a customer reports a broken image.

## Try it

1. In Cloud Shell, create ten small files: `for i in $(seq 1 10); do echo hello $i > f$i.txt; done`.
2. Give yourself **Storage Blob Data Contributor** on a test storage account, create a container `data`, and run `export AZCOPY_AUTO_LOGIN_TYPE=AZCLI`.
3. Upload: `azcopy copy './f*.txt' 'https://<account>.blob.core.windows.net/data/'`.
4. Change one file and run `azcopy sync . 'https://<account>.blob.core.windows.net/data/' --include-pattern 'f*.txt'`; only one file transfers.
5. Clean up: delete the container or the test storage account.

## Exam tips

- AzCopy with Microsoft Entra ID needs a **Storage Blob Data** role, not just Owner or Contributor.
- `sync` transfers only differences; `copy` transfers everything you name.
- Account-to-account copies run **server to server**.
- Storage Explorer is a desktop app that uses AzCopy for transfers.
- Very large offline transfers point to **Azure Data Box**.

## Key terms

- **Azure Storage Explorer**: a desktop app for managing storage.
- **AzCopy**: a command-line tool for fast data transfer.
- **Server-to-server copy**: a copy between accounts that doesn't pass through the client.
- **SAS token**: a signed query string that grants limited access.
- **Azure Data Box**: a device for offline data transfer.
