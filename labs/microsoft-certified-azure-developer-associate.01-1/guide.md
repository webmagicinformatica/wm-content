# Lab: Prepare your lab subscription and call Azure from Python

**Goal:** set up a safe lab subscription with a budget alert, a resource group for every lab that follows, and a Python environment in Azure Cloud Shell that calls Azure with `DefaultAzureCredential`.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash) in your browser. About 15 minutes. A budget and an empty resource group cost nothing. Cloud Shell may ask to create a small storage account for your files (a few cents a month), or you can choose an ephemeral session.

**Before you start:**

- Use a personal, free or sandbox subscription that you own. Never use a production or company subscription for labs.
- You need the Owner role on the subscription (you have it on a subscription you created yourself).

## 1. Create a budget with alerts

1. In the Azure portal, search for **Cost Management** and open it.
2. Select **Budgets > Add**. Check that the scope is your lab subscription.
3. Name: `lab-budget`. Reset period: **Monthly**. Amount: a small figure, for example `10` (in your billing currency).
4. Select **Next**. Add three alert conditions of type **Actual**: `50`, `80` and `100` percent of the budget.
5. Under **Alert recipients (email)** enter your own email address, then select **Create**.

A budget only sends emails. It never stops or deletes anything, so you still clean up after every lab.

## 2. Open Cloud Shell

1. Select the **Cloud Shell** icon (`>_`) in the portal's top bar and choose **Bash**.
2. If asked about storage, either let it create a storage account or choose **No storage account required** for an ephemeral session (files are lost when the session ends).
3. Check your tools and subscription:

```bash
python3 --version
az account show --output table
```

You should see Python 3.x and one row with your subscription's name and `IsDefault` set to `True`. If you have several subscriptions, select the lab one with `az account set --subscription "<name or id>"`.

## 3. Create the lab resource group

```bash
az group create --name rg-ai200-labs --location eastus
az group list --output table
```

The first command prints JSON with `"provisioningState": "Succeeded"`; the list shows `rg-ai200-labs` in `eastus`.

## 4. Create a Python virtual environment

```bash
python3 -m venv ~/ai200
source ~/ai200/bin/activate
pip install --quiet azure-identity azure-mgmt-resource
```

Your prompt now starts with `(ai200)`. Each time you open a new Cloud Shell session, run `source ~/ai200/bin/activate` again (with an ephemeral session, repeat this whole step).

## 5. Call Azure from Python

Create the script:

```bash
cat > list_groups.py <<'PY'
import os
import subprocess
from azure.identity import DefaultAzureCredential
from azure.mgmt.resource.resources import ResourceManagementClient

subscription_id = os.environ.get("AZURE_SUBSCRIPTION_ID") or subprocess.check_output(
    ["az", "account", "show", "--query", "id", "-o", "tsv"], text=True).strip()

credential = DefaultAzureCredential()
client = ResourceManagementClient(credential, subscription_id)

for group in client.resource_groups.list():
    print(group.name, group.location)
PY
python list_groups.py
```

`DefaultAzureCredential` tries several credentials in order. In Cloud Shell it finds the managed identity that Cloud Shell provides for your signed-in account (or your Azure CLI sign-in), so the script needs no key or password. The same code would use a managed identity when it runs in Azure.

The output lists your resource groups, one per line, including `rg-ai200-labs eastus`.

## Check your work

- **Cost Management > Budgets** shows `lab-budget` with three alert conditions.
- `python list_groups.py` prints `rg-ai200-labs` among your resource groups.

## Clean up

Keep the budget, the virtual environment and the empty resource group `rg-ai200-labs`: the next labs use them, and an empty resource group costs nothing. When you finish all the labs, delete the group with `az group delete --name rg-ai200-labs --yes --no-wait`.
