# Lab: Prepare your lab subscription and Cloud Shell

**Goal:** get a safe place to practise: a budget that emails you before costs grow, Azure Cloud Shell ready in Bash, and a resource group named `rg-az104-labs` that the later labs use.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash) in your browser. About 15 minutes. Nothing in this lab costs money: budgets, resource groups and Cloud Shell sessions without storage are free.

**Before you start:**

- Use a personal, free or sandbox subscription that you own. Never practise in a production or company subscription.
- You need the **Owner** or **Contributor** role on the subscription to create budgets and resource groups. On a free account you are the Owner.

## 1. Create a budget with email alerts

1. Sign in to the Azure portal at `https://portal.azure.com`.
2. In the search bar at the top, type **Subscriptions** and open it. Select your subscription.
3. In the left menu, under **Cost Management**, choose **Budgets**, then **+ Add**.
4. On **Create budget**:
   - Name: `az104-lab-budget`
   - Reset period: **Monthly**
   - Creation date and expiration date: leave the defaults.
   - Amount: a small figure in your billing currency, for example `10` if you are billed in US dollars.
5. Choose **Next**. Under **Alert conditions**, add three rows, each with Type **Actual**:
   - `50` % of budget
   - `80` % of budget
   - `100` % of budget
6. Under **Alert recipients (email)**, enter your own email address. Choose **Create**.

The budget appears in the list with your amount and a current cost close to zero. A budget only **sends emails**; it never stops resources. That is why every lab ends with a clean-up section.

## 2. Open Cloud Shell in Bash

1. Select the **Cloud Shell** icon (`>_`) in the portal's top bar.
2. If this is your first time, choose **Bash**.
3. When asked about storage, choose **No storage account required** for ephemeral sessions, select your subscription, and choose **Apply**. (If you prefer files to survive between sessions, let it create a storage account instead; that storage costs a few cents a month.)
4. Wait for the `$` prompt. Cloud Shell is already signed in as you, and the Azure CLI and AzCopy are installed.

## 3. Check your subscription and some regions

Run:

```bash
az account show --output table
```

You see one row with your subscription's name, its state `Enabled` and `IsDefault` set to `True`. (Table output hides ID fields; run `az account show --query id -o tsv` to see the subscription ID.) If you have several subscriptions, pick the lab one with `az account set --subscription "<name or id>"`.

List some physical region names:

```bash
az account list-locations \
  --query "[?metadata.regionType=='Physical'].name" --output tsv | head
```

You see ten short names such as `eastus` or `westeurope`. These are the values you pass to `--location`.

## 4. Create the lab resource group

```bash
az group create --name rg-az104-labs --location eastus
az group list --output table
```

The first command prints JSON with `"provisioningState": "Succeeded"`. The table lists `rg-az104-labs` with location `eastus`. If your organisation or free offer limits regions, use a region that works for you, and use the same one in every later lab.

## 5. See which zones offer small VM sizes

```bash
az vm list-skus --location eastus --size Standard_B \
  --query "[].{name:name, zones:join(', ', locationInfo[0].zones || `[]`)}" --output table | head
```

You see B-series sizes and, for each, the availability zones (such as `1`, `2`, `3`) where it is offered in your subscription. An empty zones column means that size has no zonal deployment for you in that region. The command can take half a minute.

## Check your work

- **Cost Management > Budgets** shows `az104-lab-budget` with three alert conditions at 50, 80 and 100 percent.
- `az account show --output table` prints your subscription.
- `az group list --output table` lists `rg-az104-labs` in East US (or the region you chose).

## Clean up

Keep the budget and the empty resource group: the next labs use `rg-az104-labs`, and an empty resource group costs nothing. Close Cloud Shell when you are done; an idle session ends by itself after a while.
