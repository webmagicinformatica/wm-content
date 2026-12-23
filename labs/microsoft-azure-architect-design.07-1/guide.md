# Lab: Protect blob data with versioning, soft delete, a lifecycle rule and an immutability policy

**Goal:** build a storage account that refuses account keys, recover a deleted blob from its versions, add a lifecycle rule, make a container immutable for a day, and share one blob with a user delegation SAS.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes. A few small blobs cost cents; everything is deleted at the end.

**Before you start:** open **Cloud Shell** (Bash). This lab uses **LRS**: it keeps the lab cheap and supports the archive tier, which ZRS and GZRS accounts don't offer.

## 1. Create the account without shared key access

```bash
RG=rg-az305-stor
LOC=westeurope
SA=staz305stor$RANDOM
az group create -n $RG -l $LOC
az storage account create -n $SA -g $RG -l $LOC --sku Standard_LRS --kind StorageV2 \
  --allow-shared-key-access false --min-tls-version TLS1_2 --allow-blob-public-access false
SAID=$(az storage account show -n $SA -g $RG --query id -o tsv)
az role assignment create --role "Storage Blob Data Contributor" --scope $SAID \
  --assignee "$(az ad signed-in-user show --query id -o tsv)"
```

With shared key access disabled, every request must use Microsoft Entra ID, so each `az storage` command below uses `--auth-mode login`. Wait a minute for the role assignment before step 2.

## 2. Turn on recovery features and recover a blob

1. Enable versioning, blob soft delete and container soft delete:

   ```bash
   az storage account blob-service-properties update -n $SA -g $RG --enable-versioning true \
     --enable-delete-retention true --delete-retention-days 7 \
     --enable-container-delete-retention true --container-delete-retention-days 7
   ```

   Portal path: the account > **Data management** > **Data protection**.

2. Upload a file, overwrite it, then delete it:

   ```bash
   az storage container create --account-name $SA -n docs --auth-mode login
   echo "version one" > report.txt
   az storage blob upload --account-name $SA -c docs -n report.txt -f report.txt --auth-mode login
   echo "version two" > report.txt
   az storage blob upload --account-name $SA -c docs -n report.txt -f report.txt --overwrite --auth-mode login
   az storage blob delete --account-name $SA -c docs -n report.txt --auth-mode login
   ```

3. List the versions:

   ```bash
   az storage blob list --account-name $SA -c docs --include v --auth-mode login \
     --query "[].{name:name, version:versionId, current:isCurrentVersion}" -o table
   ```

4. Restore the first version. In the portal, open the **docs** container, turn on **Show deleted blobs**, select `report.txt` > **Versions**, select the oldest version and choose **Make current version**. CLI alternative: download the oldest version and upload it again:

   ```bash
   V1=$(az storage blob list --account-name $SA -c docs --include v --auth-mode login --query "sort_by([], &versionId)[0].versionId" -o tsv)
   az storage blob download --account-name $SA -c docs -n report.txt --version-id $V1 -f restored.txt --auth-mode login
   az storage blob upload --account-name $SA -c docs -n report.txt -f restored.txt --auth-mode login
   ```

## 3. Add a lifecycle rule

```bash
cat > policy.json <<'JSON'
{"rules":[{"enabled":true,"name":"tier-and-tidy","type":"Lifecycle","definition":{
  "filters":{"blobTypes":["blockBlob"]},
  "actions":{"baseBlob":{"tierToCool":{"daysAfterModificationGreaterThan":30},
                         "tierToArchive":{"daysAfterModificationGreaterThan":180}},
             "version":{"delete":{"daysAfterCreationGreaterThan":90}}}}}]}
JSON
az storage account management-policy create --account-name $SA -g $RG --policy @policy.json
```

Portal view: **Data management** > **Lifecycle management** > **Code view** shows the same JSON. Rules run about once a day.

## 4. Make a container immutable for a day

```bash
az storage container create --account-name $SA -n records --auth-mode login
az storage container immutability-policy create --account-name $SA -g $RG -c records --period 1
echo "trade 1001" > trade.txt
az storage blob upload --account-name $SA -c records -n trade.txt -f trade.txt --auth-mode login
az storage blob delete --account-name $SA -c records -n trade.txt --auth-mode login
az storage blob upload --account-name $SA -c records -n trade.txt -f trade.txt --overwrite --auth-mode login
```

Both the delete and the overwrite fail: the blob is under a **time-based retention policy**. The policy is **unlocked**, so you can still remove it. Never lock a policy in a lab: a locked policy can't be removed until it expires.

## 5. Share one blob with a user delegation SAS

```bash
EXPIRY=$(date -u -d "+1 hour" '+%Y-%m-%dT%H:%MZ')
SAS=$(az storage blob generate-sas --account-name $SA -c docs -n report.txt --permissions r \
  --expiry $EXPIRY --auth-mode login --as-user -o tsv)
curl "https://$SA.blob.core.windows.net/docs/report.txt?$SAS"
```

The file's content is printed. The SAS is signed with a key derived from your Entra credentials, not the account key, which is disabled.

## Check your work

- The deleted `report.txt` is back from an earlier version.
- The lifecycle rule is saved.
- The blob in **records** refused delete and overwrite.
- The user delegation SAS worked with no account key.

## Clean up

Nothing from this lab is needed later. Remove the unlocked policy first, then the resource group:

```bash
ETAG=$(az storage container immutability-policy show --account-name $SA -g $RG -c records --query etag -o tsv)
az storage container immutability-policy delete --account-name $SA -g $RG -c records --if-match "$ETAG"
az group delete -n $RG --yes
```
