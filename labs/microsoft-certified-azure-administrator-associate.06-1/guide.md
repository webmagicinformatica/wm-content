# Lab: Create a storage account, change its redundancy and copy data with AzCopy

**Goal:** create a general-purpose v2 storage account with secure defaults, give yourself a data role so you can work without account keys, copy and sync files with AzCopy, and change the account's redundancy from LRS to GRS.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 25 minutes. A few kilobytes of blob data cost well under a cent; GRS costs a little more than LRS per GB, which is still nothing at this size.

**Before you start:**

- You need `rg-az104-labs` from the first lab, and **Owner** or **User Access Administrator** on it to assign yourself a role.
- Open Cloud Shell in **Bash**. Commands below use variables, so run them in the same session; if Cloud Shell restarts, set `NAME` again.

## 1. Create the storage account

Pick a globally unique name of 3 to 24 lowercase letters and numbers:

```bash
NAME=staz104$RANDOM$RANDOM
echo $NAME
az storage account create -n $NAME -g rg-az104-labs -l eastus \
  --sku Standard_LRS --kind StorageV2 \
  --min-tls-version TLS1_2 --allow-blob-public-access false
```

The output ends with `"provisioningState": "Succeeded"`. Note the name: the next two labs reuse this account.

In the portal, open the account's **Overview** and check: **Performance** Standard, **Replication** Locally-redundant storage (LRS), **Account kind** StorageV2. Under **Settings > Configuration**, **Allow Blob anonymous access** is **Disabled** and **Minimum TLS version** is **Version 1.2**.

## 2. Give yourself a data role

Being Owner of the subscription lets you manage the account, but reading and writing blob data with your own identity needs a **data** role:

```bash
ME=$(az ad signed-in-user show --query id -o tsv)
ACCOUNT_ID=$(az storage account show -n $NAME -g rg-az104-labs --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User \
  --role "Storage Blob Data Contributor" --scope $ACCOUNT_ID
```

Role assignments can take a few minutes to apply. If the next step says you don't have permission, wait two minutes and try again.

## 3. Create a container

```bash
az storage container create --account-name $NAME -n data --auth-mode login
```

The output is `{"created": true}`. `--auth-mode login` means the CLI uses your Microsoft Entra sign-in, not an account key.

## 4. Copy ten files with AzCopy

```bash
for i in $(seq 1 10); do echo hello $i > f$i.txt; done
export AZCOPY_AUTO_LOGIN_TYPE=AZCLI
azcopy copy './f*.txt' "https://$NAME.blob.core.windows.net/data/"
```

AzCopy reuses your Azure CLI sign-in. Its summary ends with **Number of File Transfers Completed: 10** and **Final Job Status: Completed**. Check:

```bash
az storage blob list --account-name $NAME -c data --auth-mode login \
  --query "[].name" -o tsv
```

You see `f1.txt` to `f10.txt`.

## 5. Sync only what changed

```bash
echo "changed" >> f3.txt
azcopy sync . "https://$NAME.blob.core.windows.net/data/" --include-pattern 'f*.txt'
```

The summary reports **1** file transferred: `sync` compares the source and destination and copies only `f3.txt`, which is newer. That's the difference from `copy`, which copies everything you name.

## 6. Change the redundancy to GRS

```bash
az storage account update -n $NAME -g rg-az104-labs --sku Standard_GRS
az storage account show -n $NAME -g rg-az104-labs \
  --query "{sku:sku.name, primary:primaryLocation, secondary:secondaryLocation}"
```

You see `"sku": "Standard_GRS"`, `"primary": "eastus"` and `"secondary": "westus"`, the paired region. LRS to GRS is a simple setting change; moving to ZRS is a **conversion**, which is a different process. In the portal, **Data management > Redundancy** now shows both regions on a map.

## Check your work

- The `data` container lists ten blobs.
- `azcopy sync` transferred one file.
- The account shows `Standard_GRS` with a secondary location.

## Clean up

Keep the account and its `data` container for the next two labs. If you are stopping here, delete it:

```bash
az storage account delete -n $NAME -g rg-az104-labs --yes
```

Storage of a few kilobytes costs well under a cent, even if you keep it for a while.
