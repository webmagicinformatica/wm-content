# Lab: Prepare your Azure subscription with a budget alert and a lab resource group

**Goal:** set up the safety net for every lab that follows: a monthly budget with email alerts, one resource group for all lab resources in a region that supports the models you need, and a working Azure Cloud Shell.

**Where and cost:** your own Azure subscription, in the Azure portal in your browser. About 10 minutes. Budgets and empty resource groups are free. Cloud Shell is free if you choose the session option without a storage account.

**Before you start:**

- An Azure subscription (a free account or pay-as-you-go) and an account with **Owner** or **Contributor** on it.
- The email address where you want cost alerts.
- Choose your lab region now and use it for every lab: **East US 2** or **Sweden Central** are good choices because Microsoft Foundry recommends them for the Responses API.

## Step 1: Confirm your subscription

1. Go to `https://portal.azure.com` and sign in.
2. In the search box at the top, type `Subscriptions` and select **Subscriptions**.
3. Note the **Subscription name** you will use for the labs. If you see more than one, pick one and use it every time.
4. Check **My role** for that subscription shows **Owner** or **Contributor**. If it doesn't, ask the subscription owner before you continue.

## Step 2: Create a monthly budget with three alerts

1. In the top search box, type `Cost Management` and select **Cost Management**.
2. In the left menu, under **Monitoring**, select **Budgets**. (Menu groupings change from time to time; look for **Budgets** if it sits elsewhere.)
3. Check the **Scope** at the top shows your lab subscription. If not, select **Scope**, choose the subscription and select **Select**.
4. Select **+ Add**.
5. On **Create budget**, fill in:
   - **Name:** `ai901-labs-budget`
   - **Reset period:** **Monthly**
   - **Creation date** and **Expiration date:** leave the defaults
   - **Amount:** `10` (or a small amount in your billing currency)
6. Select **Next**.
7. Under **Alert conditions**, add three rows:
   - **Type:** **Actual**, **% of budget:** `50`
   - **Type:** **Actual**, **% of budget:** `80`
   - **Type:** **Actual**, **% of budget:** `100`
8. Under **Alert recipients (email)**, enter your email address.
9. Select **Create**.

You return to the **Budgets** list, which now shows `ai901-labs-budget` with its amount and current spend (probably 0).

Remember: a budget only sends emails. It never stops or deletes resources. Clean-up at the end of each lab is what keeps your bill low.

## Step 3: Create the lab resource group

1. In the top search box, type `Resource groups` and select **Resource groups**.
2. Select **+ Create**.
3. On the **Basics** tab, fill in:
   - **Subscription:** your lab subscription
   - **Resource group:** `rg-ai901-labs`
   - **Region:** **(US) East US 2** or **(Europe) Sweden Central**
4. Select **Review + create**, wait for "Validation passed", then select **Create**.
5. Select **Go to resource group** in the notification, or refresh the list. `rg-ai901-labs` appears with your chosen **Location**, and it contains no resources yet.

## Step 4: Open Azure Cloud Shell

1. In the portal's top bar, select the **Cloud Shell** icon (**>_**).
2. If asked to choose an environment, select **Bash**.
3. If Cloud Shell asks about storage, choose the option that needs **no storage account** (an ephemeral session), select your lab subscription, and select **Apply**. Labels can differ slightly; the point is not to create a storage account.
4. When the prompt appears, run:

```bash
python3 --version
az account show --query "{subscription:name, user:user.name}" --output table
```

The first command prints a version such as `Python 3.12.x`; it must be **3.10 or later**. The second prints a small table with your subscription name and the account you are signed in as. Check that the subscription matches the one from Step 1. If it doesn't, switch with:

```bash
az account set --subscription "<your subscription name>"
```

## Command-line fallback for the resource group

You can create the resource group from Cloud Shell instead of Step 3 (use `eastus2` or `swedencentral`):

```bash
az group create --name rg-ai901-labs --location swedencentral
az group show --name rg-ai901-labs --query "{name:name, location:location}" --output table
```

The first command prints JSON ending with `"provisioningState": "Succeeded"`. The second shows the name and location.

## Check your work

- **Cost Management > Budgets** lists `ai901-labs-budget`, and opening it shows three alert conditions at 50%, 80% and 100% of actual cost.
- **Resource groups** lists `rg-ai901-labs` in your chosen region.
- Cloud Shell showed Python 3.10 or later, and `az account show` showed your lab subscription.

## Clean up

Keep the budget and the empty resource group for the next labs: neither costs anything. Close the Cloud Shell pane when you finish; with the ephemeral option, no storage account was created, so there is nothing else to remove.
