# Lab: Versioning, soft delete, a lifecycle rule and a file share snapshot

**Goal:** turn on the recommended blob data protection, see a previous version kept automatically, bring back a deleted blob from its previous version, add a lifecycle rule, then create an Azure file share and take a snapshot of it.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 25 minutes. Costs well under a cent if you delete the account at the end.

**Before you start:**

- Continue with the storage account and `data` container from the previous labs, with public network access **Enabled from all networks**. Set `NAME=<your account name>` in Cloud Shell if needed.
- If the files `f1.txt` to `f10.txt` aren't in your Cloud Shell home folder any more, run `for i in $(seq 1 10); do echo hello $i > f$i.txt; done`.

## 1. Turn on versioning and soft delete

```bash
az storage account blob-service-properties update -n $NAME -g rg-az104-labs \
  --enable-versioning true \
  --enable-delete-retention true --delete-retention-days 7 \
  --enable-container-delete-retention true --container-delete-retention-days 7
```

The output shows `"isVersioningEnabled": true` and both retention policies enabled with 7 days. In the portal, the same settings are under **Data management > Data protection**.

## 2. Overwrite a blob and list its versions

```bash
az storage blob upload --account-name $NAME -c data -n f1.txt -f f1.txt \
  --auth-mode login --overwrite
echo "version two" > f1.txt
az storage blob upload --account-name $NAME -c data -n f1.txt -f f1.txt \
  --auth-mode login --overwrite
az storage blob list --account-name $NAME -c data --include v --auth-mode login \
  --prefix f1 --query "[].{name:name, version:versionId, current:isCurrentVersion}" -o table
```

The table shows `f1.txt` at least twice: the newest version with `current` set to `True`, and earlier versions with an empty `current`. Versioning kept the old content automatically. In the portal, open the blob and its **Versions** tab to see them; you could choose **Make current version** on an older one to go back.

## 3. Delete a blob and bring it back from a version

```bash
az storage blob delete --account-name $NAME -c data -n f2.txt --auth-mode login
az storage blob exists --account-name $NAME -c data -n f2.txt --auth-mode login
az storage blob list --account-name $NAME -c data --include v --auth-mode login \
  --prefix f2 --query "[].{name:name, version:versionId, current:isCurrentVersion}" -o table
```

`exists` returns `{"exists": false}`: there's no current version any more. But the list still shows `f2.txt` with a version ID and an empty `current` column. With versioning on, a delete turns the current version into a **previous version**, so nothing is lost. (Undelete is for soft-deleted versions and snapshots; it doesn't bring back a base blob when versioning is on.)

Promote that version by copying it over the base blob:

```bash
VID=$(az storage blob list --account-name $NAME -c data --include v --auth-mode login \
  --prefix f2 --query "[-1].versionId" -o tsv)
az storage blob copy start --account-name $NAME --auth-mode login \
  --destination-container data --destination-blob f2.txt \
  --source-uri "https://$NAME.blob.core.windows.net/data/f2.txt?versionid=$VID"
az storage blob exists --account-name $NAME -c data -n f2.txt --auth-mode login
```

Now `exists` returns `{"exists": true}`. In the portal, the same is **Show deleted blobs** (or the blob's **Versions** tab) > select the version > **Make current version**.

## 4. Add a lifecycle rule

Create the policy file:

```bash
cat > policy.json <<'EOF'
{
  "rules": [
    {
      "enabled": true,
      "name": "data-cool-then-delete",
      "type": "Lifecycle",
      "definition": {
        "filters": {"blobTypes": ["blockBlob"], "prefixMatch": ["data/"]},
        "actions": {
          "baseBlob": {
            "tierToCool": {"daysAfterModificationGreaterThan": 30},
            "delete": {"daysAfterModificationGreaterThan": 365}
          }
        }
      }
    }
  ]
}
EOF
az storage account management-policy create --account-name $NAME -g rg-az104-labs --policy @policy.json
az storage account management-policy show --account-name $NAME -g rg-az104-labs --query "policy.rules[].name"
```

The last command prints `["data-cool-then-delete"]`. The prefix `data/` matches every blob in the `data` container. In the portal, **Data management > Lifecycle management** shows the rule in list view and code view. Nothing moves today: the rule acts on blobs older than 30 days, and the platform runs policies about once a day.

## 5. Create a file share and upload a file

```bash
az storage share-rm create -g rg-az104-labs --storage-account $NAME -n labshare --quota 5
KEY=$(az storage account keys list -n $NAME -g rg-az104-labs --query "[0].value" -o tsv)
az storage file upload --account-name $NAME --account-key $KEY \
  --share-name labshare --source f3.txt
az storage file list --account-name $NAME --account-key $KEY --share-name labshare -o table
```

The share has a 5 GiB quota, and the list shows `f3.txt`. In the portal, **Data storage > File shares** (labelled **Classic file shares** in some portal views) **> labshare** shows the same; its **Connect** button would give you a script to mount it.

## 6. Take a share snapshot

```bash
az storage share-rm snapshot -g rg-az104-labs --storage-account $NAME -n labshare
```

The output includes a `snapshotTime`. In the portal, open **labshare > Snapshots** and see it listed. Snapshots are read-only and incremental; you could browse one and restore `f3.txt` from it.

## Check your work

- `f1.txt` has more than one version, with one marked current.
- `f2.txt` was deleted and then restored from its previous version.
- The lifecycle policy `data-cool-then-delete` is listed.
- `labshare` has a snapshot.

## Clean up

This is the last lab that uses the account. Clear the key and delete the account:

```bash
unset KEY
az storage account delete -n $NAME -g rg-az104-labs --yes
```

Deleting the account removes its blobs, versions, soft-deleted data, the share and its snapshots. Keep `rg-az104-labs`.
