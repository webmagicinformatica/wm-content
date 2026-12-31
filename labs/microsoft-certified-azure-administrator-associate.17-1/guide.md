# Lab: Back up an Azure file share with a Recovery Services vault and restore a file

**Goal:** protect an Azure file share with a Recovery Services vault and a daily policy, take an on-demand backup, delete a file and restore it, and see where backup alerts and reports live.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 25 minutes. Azure Files backup charges a small monthly fee per protected share plus the snapshot storage; for one tiny share protected for an hour, it's a few cents at most. Clean up the same day.

**Before you start:**

- You need `rg-az104-labs` in East US. The vault must be in the **same region** as the storage account it protects.
- Set a name (run `echo` on each and note the value; if Cloud Shell reconnects, set it again to that same value, not a new random one):

```bash
NAME=stbak$RANDOM$RANDOM
```

## 1. Create a storage account, a share and two files

```bash
az storage account create -n $NAME -g rg-az104-labs -l eastus \
  --sku Standard_LRS --kind StorageV2
az storage share-rm create -g rg-az104-labs --storage-account $NAME -n labshare --quota 5
KEY=$(az storage account keys list -n $NAME -g rg-az104-labs --query "[0].value" -o tsv)
echo "budget 2027" > budget.txt
echo "team list" > team.txt
for f in budget.txt team.txt; do
  az storage file upload --account-name $NAME --account-key $KEY \
    --share-name labshare --source $f -o none
done
az storage file list --account-name $NAME --account-key $KEY --share-name labshare -o table
```

The list shows `budget.txt` and `team.txt`.

## 2. Create a Recovery Services vault and set its redundancy

```bash
az backup vault create -g rg-az104-labs -n rsv-az104 -l eastus
az backup vault backup-properties set -g rg-az104-labs -n rsv-az104 \
  --backup-storage-redundancy LocallyRedundant
```

Set redundancy **before** you protect anything: after the first backup it can't be changed for that vault. LRS is cheapest and fine for a lab; production vaults are often GRS, which also allows cross region restore.

## 3. Protect the share with a daily policy

1. In the portal, open **Recovery Services vaults > rsv-az104**.
2. On **Overview**, choose **+ Backup**.
3. **Where is your workload running?**: **Azure**. **What do you want to back up?**: **Azure File Share**. Choose **Backup**.
4. **Storage account**: choose **Select**, pick your account (`stbak...`) and choose **OK**. The vault registers the storage account.
5. **File shares to backup**: choose **Add**, tick `labshare` and choose **Add**.
6. **Policy**: choose **Create a new policy**. Name: `daily-7d`. Backup tier, if asked: **Snapshot**. Backup schedule: **Daily** at a time of your choice. Retention of daily backup point: **7** days. Choose **OK**.
7. Choose **Enable backup** and wait for the deployment to finish.

## 4. Run a backup now

1. In the vault, open **Protected items > Backup items > Azure Storage (Azure Files)** and select `labshare`.
2. Choose **Backup now**, keep the suggested retention date, and choose **OK**.
3. Open **Monitoring > Backup jobs**. Watch the **Backup** job for `labshare` move from **In progress** to **Completed**. A file share backup usually takes a minute or two, because it's a share snapshot.

## 5. Delete a file and restore it

1. Delete the file:

```bash
az storage file delete --account-name $NAME --account-key $KEY \
  --share-name labshare --path budget.txt
```

2. In the vault, open the `labshare` backup item and choose **File Recovery**.
3. **Restore Point**: select the point from step 4.
4. **Restore Destination**: **Original Location**. **In case of conflicts**: **Skip**.
5. **Select File**: choose **Add File**, browse the recovery point, tick `budget.txt` and choose **Select**.
6. Choose **Restore** and watch the **Restore** job in **Backup jobs** until it's **Completed**.
7. Check:

```bash
az storage file list --account-name $NAME --account-key $KEY --share-name labshare -o table
az storage file download --account-name $NAME --account-key $KEY \
  --share-name labshare --path budget.txt --dest restored.txt -o none && cat restored.txt
```

`budget.txt` is back, and `cat` prints `budget 2027`.

## 6. Find alerts and reports

1. In the vault, open **Monitoring > Alerts**. Built-in Azure Monitor alerts for failed backups and restores appear here; you'd route them to people with an action group and an alert processing rule.
2. Open **Monitoring > Backup reports**. It asks for a Log Analytics workspace: reports need a **diagnostic setting** on the vault that sends its data to a workspace. Note this and don't set it up now.

## Check your work

- The backup job completed.
- The deleted `budget.txt` is back in the share.
- `labshare` shows as protected in the vault's backup items.

## Clean up

1. In the vault, open the `labshare` backup item and choose **Stop backup**. Choose **Delete Backup Data**, type the share name to confirm, give a reason, and choose **Stop backup**.
2. Open **Manage > Backup Infrastructure > Storage accounts** (under Azure Storage Accounts), select your account and choose **Unregister**.
3. Delete the vault and the storage account:

```bash
unset KEY
az backup vault delete -g rg-az104-labs -n rsv-az104 --yes
az storage account delete -n $NAME -g rg-az104-labs --yes
```

If the storage account won't delete because of the `AzureBackupProtectionLock` delete lock that Backup adds, remove the lock and try again:

```bash
az lock delete -g rg-az104-labs -n AzureBackupProtectionLock \
  --resource-type Microsoft.Storage/storageAccounts --resource $NAME
az storage account delete -n $NAME -g rg-az104-labs --yes
```

Soft delete is always on now and can't be turned off. If the deleted backup item shows as **soft deleted**, delete the vault anyway (from the portal, or with the command above and Azure CLI 2.75 or later): a vault that holds only soft-deleted items moves to a soft-deleted state and is removed for good after the retention period (14 days by default, at no extra cost). Keep `rg-az104-labs`, or delete it if this was your last lab: `az group delete -n rg-az104-labs --yes`.
