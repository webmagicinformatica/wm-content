# Lab: Create resources from Azure Cloud Shell and deploy a Bicep file

## Goal

Create a resource group with the Azure CLI, see the same group from Azure PowerShell, and then deploy a storage account from a Bicep file. Deploy the same file twice to see that a declarative template is repeatable: the second run creates nothing new.

## Where and cost

- **Where:** your own Azure subscription, in Azure Cloud Shell (Bash) in the Azure portal.
- **Time:** about 25 minutes.
- **Cost:** nothing measurable. An empty storage account costs nothing measurable, and you delete it at the end.

## Before you start

You need an Azure subscription and your region (`<your-region>`, written as a location name such as `centralindia`, `westeurope` or `eastus`). Cloud Shell already has the Azure CLI, Bicep support and Azure PowerShell installed, and you are already signed in.

## Create a resource group with the Azure CLI

1. In the Azure portal, select the **Cloud Shell** icon (`>_`) and choose **Bash**. If this is your first time, choose **No storage account required**, select your subscription and select **Apply**.
2. Create the group:

```bash
az group create --name rg-az900-iac --location <your-region>
```

The output is JSON with `"name": "rg-az900-iac"` and `"provisioningState": "Succeeded"`.

3. List your groups:

```bash
az group list --output table
```

You see `rg-az900-iac` with your location and **Succeeded**, and `rg-az900-labs` if you kept it.

## See the same group from Azure PowerShell

4. In the Cloud Shell toolbar, select **Switch to PowerShell** and confirm. The prompt changes to `PS /home/<user>>`.
5. Run:

```powershell
Get-AzResourceGroup -Name rg-az900-iac
```

PowerShell shows the same group: **ResourceGroupName** `rg-az900-iac`, its **Location** and **ProvisioningState** `Succeeded`. Both tools call the same Azure Resource Manager APIs.

6. Select **Switch to Bash** and confirm.

## Write the Bicep file

7. Create `main.bicep`. Either run `code main.bicep` to open the Cloud Shell editor, paste the file below, save with Ctrl+S and close with Ctrl+Q, or create it in one step with this command:

```bash
cat > main.bicep <<'BICEP'
@description('Location for the storage account. The default is the resource group location.')
param location string = resourceGroup().location

@description('A storage account name that is unique and repeatable for this resource group.')
param storageAccountName string = 'stiac${uniqueString(resourceGroup().id)}'

resource storageAccount 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageAccountName
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    accessTier: 'Hot'
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
  }
}

output storageAccountName string = storageAccount.name
BICEP
```

8. Check the file with `cat main.bicep`. Notice what it does and does not say: it declares **what** you want (one Standard_LRS, StorageV2 account in the group's location), not the steps to create it. `uniqueString(resourceGroup().id)` returns the same 13 characters every time for the same resource group, so the name is unique in Azure and stable between runs.

## Deploy it, then deploy it again

9. Deploy the file to the resource group:

```bash
az deployment group create --resource-group rg-az900-iac --template-file main.bicep
```

The CLI compiles the Bicep file to an ARM template (JSON) and sends it to Azure Resource Manager. After a minute it prints JSON with `"provisioningState": "Succeeded"` and, under `outputs`, the storage account name.

10. List what is in the group:

```bash
az resource list --resource-group rg-az900-iac --output table
```

You see one storage account named `stiac` followed by 13 letters and digits.

11. In the portal, open **Resource groups > rg-az900-iac > Settings > Deployments**. The deployment `main` (named after the file) shows **Succeeded**. Select it to see the resource it deployed.
12. Run the same deployment command from step 9 again. It succeeds again, and `az resource list --resource-group rg-az900-iac --output table` still shows exactly one storage account: Resource Manager compared the template with what exists and found nothing to add. This is what "repeatable" (idempotent) means.

## Check your work

- `rg-az900-iac` holds one storage account created from `main.bicep`.
- The resource group's **Deployments** page lists your deployment as **Succeeded**.

## Clean up

Delete the whole resource group, which removes the storage account with it:

```bash
az group delete --name rg-az900-iac --yes
```

The command returns when the group is gone (a minute or two); `az group list --output table` no longer shows it. An empty storage account costs nothing measurable, but don't leave it behind. Keep `rg-az900-labs` if you still have it for the next labs.
