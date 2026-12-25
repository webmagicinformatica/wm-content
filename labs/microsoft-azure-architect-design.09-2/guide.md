# Lab: Back up a VM to a Recovery Services vault and restore its disks

**Goal:** protect a virtual machine with Azure Backup: create a Recovery Services vault, enable backup with a policy, take an on-demand backup, restore the disks from the recovery point, and see how storage redundancy and soft delete fit a business continuity design.

**Where and cost:** your own Azure subscription: Azure Cloud Shell (Bash) and the Azure portal. About 45 minutes of work plus waiting time (the first backup takes 20 to 60 minutes). A `Standard_B1s` VM costs about a US cent an hour. Azure Backup bills a monthly fee per protected instance (about 17 US cents a day for a small VM) plus backup storage; the disks and snapshots add a little more. The lab costs under 1 US dollar if you delete everything the same day. Delete everything the same day.

**Before you start:** sign in as Owner or Contributor of the practice subscription and open Cloud Shell (Bash). Watch the lessons on backup and recovery in this section.

## 1. Create a VM and a vault

```bash
RG=rg-az305-backup
LOC=westeurope
VAULT=rsv-az305-$RANDOM
az group create -n $RG -l $LOC
az vm create -g $RG -n vm-az305-app --image Ubuntu2404 --size Standard_B1s \
  --admin-username azureuser --generate-ssh-keys --public-ip-address "" --nsg-rule NONE
az backup vault create -g $RG -n $VAULT -l $LOC
az backup vault backup-properties set -g $RG -n $VAULT --backup-storage-redundancy LocallyRedundant
az backup vault backup-properties set -g $RG -n $VAULT --soft-delete-feature-state Disable
az backup vault backup-properties show -g $RG -n $VAULT -o json | grep -i 'storageModelType\|softDeleteFeatureState'
```

Expected: `LocallyRedundant` and `Disabled`. (The two settings are separate commands: given together, the CLI applies only the soft delete change.) The VM needs no public IP: Azure VM backup doesn't need explicit outbound connectivity. Two design notes:

- **Storage redundancy** can only be changed before the first item is protected. Production vaults usually keep the default **geo-redundant** storage, optionally with **Cross Region Restore**. This lab uses LRS to keep it cheap.
- **Soft delete** keeps deleted backup data for 14 days to protect against ransomware and mistakes. It's on by default and should stay on in production; you turn it off here only so the vault can be deleted at the end of the lab.

## 2. Enable backup

```bash
az backup policy list -g $RG -v $VAULT --query "[].name" -o tsv
az backup protection enable-for-vm -g $RG -v $VAULT --vm vm-az305-app --policy-name DefaultPolicy
```

`DefaultPolicy` takes one backup a day and keeps it for 30 days. In the portal, open the vault > **Manage > Backup policies > DefaultPolicy** to see the schedule, the instant restore snapshot retention (kept in your resource group for fast restores) and the retention ranges you could add (weekly, monthly, yearly).

## 3. Take an on-demand backup

```bash
CONTAINER=$(az backup container list -g $RG -v $VAULT --backup-management-type AzureIaasVM --query "[0].name" -o tsv)
ITEM=$(az backup item list -g $RG -v $VAULT --query "[0].name" -o tsv)
az backup protection backup-now -g $RG -v $VAULT -c $CONTAINER -i $ITEM \
  --backup-management-type AzureIaasVM --retain-until $(date -d '+7 days' +%d-%m-%Y)
az backup job list -g $RG -v $VAULT --query "[].{op:properties.operation, status:properties.status}" -o table
```

The job shows `Backup` `InProgress`. Run the last command every few minutes until it says `Completed` (20 to 60 minutes; the snapshot phase finishes first, then the transfer to the vault).

## 4. Restore the disks

Restoring disks (instead of replacing the VM) is the safest way to get data back: you get managed disks you can attach or build a VM from.

```bash
RP=$(az backup recoverypoint list -g $RG -v $VAULT -c $CONTAINER -i $ITEM \
  --backup-management-type AzureIaasVM --query "[0].name" -o tsv)
SA=staz305rst$RANDOM
az storage account create -g $RG -n $SA -l $LOC --sku Standard_LRS --allow-blob-public-access false
az backup restore restore-disks -g $RG -v $VAULT -c $CONTAINER -i $ITEM -r $RP \
  --storage-account $SA --target-resource-group $RG
az backup job list -g $RG -v $VAULT --query "[].{op:properties.operation, status:properties.status}" -o table
```

The storage account is a staging location for the restore. When the `Restore` job says `Completed` (10 to 20 minutes):

```bash
az disk list -g $RG --query "[].name" -o tsv
```

A new OS disk from the recovery point is listed next to the VM's own disk. In the portal, the vault's **Backup items > Azure Virtual Machine > vm-az305-app** also offers **File Recovery** (mount a recovery point to copy single files) and **Create new** or **Replace existing** VM restores.

## 5. Compare with Azure Site Recovery

Backup protects data (restore points over days or years; RPO of about a day with the default policy). Disaster recovery for a whole region needs Azure Site Recovery replication to another region (RPO in seconds to minutes, planned and unplanned failover). Open the vault > **Getting started > Site Recovery** and read the steps; you don't need to enable it.

## Check your work

- `az backup item list -g $RG -v $VAULT -o table` shows `vm-az305-app` protected with a last backup status of `Completed`.
- A restore job completed and a restored disk exists in `rg-az305-backup`.
- You can explain when you'd pick GRS with Cross Region Restore, and when Site Recovery instead of backup.

## Clean up

Stop protection and delete the backup data, then delete the resource group:

```bash
az backup protection disable -g $RG -v $VAULT -c $CONTAINER -i $ITEM \
  --backup-management-type AzureIaasVM --delete-backup-data true --yes
az group delete -n rg-az305-backup --yes
```

If the group deletion fails because the vault still holds items, wait a few minutes and run it again. The instant restore snapshots live in a resource group named like `AzureBackupRG_westeurope_1`; delete it too:

```bash
az group list --query "[?starts_with(name,'AzureBackupRG_')].name" -o tsv
az group delete -n <that group name> --yes
```

## Troubleshooting

- **`backup-storage-redundancy` can't be changed:** an item is already protected. Delete the vault and start again.
- **The vault can't be deleted, with items in soft-deleted state:** soft delete was still on when you stopped protection. Undelete the item in the portal (**Backup items > ... > Undelete**), turn soft delete off, then stop protection with delete data again.
- **The backup job fails with an extension or connectivity error:** the VM agent or backup extension can't reach Azure. Check the VM is running and its VM agent is **Ready** (**Properties** in the portal), then retry `backup-now`.
- **`date: invalid date`:** on macOS use `date -v+7d +%d-%m-%Y`; in Cloud Shell the command works as written.
