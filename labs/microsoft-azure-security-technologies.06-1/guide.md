# Lab: Deny public storage with a custom policy and exempt a recommendation in Defender for Cloud

**Goal:** write a custom Azure Policy that blocks storage accounts with public network access, see it refuse a deployment, and record an exemption for a Defender for Cloud recommendation the right way.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 30 minutes. Azure Policy and the free foundational CSPM in Defender for Cloud cost nothing; a storage account with no data costs a fraction of a cent.

**Before you start:** `rg-sc500-labs` exists and you are Owner of the subscription. Recommendations for new resources can take several hours to appear, and exemptions up to 24 hours to apply, so you may want to finish the last part the next day.

## Write the policy rule

1. Open Cloud Shell in Bash and write the rule:

   ```bash
   cat > deny-public-storage.json <<'EOF'
   {
     "if": {
       "allOf": [
         { "field": "type", "equals": "Microsoft.Storage/storageAccounts" },
         { "field": "Microsoft.Storage/storageAccounts/publicNetworkAccess", "notEquals": "Disabled" }
       ]
     },
     "then": { "effect": "deny" }
   }
   EOF
   ```

   `Microsoft.Storage/storageAccounts/publicNetworkAccess` is an alias: the name policy uses for that property. A missing value also counts as "not Disabled", so an account created with default settings is denied.

## Create and assign the definition

2. Create the definition and assign it to the lab resource group:

   ```bash
   az policy definition create --name sc500-deny-public-storage \
     --display-name "SC500: deny storage accounts with public network access" \
     --rules deny-public-storage.json --mode All
   RG_ID=$(az group show -n rg-sc500-labs --query id -o tsv)
   az policy assignment create --name sc500-deny-public-storage \
     --policy sc500-deny-public-storage --scope $RG_ID
   ```

   A new assignment usually takes effect within a few minutes. Wait about five minutes before the next step.

## Test the deny

3. Try to create an account with default settings:

   ```bash
   SA=stsc500pol$RANDOM
   az storage account create -g rg-sc500-labs -n $SA -l eastus --sku Standard_LRS
   ```

   The command fails with `RequestDisallowedByPolicy`. The message names the assignment `sc500-deny-public-storage`. If it succeeds, the assignment was not active yet: delete the account, wait a few more minutes and try again.

4. Create it with public network access disabled:

   ```bash
   az storage account create -g rg-sc500-labs -n $SA -l eastus --sku Standard_LRS \
     --public-network-access Disabled
   ```

   This time the account is created.

## Exempt a recommendation in Defender for Cloud

5. In the portal, open **Microsoft Defender for Cloud > Recommendations**. Search for a storage recommendation that lists your new account as an unhealthy resource, for example **Storage account should use a private link connection**. If your account is not listed yet, come back later; new resources can take several hours to be assessed. You can practise on any recommendation and resource in the meantime.
6. Open the recommendation and select **Exempt**.
7. For the scope, choose **Selected resources** and select your storage account.
8. **Exemption name:** `sc500-lab-mitigated`. Set the **expiration date** to seven days from today.
9. **Exemption category:** **Resolved through third-party service (mitigated)**. In the description, write the compensating control, for example `Public access disabled; private endpoint to follow`. Select **Create**.

A mitigated exemption counts the resource as healthy for the secure score. A waiver (**Risk accepted**) removes it from the score instead. Either way, the resource moves to the recommendation's **Not applicable** tab, which can take up to 24 hours.

## Find the control in the benchmark

10. Open **Regulatory compliance** and select **Microsoft cloud security benchmark**.
11. Expand the network security controls (for example **NS-2: Secure cloud services with network controls**) and find the recommendation you exempted under its control.

## Check your work

- Creating a storage account with default settings fails with `RequestDisallowedByPolicy`.
- The account with `--public-network-access Disabled` exists.
- The recommendation shows your account as exempted on its **Not applicable** tab (allow up to 24 hours).

## Clean up

1. In **Defender for Cloud > Environment settings > Exemptions**, select the ellipsis next to `sc500-lab-mitigated` and delete it.
2. In Cloud Shell:

   ```bash
   az policy assignment delete --name sc500-deny-public-storage --scope $RG_ID
   az policy definition delete --name sc500-deny-public-storage
   az storage account delete -g rg-sc500-labs -n $SA --yes
   ```
