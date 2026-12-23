# Lab: Deploy, modify and export with Bicep

**Goal:** write a small Bicep file, preview it with what-if, deploy it, change it and see the change in a second what-if, then export the resource group and decompile the export to Bicep.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 25 minutes. One empty storage account costs nothing noticeable if you delete it the same day.

**Before you start:**

- You need `rg-az104-labs`. Cloud Shell already has the Azure CLI with Bicep built in; run `az bicep version` to check (if it says Bicep isn't installed, run `az bicep install`).
- Pick a unique storage account name (3 to 24 lowercase letters and numbers): `NAME=stbicep$RANDOM$RANDOM`.

## 1. Write main.bicep

```bash
cat > main.bicep <<'EOF'
@minLength(3)
@maxLength(24)
param storageName string
param location string = resourceGroup().location

resource st 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageName
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
  }
}

output blobEndpoint string = st.properties.primaryEndpoints.blob
EOF
```

Read it once: two parameters (one with decorators, one with a default), one resource with a symbolic name `st`, and an output. To edit it later, run `code main.bicep` to open Cloud Shell's editor.

## 2. Preview with what-if

```bash
az deployment group what-if -g rg-az104-labs --template-file main.bicep \
  --parameters storageName=$NAME
```

The output lists one resource with **+ Create** and a summary like **Resource changes: 1 to create**. Nothing has been deployed yet.

## 3. Deploy

```bash
az deployment group create -g rg-az104-labs --name deploy-1 --template-file main.bicep \
  --parameters storageName=$NAME --query properties.outputs
```

After about a minute, you see the `blobEndpoint` output, such as `https://<name>.blob.core.windows.net/`. The deployment used **incremental** mode, the default, so nothing else in the resource group was touched.

## 4. Modify the file: add a SKU parameter

Open `main.bicep` with `code main.bicep` and make two changes:

1. Under the `location` parameter, add:

```bicep
@allowed([
  'Standard_LRS'
  'Standard_GRS'
])
param skuName string = 'Standard_LRS'
```

2. In the resource, replace `name: 'Standard_LRS'` inside `sku` with `name: skuName`.

Save with **Ctrl+S** and close the editor. Then preview the change:

```bash
az deployment group what-if -g rg-az104-labs --template-file main.bicep \
  --parameters storageName=$NAME skuName=Standard_GRS
```

This time the storage account shows **~ Modify**, with a line like `sku.name: "Standard_LRS" => "Standard_GRS"`. Try `skuName=Premium_LRS` too: the command fails validation because the value isn't in the `@allowed` list.

## 5. Deploy the change and look at the history

```bash
az deployment group create -g rg-az104-labs --name deploy-2 --template-file main.bicep \
  --parameters storageName=$NAME skuName=Standard_GRS --query properties.provisioningState
az storage account show -n $NAME -g rg-az104-labs --query sku.name
```

You see `"Succeeded"` and `"Standard_GRS"`. In the portal, open **rg-az104-labs > Settings > Deployments**. Both deployments are listed, as `deploy-1` and `deploy-2`, with status **Succeeded**. Without `--name`, both would get the default name `main`, and the second would replace the first in the history. Open one to see its inputs, outputs and **Template**.

## 6. Export the resource group and decompile it

```bash
az group export -n rg-az104-labs > exported.json
az bicep decompile --file exported.json
ls exported.*
```

You may see warnings: export and decompile are best effort. `ls` shows `exported.json` and `exported.bicep`. Open `exported.bicep` with `code exported.bicep` and compare it with your `main.bicep`: the export has a parameter for the account name, many default properties you never set, and none of your decorators. That's why exported templates need tidying before you reuse them.

## Check your work

- The second what-if showed a **Modify** for the SKU.
- `az storage account show` returns `Standard_GRS`.
- `exported.bicep` exists in your Cloud Shell home folder.

## Clean up

Delete the storage account and keep the resource group:

```bash
az storage account delete -n $NAME -g rg-az104-labs --yes
```

You can keep `main.bicep` in Cloud Shell; it costs nothing. Deployment history entries don't cost anything either.
