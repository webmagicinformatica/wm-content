# Lab: Build a governance baseline with a management group, Azure Policy and tag inheritance

**Goal:** put a practice subscription under a management group, enforce allowed regions and tag inheritance with Azure Policy, prove both work, then protect a resource group with a lock.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes of work, plus a few minutes of waiting for policy to take effect. Management groups, policies and locks are free; the storage account costs cents and is deleted at the end.

**Before you start:** sign in to the Azure portal with an account that is Owner of the practice subscription. Pick a lab region and its pair, for example `westeurope` and `northeurope`, and use them throughout. Open **Cloud Shell** (Bash) from the portal's top bar.

## 1. Create the management group and move the subscription

1. In the portal search box, type **Management groups** and open it.
2. Select **Create**. Set **Management group ID** to `mg-az305-lab` and **Display name** to `AZ-305 lab`. Select **Submit**. It's created under the **Tenant Root Group**.
3. Open `mg-az305-lab`, select **Subscriptions** > **Add**, choose your practice subscription and select **Save**.

CLI alternative:

```bash
az account management-group create --name mg-az305-lab --display-name "AZ-305 lab"
az account management-group subscription add --name mg-az305-lab --subscription "$(az account show --query id -o tsv)"
```

If you aren't allowed to manage management groups in your tenant, skip this step and use your **subscription** as the scope in step 2.

## 2. Assign the two policies

1. Open **Policy** > **Assignments** > **Assign policy**.
2. **Scope:** select `mg-az305-lab`. **Policy definition:** search for and select **Allowed locations**.
3. On **Parameters**, set **Allowed locations** to your two regions. Select **Review + create** > **Create**.
4. Select **Assign policy** again. Same scope; policy definition **Inherit a tag from the resource group if missing**.
5. On **Parameters**, set **Tag Name** to `CostCenter`.
6. On **Remediation**, keep **Create a Managed Identity** ticked, with a **System assigned** identity in your lab region. Select **Review + create** > **Create**.

New assignments can take up to 30 minutes to take effect, usually a few minutes. Carry on and retry if the next step doesn't fail yet.

## 3. Test the region rule

In Cloud Shell, set variables and create the resource group with its tag:

```bash
RG=rg-az305-gov
LOC=westeurope            # one of your allowed regions
SA=staz305gov$RANDOM
az group create -n $RG -l $LOC --tags CostCenter=lab
```

Try a storage account in a region you didn't allow:

```bash
az storage account create -n ${SA}x -g $RG -l eastus --sku Standard_LRS
```

The command fails with **RequestDisallowedByPolicy**, naming the **Allowed locations** assignment. Note the error.

## 4. Test tag inheritance and remediation

1. Create a storage account in the allowed region with no tags:

   ```bash
   az storage account create -n $SA -g $RG -l $LOC --sku Standard_LRS
   az resource show -g $RG -n $SA --resource-type Microsoft.Storage/storageAccounts --query tags
   ```

2. The output shows `"CostCenter": "lab"`: the **modify** effect added the tag at creation. If it's empty, wait a few minutes and create another account.
3. Existing resources aren't changed automatically. Open **Policy** > **Remediation**, select the **Inherit a tag** assignment and **Remediate** to create a remediation task for any older resources.

## 5. Check compliance and add a lock

1. Open **Policy** > **Compliance**. Find both assignments and record their compliance state and the number of non-compliant resources (resources created earlier in other regions show as non-compliant; they aren't deleted).
2. Add a lock to the resource group:

   ```bash
   az lock create --name lock-nodelete --lock-type CanNotDelete --resource-group $RG
   az storage account delete -n $SA -g $RG --yes
   ```

3. The delete fails with **ScopeLocked**. A lock protects resources even from Owners until someone removes the lock.

## Check your work

- The storage account in a disallowed region was refused with a policy error.
- The new storage account carries the inherited `CostCenter=lab` tag.
- **Policy** > **Compliance** lists both assignments.
- The `CanNotDelete` lock blocked the delete.

## Clean up

Nothing from this lab is needed later. Policy and management groups cost nothing, but remove them so later labs aren't restricted:

```bash
az lock delete --name lock-nodelete --resource-group $RG
az group delete -n $RG --yes
```

Then in the portal: open **Policy** > **Assignments**, delete both assignments; open `mg-az305-lab` > **Access control (IAM)** > **Role assignments** and remove any assignment shown as **Identity not found** (left by the tag policy's managed identity); open **Management groups** > `mg-az305-lab` > **Subscriptions**, select your subscription and **Move** it back to **Tenant Root Group**; finally delete `mg-az305-lab`.
