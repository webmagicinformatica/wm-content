# Lab: Create a least-privilege custom role and protect a Recovery Services vault

**Goal:** replace a broad built-in role with a custom role that allows only what operators need, and switch on the settings that stop someone deleting your backups.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 25 minutes. Custom roles are free, and an empty Recovery Services vault costs nothing.

**Before you start:** `rg-sc500-labs` exists and you are Owner of the subscription.

## Look at a built-in role

1. Open Cloud Shell in Bash and look at what Virtual Machine Contributor allows:

   ```bash
   az role definition list --name "Virtual Machine Contributor" \
     --query "[0].permissions[0].actions" --output tsv
   ```

   The list is long: it includes creating and deleting VMs, managing disks and joining networks. An operator who only starts and restarts VMs needs far less.

## Write and create the custom role

2. Save the IDs you need and write the role definition:

   ```bash
   SUB=$(az account show --query id -o tsv)
   RG_ID=/subscriptions/$SUB/resourceGroups/rg-sc500-labs
   cat > vm-operator.json <<EOF
   {
     "Name": "SC500 VM Operator",
     "IsCustom": true,
     "Description": "Read, start, restart and power off VMs in the lab resource group.",
     "Actions": [
       "Microsoft.Compute/virtualMachines/read",
       "Microsoft.Compute/virtualMachines/start/action",
       "Microsoft.Compute/virtualMachines/restart/action",
       "Microsoft.Compute/virtualMachines/powerOff/action",
       "Microsoft.Resources/subscriptions/resourceGroups/read"
     ],
     "NotActions": [],
     "DataActions": [],
     "NotDataActions": [],
     "AssignableScopes": [ "$RG_ID" ]
   }
   EOF
   cat vm-operator.json
   ```

   Check that `AssignableScopes` shows your real subscription ID, not a variable name.

3. Create the role and confirm it:

   ```bash
   az role definition create --role-definition vm-operator.json
   az role definition list --custom-role-only true --output table
   ```

   The table lists `SC500 VM Operator`. Because `AssignableScopes` holds only the resource group, the role can be assigned there and nowhere else. A new custom role can take a few minutes to appear in the portal.

## Create a Recovery Services vault

4. Create the vault:

   ```bash
   az backup vault create -g rg-sc500-labs -n rsv-sc500 -l eastus
   ```

   The output shows `"provisioningState": "Succeeded"`.

## Review soft delete

5. In the portal, open **Recovery Services vaults > rsv-sc500 > Properties**.
6. Under **Security settings**, select **Update**. Soft delete is on and cannot be turned off: in Azure public regions it is enforced for every Recovery Services vault and Backup vault. Set the soft delete retention to `14` days (the range is 14 to 180, and the first 14 days cost nothing extra) and select **Update**.

## Enable an immutable vault

7. Still on **Properties**, find **Immutable vault** and select **Settings**.
8. Tick **Enable vault immutability** and select **Apply**. Leave it unlocked.

An enabled immutable vault blocks operations that could lose recovery points, such as reducing retention. Locking it makes the setting permanent, which would stop you deleting the vault cleanly later.

## Read the vault's security level

9. Search for **Resiliency** (formerly Azure Business Continuity Center) and open the vaults view, or check the vault's **Properties**, to find its **security level**: Poor, Fair, Good or Excellent. Read which settings raise it: soft delete, immutability (and locking it), and multi-user authorization with a Resource Guard. Excellent needs irreversible protection, such as locked immutability, together with multi-user authorization.

## Check your work

- `az role definition list --name "SC500 VM Operator" --query "[0].{actions:permissions[0].actions, scopes:assignableScopes}"` shows only the five actions and the resource group scope.
- The vault's **Properties** show soft delete with 14-day retention, and **Immutable vault** shows **Enabled** (not locked).

## Clean up

1. Delete the vault. It holds no backup items, so this works while immutability is unlocked:

   ```bash
   az backup vault delete -g rg-sc500-labs -n rsv-sc500 --yes
   ```

2. Delete the custom role (it has no assignments):

   ```bash
   az role definition delete --name "SC500 VM Operator" --scope $RG_ID
   ```

Neither the role nor the empty vault cost anything while they existed.
