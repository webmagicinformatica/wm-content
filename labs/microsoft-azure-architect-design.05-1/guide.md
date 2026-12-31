# Lab: Route resource logs to Log Analytics and alert on them

**Goal:** send a storage account's blob logs to a Log Analytics workspace with a diagnostic setting, query them with KQL, alert on a burst of deletes through an action group, and set a table's retention.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes, plus waiting time for logs to arrive. Ingestion of a few hundred log rows and one alert rule cost cents; everything is deleted at the end.

**Before you start:** open **Cloud Shell** (Bash). Have an email address you can read during the lab.

## 1. Create the workspace and storage account

```bash
RG=rg-az305-mon
LOC=westeurope
SA=staz305mon$RANDOM
az group create -n $RG -l $LOC
az monitor log-analytics workspace create -g $RG -n law-az305 -l $LOC
LAWID=$(az monitor log-analytics workspace show -g $RG -n law-az305 --query id -o tsv)
az storage account create -n $SA -g $RG -l $LOC --sku Standard_LRS
SAID=$(az storage account show -n $SA -g $RG --query id -o tsv)
az role assignment create --role "Storage Blob Data Contributor" --scope $SAID \
  --assignee "$(az ad signed-in-user show --query id -o tsv)"
az storage container create --account-name $SA -n files --auth-mode login
```

If the container command returns an authorisation error, wait a minute for the role assignment and run it again.

## 2. Add a diagnostic setting on the blob service

Resource logs for blobs are set on the **blob service**, not on the account itself:

```bash
az monitor diagnostic-settings create -n blob-to-law \
  --resource "$SAID/blobServices/default" --workspace $LAWID \
  --logs '[{"category":"StorageRead","enabled":true},{"category":"StorageWrite","enabled":true},{"category":"StorageDelete","enabled":true}]' \
  --metrics '[{"category":"Transaction","enabled":true}]'
```

Portal path: the storage account > **Monitoring** > **Diagnostic settings** > **blob** > **Add diagnostic setting**. Tick **StorageRead**, **StorageWrite**, **StorageDelete** and **Transaction**, choose **Send to Log Analytics workspace** and select `law-az305`.

## 3. Generate activity and query it

1. Upload eight small files, list them, and delete one:

   ```bash
   for i in 1 2 3 4 5 6 7 8; do echo "file $i" > f$i.txt
     az storage blob upload --account-name $SA -c files -n f$i.txt -f f$i.txt --auth-mode login --only-show-errors; done
   az storage blob list --account-name $SA -c files --auth-mode login -o table
   az storage blob delete --account-name $SA -c files -n f8.txt --auth-mode login
   ```

2. Wait 5 to 10 minutes. Open **law-az305** > **Logs**, close the queries gallery, and run:

   ```kusto
   StorageBlobLogs
   | where TimeGenerated > ago(1h)
   | summarize Operations = count() by OperationName, CallerIpAddress
   | order by Operations desc
   ```

3. You see **PutBlob**, **ListBlobs** and **DeleteBlob** rows from Cloud Shell's IP address.

## 4. Alert on a burst of deletes

1. Create an action group with your email (replace the address):

   ```bash
   az monitor action-group create -g $RG -n ag-az305 --short-name az305 \
     --action email me you@example.com
   AGID=$(az monitor action-group show -g $RG -n ag-az305 --query id -o tsv)
   ```

2. Create a log search alert rule that fires when more than five deletes happen in five minutes:

   ```bash
   az monitor scheduled-query create -g $RG -n alert-blob-deletes --scopes $LAWID \
     --condition "count 'Deletes' > 5" \
     --condition-query Deletes="StorageBlobLogs | where OperationName == 'DeleteBlob'" \
     --window-size 5m --evaluation-frequency 5m --severity 2 --action-groups $AGID
   ```

   Portal path: **Monitor** > **Alerts** > **Create** > **Alert rule**, scope `law-az305`, signal **Custom log search**, the same query, threshold **Greater than 5**, then add the action group.

3. Delete the remaining seven files:

   ```bash
   for i in 1 2 3 4 5 6 7; do az storage blob delete --account-name $SA -c files -n f$i.txt --auth-mode login; done
   ```

4. Within about 15 minutes, the alert fires and the email arrives. Check **Monitor** > **Alerts** for the fired alert.

## 5. Check the table plan and retention

1. Open **law-az305** > **Settings** > **Tables** and find **StorageBlobLogs**. Note its **Table plan** (Analytics) and retention.
2. Select **...** > **Manage table**, set **Analytics retention** (older portal views call it interactive retention) to **30 days** and save. CLI alternative:

   ```bash
   az monitor log-analytics workspace table update -g $RG --workspace-name law-az305 \
     -n StorageBlobLogs --retention-time 30
   ```

## Check your work

- The KQL query shows your blob operations grouped by operation and IP address.
- The alert email arrived after the burst of deletes.
- The **StorageBlobLogs** table shows its plan and the 30-day retention you set.

## Clean up

Nothing from this lab is needed later. Delete the resource group, which removes the workspace, storage account, alert rule and action group:

```bash
az group delete -n $RG --yes
```
