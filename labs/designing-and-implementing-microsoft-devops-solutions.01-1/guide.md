# Lab: Set up your practice organization, repository and Azure budget

## Goal

Create the three places you'll practise in: an Azure DevOps project, a GitHub repository and an Azure resource group protected by a budget alert.

## Where and cost

- Your own Azure subscription, Azure DevOps organization and GitHub account, all in the browser. Azure Cloud Shell is an optional fallback.
- About 20 minutes.
- Nothing here costs money on its own. A budget only sends alerts; it never stops resources, so you still need to clean up what you create in later labs.

## Before you start

- A Microsoft account or work account that can sign in to Azure and Azure DevOps.
- An Azure subscription where you can create resource groups and budgets (Owner or Contributor plus Cost Management Contributor).
- A GitHub account.

## Create the Azure DevOps organization and project

1. Go to `https://dev.azure.com` and sign in.
2. If you don't have an organization yet, select **New organization**, accept the terms, enter a name such as `my-org-az401` (it must be unique), pick a region near you and select your Azure subscription for billing (a new organization needs one; the free tier costs nothing). Select **Continue**.
3. On the **Create a project to get started** page, enter:
   - **Project name:** `az401-lab`
   - **Visibility:** **Private**
4. Expand **Advanced** and set:
   - **Version control:** **Git**
   - **Work item process:** **Agile**
5. Select **Create project**. The project summary page opens.

## Check what is free

1. Select **Organization settings** (bottom left) > **Billing** and note the number of free **Basic** users.
2. Select **Organization settings** > **Parallel jobs** and note the parallel jobs listed for **Microsoft-hosted** and **Self-hosted**.
3. If Microsoft-hosted parallel jobs show **0**, set up billing: select **Organization settings** > **Billing** > **Set up billing** and pick your Azure subscription. The free Microsoft-hosted job (60 minutes a run, 1,800 minutes a month, private projects) then applies automatically. You pay nothing unless you buy more users or parallel jobs.
4. If you can't link a subscription, you can still run pipelines on a self-hosted agent (one self-hosted parallel job is free). Later labs say when you need hosted agents.

## Create the GitHub repository

1. Go to `https://github.com/new`.
2. Fill in:
   - **Repository name:** `az401-app`
   - **Visibility:** **Public**
   - **Add a README file:** on
   - **Add .gitignore:** **Node**
3. Select **Create repository**.

Fallback with the GitHub CLI (in Cloud Shell or your terminal, after `gh auth login`):

```bash
gh repo create az401-app --public --add-readme --gitignore Node
```

The command prints the new repository's URL.

## Create a budget and a resource group in Azure

1. Sign in to the Azure portal at `https://portal.azure.com`.
2. Search for **Budgets** and open **Cost Management | Budgets**. Check that the scope at the top is your subscription.
3. Select **+ Add** and enter:
   - **Name:** `budget-az401-labs`
   - **Reset period:** **Monthly**
   - **Amount:** a small amount in your billing currency that you are comfortable with
4. Select **Next**. Under **Alert conditions**, add three rows of type **Actual** at **50**, **80** and **100** percent.
5. Under **Alert recipients (email)**, enter your own email address. Select **Create**.
6. Search for **Resource groups** and select **+ Create**:
   - **Subscription:** your subscription
   - **Resource group:** `rg-az401-labs`
   - **Region:** a region near you
7. Select **Review + create**, then **Create**.

Fallback for the resource group with the Azure CLI in Cloud Shell (replace the region with one near you):

```bash
az group create --name rg-az401-labs --location centralindia
```

The output shows `"provisioningState": "Succeeded"`.

## Check your work

- In Azure DevOps, the project `az401-lab` appears on your organization's home page.
- On GitHub, `https://github.com/<your-account>/az401-app` shows the README and a `.gitignore` file.
- In the Azure portal, **Cost Management | Budgets** lists `budget-az401-labs`, and **Resource groups** lists `rg-az401-labs`.

## Clean up

Keep everything: later labs use the project, the repository and the resource group. None of it costs money on its own. If you stop working through the labs, delete the resource group `rg-az401-labs`, the Azure DevOps organization (Organization settings > Overview > Delete) and the `az401-app` repository (Settings > Danger Zone > Delete this repository).
