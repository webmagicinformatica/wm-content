# Lab: Enforce tags with Azure Policy and protect a resource group with a lock

**Goal:** use one **Deny** policy to block resource groups without a `CostCenter` tag, one **Modify** policy to copy the tag from a resource group to the resources inside it, and a **CanNotDelete** lock to stop the group being deleted.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 25 minutes. Policy assignments and locks are free; the small storage account costs well under a cent if you delete it the same day.

**Before you start:**

- You need **Owner** on the subscription (or **Resource Policy Contributor** plus **User Access Administrator**), because the Modify assignment creates a managed identity with a role.
- Policy assignments can take several minutes, and sometimes up to about 30 minutes, to take effect. If a step doesn't behave as described, wait and try again.

## 1. Require a tag on resource groups (Deny)

1. In the portal, search for **Policy** and open it. Choose **Assignments > Assign policy**.
2. **Scope**: select your subscription (leave the resource group empty).
3. **Policy definition**: select the three dots, search for `Require a tag on resource groups`, select it and choose **Add**.
4. **Assignment name**: `require-costcenter-rg`.
5. On the **Parameters** tab, untick **Only show parameters that need input or review** if needed, and set **Tag Name** to `CostCenter`.
6. Choose **Review + create**, then **Create**.

CLI fallback:

```bash
SUB_ID=$(az account show --query id -o tsv)
DEF=$(az policy definition list \
  --query "[?displayName=='Require a tag on resource groups'].name" -o tsv)
az policy assignment create --name require-costcenter-rg \
  --policy $DEF --scope /subscriptions/$SUB_ID \
  --params '{"tagName": {"value": "CostCenter"}}'
```

## 2. Test the Deny effect

After a few minutes, in Cloud Shell:

```bash
az group create --name rg-az104-notag --location eastus
```

It fails with **RequestDisallowedByPolicy**, naming the assignment `require-costcenter-rg`. Now create it with the tag:

```bash
az group create --name rg-az104-notag --location eastus --tags CostCenter=lab
```

This time the output shows `"provisioningState": "Succeeded"` and the tag.

## 3. Inherit the tag from the resource group (Modify)

1. In **Policy > Assignments > Assign policy**, set **Scope** to your subscription **and** the resource group `rg-az104-notag`.
2. **Policy definition**: `Inherit a tag from the resource group if missing`.
3. **Assignment name**: `inherit-costcenter`.
4. **Parameters**: **Tag Name** `CostCenter`.
5. On the **Remediation** tab, notice that a **system-assigned managed identity** will be created, with a role that lets it change tags. It's used by remediation tasks to fix resources that already exist.
6. Choose **Review + create**, then **Create**.

## 4. Create an untagged resource and see the tag appear

Wait a few minutes for the assignment to apply, then create a storage account without any tags. Storage account names must be 3 to 24 lowercase letters and numbers, and unique across Azure:

```bash
NAME=stnotag$RANDOM$RANDOM
az storage account create -n $NAME -g rg-az104-notag -l eastus --sku Standard_LRS
az storage account show -n $NAME -g rg-az104-notag --query tags
```

The last command prints `{"CostCenter": "lab"}`. You didn't add it: the Modify effect copied it from the resource group as the account was created.

## 5. Protect the resource group with a lock

```bash
az lock create --name keep --lock-type CanNotDelete --resource-group rg-az104-notag
az group delete -n rg-az104-notag --yes
```

The delete fails with a **ScopeLocked** error naming the lock. A CanNotDelete lock still allows reads and changes, but blocks deletion, even for Owners. In the portal, you can see it at **rg-az104-notag > Settings > Locks**.

## 6. Check compliance

1. Open **Policy > Compliance**.
2. Find `require-costcenter-rg` and `inherit-costcenter`. A new assignment shows **Not started** until the first evaluation, which can take up to about 30 minutes. Open each one to see the resources it evaluated.

## Check your work

- Creating `rg-az104-notag` without a tag was denied.
- `az storage account show ... --query tags` shows `CostCenter` = `lab`, inherited from the group.
- `az group delete` was blocked by the `keep` lock.

## Clean up

Remove the lock first, then the resource-group assignment, the group, and the subscription assignment:

```bash
SUB_ID=$(az account show --query id -o tsv)
az lock delete --name keep --resource-group rg-az104-notag
az policy assignment delete --name inherit-costcenter \
  --scope /subscriptions/$SUB_ID/resourceGroups/rg-az104-notag
az group delete -n rg-az104-notag --yes
az policy assignment delete --name require-costcenter-rg \
  --scope /subscriptions/$SUB_ID
```

If you assigned the policies in the portal, use the assignment names you gave them. Remove the Deny assignment before the next labs, or every new resource group will need a `CostCenter` tag. Keep `rg-az104-labs`.
