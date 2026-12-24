# Lab: Prepare a lab subscription for security work

**Goal:** set up a safe place for every security lab that follows: a budget with alerts, one resource group, the resource providers the labs use, and a first look at Microsoft Defender for Cloud.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash) in your browser. About 15 minutes. Nothing in this lab costs money: budgets, resource groups and provider registrations are free.

**Before you start**

- Use a personal, free-trial or sandbox subscription where you are Owner. Never use a production subscription for these labs: several of them change tenant-wide settings.
- Cloud Shell needs a storage account the first time you open it, or you can choose **No storage account required** (ephemeral session). Either works for these labs.

## Create a budget with alerts

1. Sign in to the [Azure portal](https://portal.azure.com) with the account that owns your lab subscription.
2. Search for **Cost Management + Billing**, open **Cost Management**, and make sure the scope at the top is your lab subscription.
3. Select **Budgets > + Add**.
4. On **Create a budget**, fill in:
   - **Name:** `budget-sc500-labs`
   - **Reset period:** Monthly
   - **Amount:** a small figure, for example `15` (the currency is your billing currency).
5. Select **Next**. Under **Alert conditions**, add three rows, each with **Type:** Actual:
   - `50` % of budget
   - `80` % of budget
   - `100` % of budget
6. Under **Alert recipients (email)**, enter your own email address, then select **Create**.

A budget only sends emails; it does not stop resources. That is why every lab ends with a **Clean up** section.

## Confirm the subscription in Cloud Shell

7. Select the **Cloud Shell** icon in the portal's top bar and choose **Bash**.
8. Run:

   ```bash
   az account show --output table
   ```

   The output shows one row with the subscription's name, ID and state `Enabled`. If it is the wrong subscription, switch with `az account set --subscription "<name or id>"` and run the command again.

## Create the lab resource group

9. Create the resource group that every later lab uses:

   ```bash
   az group create --name rg-sc500-labs --location eastus
   ```

   The JSON output shows `"provisioningState": "Succeeded"` and `"location": "eastus"`.

## Register the resource providers

10. Register the four providers the labs depend on. Each command returns at once and the registration finishes in the background:

    ```bash
    az provider register --namespace Microsoft.Security
    az provider register --namespace Microsoft.OperationalInsights
    az provider register --namespace Microsoft.KeyVault
    az provider register --namespace Microsoft.Network
    ```

11. Check the state. Repeat after a minute if it still says `Registering`:

    ```bash
    for ns in Microsoft.Security Microsoft.OperationalInsights Microsoft.KeyVault Microsoft.Network; do
      echo "$ns: $(az provider show --namespace $ns --query registrationState --output tsv)"
    done
    ```

    You want four lines ending in `Registered`.

## Look at the Defender plans

12. In the portal, search for **Microsoft Defender for Cloud** and open it.
13. Select **Environment settings**, expand your tenant or management group, and select your lab subscription.
14. On **Defender plans**, read the list: Servers, App Service, Databases, Storage, Containers, Key Vault, Resource Manager, AI services and the CSPM plans. Note which are **On** and which are **Off**.
15. Do not turn on any paid plan now. Later labs turn on a plan only when they need one, and tell you to turn it off again. Foundational CSPM, the free posture features, is always available.

## Check your work

- **Cost Management > Budgets** shows `budget-sc500-labs` with three alert conditions (50%, 80% and 100%).
- `az group show --name rg-sc500-labs --query location --output tsv` prints `eastus`.
- The provider check prints `Registered` for all four namespaces.
- You can open the **Defender plans** page for your subscription and see each plan's status.

## Clean up

Keep the budget and the empty `rg-sc500-labs` resource group for the next labs. An empty resource group costs nothing. If you ever stop the labs for good, delete the resource group with `az group delete --name rg-sc500-labs --yes` and remove the budget.
