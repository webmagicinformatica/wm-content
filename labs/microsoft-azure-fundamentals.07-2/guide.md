# Lab: Create an Azure file share, move files with Storage browser and change redundancy

## Goal

Compare Azure storage services hands-on: create a storage account, add an Azure Files share and upload a file with the portal's Storage browser, see how the share would be mounted on a computer, and change the account's redundancy from locally redundant to geo-redundant.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal.
- **Time:** about 20 minutes.
- **Cost:** a few kilobytes in a share and a few minutes of geo-redundant storage cost a fraction of a cent. Delete the account at the end.

## Before you start

You need `rg-az900-labs` and your region. Create a small text file named `notes.txt` on your computer. Watch the lessons on storage services, redundancy and moving files in this section.

## Create the storage account

1. Search for `Storage accounts` > **+ Create**. On **Basics**, enter:
   - **Resource group:** `rg-az900-labs`
   - **Storage account name:** a unique name such as `stfiles<your initials><digits>` (3 to 24 lowercase letters and numbers)
   - **Region:** `<your-region>`
   - **Primary service** (if shown): leave the default, or choose **Azure Files** with **HDD** and **Pay-as-you-go** billing (not **Provisioned v2**, which bills for the size you provision)
   - **Performance:** **Standard**
   - **Redundancy:** **Locally-redundant storage (LRS)**
2. Select **Review + create**, then **Create**, then **Go to resource**.

## Create a file share and upload a file

3. Select **Data storage > Classic file shares** (or **File shares**) > **+ Classic file share** (or **+ File share**). Enter **Name:** `team` and keep the default access tier (for example **Transaction optimized**). Open the **Backup** tab and clear **Enable backup**: it's on by default and would create a Recovery Services vault that costs money. Then select **Review + create** > **Create**.
4. Select **Storage browser** in the left menu, then **File shares > team** > **Upload**. Choose `notes.txt` and select **Upload**. Then select **+ Add directory**, name it `projects`, and see the folder appear.

Blob containers hold objects you reach over HTTPS; a file share is a real file system with folders that computers mount over SMB (port 445) or NFS, like a network drive.

## See how a computer would connect

5. Open the `team` share and select **Connect**. Choose **Windows**, **macOS** or **Linux** and read the generated script: it mounts the share as a drive letter or folder. You don't need to run it. Many home and office networks block port 445, which is why Azure File Sync (caching a share on a Windows Server) or a VPN is common in companies.
6. Note the options for moving files into Azure storage, and when you'd use each:
   - **Storage browser** (portal) and **Azure Storage Explorer** (desktop app): a few files by hand.
   - **AzCopy** (command line): scripted bulk copies, as in the previous lab.
   - **Azure File Sync**: keep on-premises Windows file servers in sync with a share.
   - **Azure Data Box**: a physical device shipped to you for terabytes, when the network is too slow.

## Change the redundancy

7. Select **Data management > Redundancy**. The map shows the primary region with three copies (LRS).
8. Change **Redundancy** to **Geo-redundant storage (GRS)** and select **Save**. The map now shows a secondary region (the primary's pair) as well.
9. Read the other options: **ZRS** keeps copies in three availability zones in one region, and **GZRS** combines zones with a copy in the paired region. For blob data, read-access (RA-) versions let you read the secondary copy at any time; Azure Files can't read the secondary without a failover.
10. Change it back to **LRS** and **Save**, to keep the cost down.

## Check your work

- The `team` share holds `notes.txt` and the `projects` folder.
- You saw the **Connect** script and can name the right tool for a few files, a scripted copy, a file server sync and an offline transfer.
- You changed redundancy to GRS and back, and can explain LRS, ZRS, GRS and GZRS.

## Clean up

11. Open the storage account's **Overview**, select **Delete** and confirm with the account name. Keep `rg-az900-labs`.

## Troubleshooting

- **Storage browser says you don't have access:** select **Switch to Access key** (or the authentication method link) at the top of the browser and try again.
- **The redundancy can't be changed:** a change is still in progress; wait a minute and refresh.
- **The account name is taken:** add more digits.
- **The account can't be deleted because of backup:** backup was left on for the share. Open the Recovery Services vault that was created, **Backup items > Azure Storage (Azure Files)** > `team` > **Stop backup** with **Delete backup data**, then delete the storage account and the vault.
