# Lab: Deploy a Bicep file as a deployment stack with deny settings

**Goal:** deploy a small Bicep file as a deployment stack, see its deny assignment block a manual change, remove a resource from the file and watch the stack delete it, and preview a change with what-if.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes. The storage account and the Free App Configuration store are free or cost cents.

**Before you start:** sign in to the Azure portal as Owner of the practice subscription (stacks with deny settings need the Owner or Azure Deployment Stack Owner role) and open **Cloud Shell** (Bash). You can have only one Free App Configuration store per subscription; if you already have one, delete it or use `standard` in the file and delete it soon after. Nothing from the previous lab is needed.

## 1. Write and build the Bicep file

In Cloud Shell, create a folder and open the editor:

```bash
mkdir -p ~/az305-iac && cd ~/az305-iac
code main.bicep
```

Paste this file and save it (Ctrl+S):

```bicep
param prefix string
param location string = resourceGroup().location

resource sa 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: '${prefix}${uniqueString(resourceGroup().id)}'
  location: location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
  properties: { minimumTlsVersion: 'TLS1_2' }
}

resource appcs 'Microsoft.AppConfiguration/configurationStores@2024-05-01' = {
  name: '${prefix}-appcs-${uniqueString(resourceGroup().id)}'
  location: location
  sku: { name: 'free' }
}
```

Build it to check the syntax:

```bash
az bicep build --file main.bicep
```

A `main.json` ARM template appears with no errors.

## 2. Create the stack

```bash
RG=rg-az305-iac
az group create -n $RG -l westeurope
az stack group create --name stack-az305 --resource-group $RG \
  --template-file main.bicep --parameters prefix=az305 \
  --action-on-unmanage deleteResources \
  --deny-settings-mode denyWriteAndDelete --yes
```

- `--action-on-unmanage deleteResources`: a resource removed from the file is deleted on the next update.
- `--deny-settings-mode denyWriteAndDelete`: a deny assignment stops anyone changing or deleting the managed resources outside the stack. You could add `--deny-settings-excluded-principals <object id>` for a break-glass account; leave yourself out of it here so you can see the block.

List what the stack manages:

```bash
az stack group show --name stack-az305 -g $RG --query "resources[].id" -o tsv
```

In the portal, open the resource group and select **Settings** > **Deployment stacks** > **stack-az305**. The **Managed resources** list shows the storage account and the App Configuration store, and **Deny settings** shows **Deny write and delete**.

## 3. Try a manual change

1. Open the storage account, then **Settings** > **Configuration**.
2. Set **Minimum TLS version** to **Version 1.0** and select **Save**. The save fails with an error that names a **deny assignment** created by the deployment stack.
3. Return to **Overview** and select **Delete**. The delete fails for the same reason.
4. Look at the assignment itself: open the storage account's **Access control (IAM)** > **Deny assignments**.

Even an Owner can't change the resource directly. Changes go through the template and the stack.

## 4. Remove a resource from the file

1. Edit `main.bicep` (`code main.bicep`), delete the whole `resource appcs ...` block and save.
2. Update the stack by running the same command again:

   ```bash
   az stack group create --name stack-az305 --resource-group $RG \
     --template-file main.bicep --parameters prefix=az305 \
     --action-on-unmanage deleteResources \
     --deny-settings-mode denyWriteAndDelete --yes
   az resource list -g $RG --query "[].type" -o tsv
   ```

3. Only `Microsoft.Storage/storageAccounts` is left. The App Configuration store was deleted because it is no longer in the file. With `detachAll`, it would have stayed as an ordinary, unmanaged resource instead.

## 5. Preview a change with what-if

1. In `main.bicep`, change `'Standard_LRS'` to `'Standard_ZRS'` and save.
2. Preview the change without applying it:

   ```bash
   az deployment group what-if -g $RG --template-file main.bicep --parameters prefix=az305
   ```

3. The output marks the storage account with `~ Modify` and shows the SKU changing from `Standard_LRS` to `Standard_ZRS`. Nothing has changed yet: what-if is a review step to run in a pipeline before every deployment. Change the SKU back and don't apply it.

## Check your work

- The stack listed its managed resources and showed **Deny write and delete**.
- The manual TLS change and the delete were refused by the deny assignment.
- Removing the App Configuration store from the file deleted it on the next stack update.
- What-if previewed a SKU change without applying it.

## Clean up

Nothing from this lab is needed later. Delete the stack and everything it manages, then the resource group:

```bash
az stack group delete --name stack-az305 -g $RG --action-on-unmanage deleteAll --yes
az group delete -n $RG --yes
rm -rf ~/az305-iac
```

The resources are free or cost cents.
