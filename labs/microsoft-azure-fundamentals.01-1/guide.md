# Lab: Prepare your Azure account with a budget alert and a practice resource group

## Goal

Before you build anything, set up two safety nets: a monthly budget that emails you as spending grows, and one resource group, `rg-az900-labs`, that holds the practice resources from the labs that follow. When you finish, you know where your money is going and where your resources live.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal (portal.azure.com) in your browser.
- **Time:** about 15 minutes.
- **Cost:** nothing. Budgets and empty resource groups are free.

## Before you start

- An Azure subscription, for example a free account. Offers change, so check the Azure free account page for what is included today.
- An account that is **Owner** of the subscription. A work or school account may be limited by your organisation's policies; if a step is blocked, ask your administrator or use a personal free account.
- Choose one region near you (for example `Central India`, `West Europe` or `East US`) and use it in every lab. The steps call it `<your-region>`.

## Confirm your subscription

1. Sign in to the Azure portal at portal.azure.com.
2. In the search bar at the top, type `Subscriptions` and select **Subscriptions**.
3. Look at the list. You should see at least one subscription, for example **Azure subscription 1**, with the status **Active**.
4. Select it and look at **Overview**. Note the **Subscription ID** and, under **My role**, check that it says **Owner**. If you have several subscriptions, decide now which one you will use for every lab.

## Create a monthly budget with three alerts

5. In the search bar, type `Budgets` and select **Budgets** (it is part of **Cost Management**). You can also go to **Cost Management + Billing > Cost Management > Budgets**.
6. Check that **Scope** at the top shows your subscription. If not, select **Scope** and choose the subscription.
7. Select **+ Add**.
8. On the **Create budget** page, fill in:
   - **Name:** `budget-az900`
   - **Reset period:** **Monthly**
   - **Creation date** and **Expiration date:** leave the defaults
   - **Amount:** `10` (the amount is in your billing currency; pick a small number that you would notice, for example the equivalent of US$10)
9. Select **Next** to open **Set alerts**.
10. Under **Alert conditions**, add three rows:
    - **Type:** **Actual**, **% of budget:** `50`
    - **Type:** **Actual**, **% of budget:** `80`
    - **Type:** **Actual**, **% of budget:** `100`
11. Under **Alert recipients (email)**, type your own email address. Leave **Language preference** as it is.
12. Select **Create**. The budget appears in the list with the amount you chose.

Remember what a budget does: it **warns** you by email when actual cost passes each threshold. It does not stop or delete anything, so spending can still go past the amount. Cleaning up is what keeps costs down.

## Create the practice resource group

13. In the search bar, type `Resource groups` and select **Resource groups**.
14. Select **+ Create**.
15. On the **Basics** tab:
    - **Subscription:** the one you chose
    - **Resource group:** `rg-az900-labs`
    - **Region:** `<your-region>`
16. Select **Next: Tags** (or the **Tags** tab) and add one tag:
    - **Name:** `course`
    - **Value:** `az900`
17. Select **Review + create**. When it shows **Validation passed**, select **Create**.

If you prefer a command line, the same group can be created in Azure Cloud Shell (Bash) with one command:

```bash
az group create --name rg-az900-labs --location <your-region> --tags course=az900
```

The output is a short JSON block with `"provisioningState": "Succeeded"` and your tag under `"tags"`.

## Explore the resource group

18. Open **Resource groups** and select `rg-az900-labs`.
19. On **Overview**, see that the group is empty ("No resources to display") and note its **Location**.
20. In the left menu, select **Tags** and check that `course : az900` is listed.
21. Select **Access control (IAM)**. This is where you grant other people access to everything in the group. Select the **Role assignments** tab and see that your Owner access is listed as inherited from the subscription.
22. Under **Settings**, select **Locks**. The list is empty; you will add a lock in a later lab.

## Check your work

- **Budgets** lists `budget-az900`. Open it and select **Edit**: the **Set alerts** step shows three alert conditions at 50%, 80% and 100% of actual cost.
- **Resource groups** lists `rg-az900-labs`, and its **Tags** page shows `course` with the value `az900`.

## Clean up

Keep the budget and the empty resource group for the next labs: neither costs anything. The budget keeps watching your spending, and the later labs put their resources in `rg-az900-labs`.
