# Lab: Back up an Azure file share with Azure Backup and restore a single file

**Goal:** protect an Azure file share with a Recovery Services vault, take a backup, delete a file and get it back with an item-level restore, then compare that with a share snapshot restore and check protection in Azure Business Continuity Center.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes of work plus a few minutes waiting for the backup job. The storage account and backup cost cents and are deleted at the end.

**Before you start:** sign in to the Azure portal as Owner or Contributor of the practice subscription and open **Cloud Shell** (Bash) from the top bar. Use one region throughout, for example `westeurope`.

## 1. Create the file share and upload files

```bash
RG=rg-az305-bkp
LOC=westeurope
SA=staz305bkp$RANDOM
az group create -n $RG -l $LOC
az storage account create -n $SA -g $RG -l $LOC --sku Standard_LRS --kind StorageV2
az storage share-rm create -g $RG --storage-account $SA -n docs --quota 5
KEY=$(az storage account keys list -g $RG -n $SA --query [0].value -o tsv)
for f in plan budget minutes; do
  echo "This is the $f file" > $f.txt
  az storage file upload --account-name $SA --account-key "$KEY" --share-name docs --source $f.txt
done
az storage file list --account-name $SA --account-key "$KEY" --share-name docs -o table
```

The list shows `plan.txt`, `budget.txt` and `minutes.txt`. Note the value of `$SA`; you need it in the portal.

## 2. Create the Recovery Services vault

```bash
az backup vault create -g $RG -n rsv-az305-bkp -l $LOC
az backup vault backup-properties set -g $RG -n rsv-az305-bkp --backup-storage-redundancy LocallyRedundant
az backup vault backup-properties show -g $RG -n rsv-az305-bkp --query "[0].properties.softDeleteFeatureState" -o tsv
```

The last command prints `Enabled` (or `AlwaysON`). LRS is fine for a lab; production vaults that must survive a regional outage use GRS with cross-region restore. Redundancy can only be changed before the first item is protected.

In the portal you can see the same settings in the vault under **Properties** > **Backup configuration** and **Security settings**.

## 3. Configure backup and run it

1. In the portal, open the vault **rsv-az305-bkp** and select **Backup**.
2. Set **Where is your workload running?** to **Azure**, **What do you want to back up?** to **Azure FileShare**, and select **Backup**.
3. Under **Storage account**, select **Select**, choose your `staz305bkp...` account and select **OK**.
4. Under **FileShares to Backup**, select **Add**, tick **docs** and select **OK**.
5. Under **Policy details**, select **Create a new policy**. Name it `daily-7d`, set **Backup tier** to **Snapshot**, a daily schedule, and **Retain daily backups** for **7** days. Select **OK**.
6. Select **Enable backup** and wait for the deployment to finish.
7. Open **Backup items** > **Azure Storage (Azure Files)** > **docs**, select **Backup now**, keep the default retention and select **OK**.
8. Open **Backup Jobs** and wait until the backup job shows **Completed**, usually a few minutes.

## 4. Delete a file and restore it

1. Delete one file:

   ```bash
   az storage file delete --account-name $SA --account-key "$KEY" --share-name docs --path budget.txt
   ```

2. In the vault, open **Backup items** > **Azure Storage (Azure Files)** > **docs** and select **File Recovery**.
3. Select the restore point you just created. Set **Recovery destination** to **Original Location** and **In case of conflicts** to **Overwrite existing**.
4. Under **Select file**, browse the share, tick **budget.txt** and select **Select**, then **Restore**.
5. When the restore job in **Backup Jobs** shows **Completed**, list the files again:

   ```bash
   az storage file list --account-name $SA --account-key "$KEY" --share-name docs -o table
   ```

   `budget.txt` is back.

Now compare a share snapshot restore. The backup created a snapshot of the share:

1. Open the storage account, then **Data storage** > **File shares** > **docs** > **Snapshots**.
2. Select the snapshot, browse to `minutes.txt`, open its menu (**...**) and select **Restore**. Choose **Overwrite original file** and select **OK**.

Both work. The vault keeps snapshots on a schedule with retention and audit history; restoring from **Snapshots** is quicker for a one-off, and Windows users can do it themselves through **Previous Versions**.

## 5. Check protection in Business Continuity Center

1. In the portal search box, open **Business Continuity Center**.
2. Select **Protectable resources** (or **Protected items**, depending on the view) and filter by **Datasource type: Azure Files**. The `docs` share shows as protected by **rsv-az305-bkp**.
3. Switch the datasource type to **Azure Virtual Machines** or **Azure Blobs** and note any resources in your subscription that have no backup at all.

## Check your work

- The **Backup now** job finished with status **Completed**.
- `budget.txt` was deleted and then appeared again after the item-level restore.
- Business Continuity Center lists the `docs` share as protected.

## Clean up

Nothing from this lab is needed later. Soft delete keeps deleted backup data for 14 days and blocks deleting the vault, so turn it off first if your vault allows it (it can't be turned off when set to **AlwaysON**; then wait for the retention to pass before deleting the vault):

```bash
az backup vault backup-properties set -g $RG -n rsv-az305-bkp --soft-delete-feature-state Disable
az backup protection disable -g $RG -v rsv-az305-bkp --container-name "$SA" --item-name docs \
  --backup-management-type AzureStorage --workload-type AzureFileShare --delete-backup-data true --yes
az backup container unregister -g $RG -v rsv-az305-bkp --container-name "$SA" --backup-management-type AzureStorage --yes
az lock list -g $RG -o table
```

Azure Backup adds a delete lock to the storage account. If the last command lists one, remove it with `az lock delete --ids <lock id>`. Then delete the vault and the resource group:

```bash
az backup vault delete -g $RG -n rsv-az305-bkp --yes
az group delete -n $RG --yes
```

If a command reports that items are still soft-deleted, open the vault's **Backup items**, undelete and then delete them, or wait for the retention period to end. The lab costs cents.
