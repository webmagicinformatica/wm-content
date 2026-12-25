# Lab: Deploy a hardened resource with Bicep, and fix drift with a Modify policy and a remediation task

**Goal:** treat security settings as code: deploy a storage account from a Bicep file with secure defaults and a `@secure()` parameter, preview changes with what-if, then use an Azure Policy `Modify` effect and a remediation task to fix a resource that was created without the required tag.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 30 minutes. Nothing here costs money (empty storage accounts and policies cost nothing noticeable).

**Before you start:** `rg-sc500-labs` exists. You did the custom policy lab in this section. You are Owner of the subscription. Cloud Shell has Bicep built in (`az bicep version`).

## Write a hardened Bicep file

1. In Cloud Shell, create `storage.bicep` (`code storage.bicep` opens an editor):

   ```bicep
   @description('Globally unique storage account name')
   param name string
   param location string = resourceGroup().location

   @secure()
   @description('An example secret value; never given a default or written to outputs')
   param appSecret string

   resource sa 'Microsoft.Storage/storageAccounts@2023-05-01' = {
     name: name
     location: location
     sku: { name: 'Standard_LRS' }
     kind: 'StorageV2'
     tags: { owner: 'sc500' }
     properties: {
       minimumTlsVersion: 'TLS1_2'
       supportsHttpsTrafficOnly: true
       allowBlobPublicAccess: false
       allowSharedKeyAccess: false
       publicNetworkAccess: 'Disabled'
     }
   }

   output secretLength int = length(appSecret)
   ```

   `@secure()` keeps the value out of deployment history and logs. Outputs are stored in deployment history, so never output a secret itself (the length is fine for a lab).

## Preview, then deploy

2. Preview what would change:

   ```bash
   SA=stsc500iac$RANDOM
   read -s APP_SECRET   # type any test value and press Enter
   az deployment group what-if -g rg-sc500-labs --template-file storage.bicep \
     --parameters name=$SA appSecret="$APP_SECRET"
   ```

   The output lists `+ Microsoft.Storage/storageAccounts/<name>` with every property it will set.
3. Deploy:

   ```bash
   az deployment group create -g rg-sc500-labs -n iac-storage --template-file storage.bicep \
     --parameters name=$SA appSecret="$APP_SECRET" --query properties.outputs
   ```

4. In the portal, open the resource group > **Settings > Deployments > iac-storage > Inputs**. The `appSecret` value isn't shown. This is why secrets go in `@secure()` parameters (or Key Vault references in a parameters file), never in plain parameters.
5. Run the same `what-if` again: it reports `= Nochange` (or no changes), because the deployed resource matches the code. If someone changed a setting by hand, what-if would show it as drift.

## Assign a Modify policy for a required tag

6. Assign the built-in policy **Add a tag to resources** to the resource group. It uses the `Modify` effect, which needs a managed identity to change resources:

   ```bash
   DEF=$(az policy definition list --query "[?displayName=='Add a tag to resources'].name" -o tsv)
   RG_ID=$(az group show -n rg-sc500-labs --query id -o tsv)
   az policy assignment create -n add-dataclass-tag --display-name "Add dataClass tag" \
     --policy $DEF --scope $RG_ID \
     --params '{"tagName":{"value":"dataClass"},"tagValue":{"value":"internal"}}' \
     --mi-system-assigned --location eastus --role Contributor --identity-scope $RG_ID
   ```

   The assignment gets a system-assigned identity with Contributor on the resource group, which the remediation task uses.

## See the policy work on new and existing resources

7. New resources are tagged as they're created. Create a second account by hand:

   ```bash
   SA2=stsc500new$RANDOM
   az storage account create -g rg-sc500-labs -n $SA2 -l eastus --sku Standard_LRS --allow-blob-public-access false --public-network-access Disabled --query tags
   ```

   Policy assignments take up to 30 minutes to start applying. If `tags` doesn't include `dataClass`, wait and try with another name.
8. Existing resources (like the Bicep one) aren't changed until you remediate. Trigger a compliance scan and create a remediation task:

   ```bash
   az policy state trigger-scan -g rg-sc500-labs
   az policy remediation create -n fix-dataclass -g rg-sc500-labs --policy-assignment add-dataclass-tag
   az policy remediation show -n fix-dataclass -g rg-sc500-labs --query "{state:provisioningState, deployments:deploymentStatus}"
   ```

   The scan takes several minutes. When the remediation shows `Succeeded`, check the Bicep account:

   ```bash
   az storage account show -g rg-sc500-labs -n $SA --query tags
   ```

   Expected: `owner` and `dataClass: internal`.
9. Run the Bicep `what-if` once more. It now shows the `dataClass` tag as a change it would remove, because the code doesn't have it. Policy and IaC must agree: add the tag to the Bicep file, or the next deployment and the policy will keep fighting.

## Check your work

- The deployment's inputs don't show `appSecret`.
- `add-dataclass-tag` has a system-assigned identity, and `fix-dataclass` succeeded.
- Both storage accounts have the `dataClass: internal` tag.

## Clean up

10. Delete the assignment and the accounts:

    ```bash
    az policy assignment delete -n add-dataclass-tag --scope $RG_ID
    az role assignment list --scope $RG_ID --query "[?principalType=='ServicePrincipal' && roleDefinitionName=='Contributor'].{id:id, who:principalId}" -o table
    az storage account delete -g rg-sc500-labs -n $SA --yes
    az storage account delete -g rg-sc500-labs -n $SA2 --yes
    rm -f storage.bicep
    ```

    If the second command lists the assignment's identity, remove that role assignment with `az role assignment delete --ids <id>` (deleting the policy assignment deletes its identity, which can leave an orphaned role assignment shown as **Identity not found**).

## Troubleshooting

- **`what-if` fails with `InvalidTemplate`:** check the Bicep file with `az bicep build --file storage.bicep`, which prints line numbers.
- **The remediation finds 0 resources:** the compliance scan hasn't finished. Wait until `az policy state list -g rg-sc500-labs --filter "complianceState eq 'NonCompliant'" -o table` lists the account, then create the remediation again.
- **`AuthorizationFailed` in the remediation:** the assignment's identity needs a role that can write tags (Contributor or Tag Contributor) at the assignment scope.
