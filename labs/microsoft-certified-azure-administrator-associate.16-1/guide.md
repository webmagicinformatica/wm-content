# Lab: Diagnostic settings, a KQL query and an alert with an action group

**Goal:** send a storage account's blob logs to a Log Analytics workspace, query them with KQL, then create an action group and a metric alert that emails you when the account gets busy.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 25 minutes. The workspace bills only for data it ingests (a few cents here), a metric alert rule costs a few cents a month pro rata, and emails from action groups are free up to a generous monthly amount.

**Before you start:**

- You need `rg-az104-labs`.
- Set names (run `echo` on each and note the value; if Cloud Shell reconnects, set it again to that same value, not a new random one):

```bash
NAME=stmon$RANDOM$RANDOM
EMAIL="you@example.com"   # replace with your own email address
```

## 1. Create a Log Analytics workspace

```bash
az monitor log-analytics workspace create -g rg-az104-labs -n law-az104 -l eastus
LAW_ID=$(az monitor log-analytics workspace show -g rg-az104-labs -n law-az104 --query id -o tsv)
```

## 2. Create a storage account and a diagnostic setting

```bash
az storage account create -n $NAME -g rg-az104-labs -l eastus \
  --sku Standard_LRS --kind StorageV2 --allow-blob-public-access false
ACCOUNT_ID=$(az storage account show -n $NAME -g rg-az104-labs --query id -o tsv)
```

Now the diagnostic setting, in the portal:

1. Open the storage account and choose **Monitoring > Diagnostic settings**.
2. Select **blob** in the list of services, then **+ Add diagnostic setting**.
3. Name: `diag-blob`. Under **Logs**, tick **StorageRead**, **StorageWrite** and **StorageDelete**.
4. Under **Destination details**, tick **Send to Log Analytics workspace** and pick `law-az104`.
5. Choose **Save**.

CLI fallback:

```bash
az monitor diagnostic-settings create -n diag-blob \
  --resource "$ACCOUNT_ID/blobServices/default" --workspace $LAW_ID \
  --logs '[{"category":"StorageRead","enabled":true},{"category":"StorageWrite","enabled":true},{"category":"StorageDelete","enabled":true}]'
```

Resource logs aren't collected at all until a diagnostic setting sends them somewhere. Platform **metrics** are collected automatically.

## 3. Create some activity

```bash
KEY=$(az storage account keys list -n $NAME -g rg-az104-labs --query "[0].value" -o tsv)
az storage container create --account-name $NAME --account-key $KEY -n data
for i in $(seq 1 5); do
  echo hello $i > m$i.txt
  az storage blob upload --account-name $NAME --account-key $KEY -c data -n m$i.txt -f m$i.txt --overwrite -o none
  az storage blob download --account-name $NAME --account-key $KEY -c data -n m$i.txt -f out$i.txt -o none
done
```

Wait 5 to 10 minutes: logs take a few minutes to arrive in the workspace.

## 4. Query the logs with KQL

1. Open **Log Analytics workspaces > law-az104 > Logs**. Close the query gallery if it opens, and switch the editor to **KQL mode** if it offers a simple mode.
2. Run:

```kusto
StorageBlobLogs
| where TimeGenerated > ago(1h)
| summarize count() by OperationName, StatusCode
| order by count_ desc
```

You see rows such as `PutBlob` and `GetBlob` with status `201` and `200`, and their counts. If the result is empty, wait a few more minutes and run it again.

## 5. Create an action group

```bash
az monitor action-group create -g rg-az104-labs -n ag-email --short-name agemail \
  --action email me $EMAIL
```

You receive an email saying you were added to the action group `ag-email`. The short name appears in SMS and email notifications.

## 6. Create a metric alert and make it fire

```bash
az monitor metrics alert create -g rg-az104-labs -n alert-busy-storage \
  --scopes $ACCOUNT_ID --condition "total Transactions > 20" \
  --window-size 5m --evaluation-frequency 1m --severity 3 \
  --action ag-email --description "More than 20 transactions in 5 minutes"
for i in $(seq 1 40); do
  az storage blob list --account-name $NAME --account-key $KEY -c data -o none
done
```

The loop makes 40 list calls, each one transaction. Within about 5 to 10 minutes, the alert fires. Open **Monitor > Alerts**: the alert `alert-busy-storage` shows **Severity 3** and **Fired**, and you get an email from Azure Monitor. A few minutes after the traffic stops, it changes to **Resolved**, because metric alerts are stateful.

## Check your work

- The KQL query returns rows by operation and status.
- The alert reached **Fired** in **Monitor > Alerts**, and you got the email.

## Clean up

```bash
unset KEY
az monitor metrics alert delete -g rg-az104-labs -n alert-busy-storage
az monitor action-group delete -g rg-az104-labs -n ag-email
az monitor diagnostic-settings delete -n diag-blob --resource "$ACCOUNT_ID/blobServices/default"
az storage account delete -n $NAME -g rg-az104-labs --yes
az monitor log-analytics workspace delete -g rg-az104-labs -n law-az104 --yes --force
```

`--force` deletes the workspace at once instead of keeping it recoverable for 14 days. Keep `rg-az104-labs`.
