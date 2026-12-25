# Lab: Find and fix overprivileged role assignments, and protect resources with locks

**Goal:** review who has which Azure role at which scope, replace a broad Contributor assignment with a narrow built-in role, and add `CanNotDelete` and `ReadOnly` locks to see how locks stop even an Owner.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 25 minutes. Nothing here costs money (a storage account with no data costs nothing noticeable; you delete it at the end).

**Before you start:** `rg-sc500-labs` exists (first lab). The test user `sc500-user` from the Entra lab exists; if not, create any test user in the Microsoft Entra admin center. You are Owner of the subscription.

## Create a resource and an overprivileged assignment

1. In Cloud Shell:

   ```bash
   RG=rg-sc500-labs
   SA=stsc500lock$RANDOM
   az storage account create -g $RG -n $SA -l eastus --sku Standard_LRS --allow-blob-public-access false
   USER_ID=$(az ad user list --filter "startswith(userPrincipalName,'sc500-user')" --query "[0].id" -o tsv)
   RG_ID=$(az group show -n $RG --query id -o tsv)
   az role assignment create --assignee-object-id $USER_ID --assignee-principal-type User --role Contributor --scope $RG_ID
   ```

   Imagine `sc500-user` only needs to read blobs in this one storage account. Contributor on the whole resource group is far more than that.

## Review the assignments

2. List every assignment that applies to the resource group, including inherited ones:

   ```bash
   az role assignment list --resource-group $RG --include-inherited \
     --query "[].{who:principalName, type:principalType, role:roleDefinitionName, scope:scope}" -o table
   ```

   You see your own Owner (inherited from the subscription) and `sc500-user` as Contributor on the resource group.
3. In the portal, open the resource group > **Access control (IAM) > Role assignments**. Filter **Role** to **Privileged administrator roles** (Owner, Contributor, User Access Administrator, Role Based Access Control Administrator). These roles can change resources or access, so each needs a reason.
4. Open **Microsoft Defender for Cloud > Recommendations** and search for `owner` or `permissions`. Recommendations such as limiting the number of subscription owners, or removing accounts with owner permissions that are blocked from signing in, are how posture management flags overprivileged access.

## Replace it with least privilege

5. Give the right role at the right scope, then remove the broad one:

   ```bash
   SA_ID=$(az storage account show -g $RG -n $SA --query id -o tsv)
   az role assignment create --assignee-object-id $USER_ID --assignee-principal-type User \
     --role "Storage Blob Data Reader" --scope $SA_ID
   az role assignment delete --assignee $USER_ID --role Contributor --scope $RG_ID
   az role assignment list --assignee $USER_ID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
   ```

   The last command shows only **Storage Blob Data Reader** on the storage account. Note the difference: Contributor is a control-plane role (manage resources) and doesn't even grant blob data access when Entra authorization is enforced; Storage Blob Data Reader is a data-plane role scoped to one account.

## Add a delete lock

6. Locks apply to everyone, including Owners, and are inherited by child resources:

   ```bash
   az lock create --name lock-no-delete --lock-type CanNotDelete --resource-group $RG
   az storage account delete -g $RG -n $SA --yes
   ```

   The delete fails with `ScopeLocked`. You can still change the account:

   ```bash
   az storage account update -g $RG -n $SA --tags env=lab
   ```

   That succeeds: `CanNotDelete` allows reads and changes, but not deletion.

## Try a read-only lock

7. Replace it with a read-only lock on the storage account only:

   ```bash
   az lock delete --name lock-no-delete --resource-group $RG
   az lock create --name lock-read-only --lock-type ReadOnly --resource-group $RG \
     --resource $SA --resource-type Microsoft.Storage/storageAccounts
   az storage account update -g $RG -n $SA --tags env=test
   az storage account keys list -g $RG -n $SA
   ```

   Both commands fail with `ScopeLocked`. Listing keys fails too, because it's a POST operation on the control plane. This is the classic trap: a `ReadOnly` lock can break tools and portal pages that read keys or settings with POST calls.

## Check your work

- `sc500-user` has only **Storage Blob Data Reader** on the storage account and no Contributor assignment.
- Deleting the storage account failed under `CanNotDelete`; updating it failed under `ReadOnly`.
- `az lock list -g $RG -o table` shows `lock-read-only`.

## Clean up

8. Remove the lock, then the assignment and the account:

   ```bash
   az lock delete --name lock-read-only --resource-group $RG --resource $SA --resource-type Microsoft.Storage/storageAccounts
   az role assignment delete --assignee $USER_ID --role "Storage Blob Data Reader" --scope $SA_ID
   az storage account delete -g $RG -n $SA --yes
   ```

## Troubleshooting

- **`USER_ID` is empty:** the user's name doesn't start with `sc500-user`. Find it with `az ad user list --query "[].userPrincipalName" -o tsv` and adjust the filter.
- **You can't delete a lock:** deleting locks needs `Microsoft.Authorization/locks/delete`, which Owner and User Access Administrator have; Contributor doesn't.
- **The lock didn't block immediately:** locks can take a few seconds to apply. Retry the command.
