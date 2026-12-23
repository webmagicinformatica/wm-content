# Lab: Clean up every lab resource and check your Azure costs

**Goal:** remove everything the labs created, confirm that no Foundry resources remain in your subscription, and see what the hands-on practice cost you, by service.

**Where and cost:** your own Azure subscription, in the Azure portal (https://portal.azure.com) and the Microsoft Foundry portal (https://ai.azure.com) in your browser. About 10 minutes. Deleting resources is free, and after this lab the labs stop costing anything.

**Before you start:** sign in with the account and subscription you used for the labs. Deleting a resource group can't be undone, so check that `rg-ai901-labs` holds nothing you want to keep. Portal labels change from time to time: if a button has moved, look for the same words nearby.

## 1. Note what is still in your Foundry project

1. Open https://ai.azure.com and your project.
2. Select **Build** > **Models**. Note every deployment, for example `gpt-5.4-mini` and any image model you didn't delete.
3. Select **Build** > **Agents**. Note any agents, such as `computing-historian` or `speech-agent`.
4. Select **Build** > **Knowledge**. Note any knowledge bases and the Foundry IQ (Azure AI Search) resource they use, if you created one. Open its details and note its **resource group**.
5. If a voice session or playground chat is still open, end it.

You don't need to delete these one by one: deleting the resource group removes them all. The list tells you what to look for in the next steps.

## 2. Delete the lab resource groups

1. Open https://portal.azure.com and search for **Resource groups**.
2. Select `rg-ai901-labs`. Look at the **Overview** list: you should see the Foundry resource and anything else the labs created.
3. Select **Delete resource group**. Type `rg-ai901-labs` in the confirmation box and select **Delete**. If the dialog offers to force-delete virtual machines and scale sets, leave it as it is; the labs created none.
4. If you created a search resource for Foundry IQ in a different resource group, open that group and delete it the same way, typing its name to confirm.
5. Open the **Notifications** (bell icon) and wait for **Deleted resource group**. This can take a few minutes.

**CLI fallback** (Cloud Shell, Bash):

```bash
az group delete --name rg-ai901-labs --yes
az group list --query "[].name" -o table
```

The first command returns when the deletion finishes, with no output. The second lists your remaining resource groups; `rg-ai901-labs` should not be there.

## 3. Check that no Foundry resources remain

1. In the Azure portal, search for **Foundry** and open the list of Foundry resources (in some views it's listed as Azure AI services). It should be empty, or show only resources you created outside the labs.
2. A deleted Foundry resource is kept as **soft-deleted** for a while, so its name stays reserved. On the same list page, select **Manage deleted resources**, choose your subscription, select the lab resource and select **Purge** if you want to reuse its name or remove it completely.

**CLI fallback:**

```bash
az resource list --resource-type Microsoft.CognitiveServices/accounts -o table
az cognitiveservices account list-deleted -o table
az cognitiveservices account purge --name <resource-name> --resource-group rg-ai901-labs --location <region>
```

The first command should print nothing (or only resources outside the labs). The second lists soft-deleted resources with their names and locations; use those values in the third command to purge one. The purge returns with no output.

## 4. See what the labs cost

1. Search for **Cost Management** and open it. Select **Cost analysis**.
2. Check that the **Scope** is the subscription you used.
3. Set the date range to **Last 30 days** (or a custom range that covers all your labs).
4. In **Group by**, select **Service name**. The chart and table show what each service cost, for example Foundry Tools, Azure OpenAI model usage and any search resource.
5. Note the total. Cost data can take some hours to appear, so the last day of usage may not show yet; check again tomorrow.

## 5. Keep or adjust your budget alert

1. In **Cost Management**, select **Budgets** and open `ai901-labs-budget`.
2. Decide what you want:
   - **Keep it** if you'll keep practising: it costs nothing and emails you at 50%, 80% and 100% of the amount.
   - **Edit** the amount or the alert recipients if your plans have changed.
   - **Delete** it if you no longer use this subscription for practice.

## Check your work

You're done when:

- `rg-ai901-labs` (and any separate Foundry IQ search resource group) no longer appears in **Resource groups**;
- the Foundry resource list is empty of lab resources, and soft-deleted ones are purged if you wanted their names back;
- **Cost analysis** for the last 30 days shows what the labs cost by service;
- your budget alert is kept, adjusted or deleted, as you chose.

## Clean up

This lab is the clean-up. A deleted Foundry resource may be kept as soft-deleted for a while; purge it from the Azure portal (step 3) if you want to reuse its name. Nothing else remains to delete.
