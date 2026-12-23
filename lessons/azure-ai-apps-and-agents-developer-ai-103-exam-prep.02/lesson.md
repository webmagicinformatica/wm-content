# Your lab environment: a budget, a Foundry project, Cloud Shell and keyless sign-in

Picture a workshop. If you set it up once, label every drawer and keep everything on one bench, you can tidy it all away with one sweep at the end. Your Azure lab environment works the same way: one budget that warns you, one resource group that holds everything, one Microsoft Foundry project, and Python in Azure Cloud Shell that signs in without any keys.

## Why the setup matters

AI labs create real resources that can cost real money. Model availability and quota also differ by region, and calls fail with confusing errors when a role is missing. A careful setup avoids three common problems: a surprise bill, a model you can't deploy, and a 401 or 403 error on your first call.

## A budget with alerts

In the Azure portal, open **Cost Management** > **Budgets** and create a monthly budget for your subscription, with email alerts at, for example, 50%, 80% and 100%.

A budget **alert is not a spending cap**. Azure emails you when costs cross a threshold, but it does not stop or delete anything. You still have to act when the email arrives.

## One resource group for everything

Create one resource group, **rg-ai103-labs**, and put every lab resource in it. At the end you delete the group, and everything inside it goes too. In Cloud Shell:

```bash
az group create --name rg-ai103-labs --location eastus2
```

## One Foundry resource and project

In the **Microsoft Foundry** portal (ai.azure.com), create a project with a new Foundry resource in **rg-ai103-labs**. Choose a region Foundry recommends for the Responses API and agents, for example **East US 2** or **Sweden Central**. Model availability and quota are per region, so the region decides which models you can deploy and how much capacity you get.

On the project's **Home** page, copy the **project endpoint**. It looks like this:

```text
https://my-foundry-resource.services.ai.azure.com/api/projects/my-project
```

## Two model deployments

Global Standard deployments are billed per token, so an idle deployment costs nothing between labs.

Deploy two models with default settings:

| Deployment | What it is | Used for |
|---|---|---|
| `gpt-5.4-mini` | A reasoning chat model | Chat, RAG answers, agents |
| `text-embedding-3-small` | An embedding model | Turning text into vectors for search |

Your code calls the **deployment name**, not the model name, so note the names you choose. If a model has no quota in your region, use a newer model in the catalog or another recommended region.

## Roles

Two kinds of permission are involved:

- **Owner or Contributor** on the subscription (or resource group) lets you **create** resources.
- **Foundry User** on the Foundry resource lets you **call** models and agents with your Microsoft Entra ID identity.

Creating a resource does not always give you the data-plane role you need to call it. A **401 or 403** error on your first call usually means a missing role. Add it under the Foundry resource's **Access control (IAM)** > **Add role assignment**, then wait a few minutes and try again.

## Azure Cloud Shell and keyless sign-in

**Azure Cloud Shell** (Bash) runs in your browser with Python 3 and the Azure CLI already installed and signed in as you. That matters because `DefaultAzureCredential` from the `azure-identity` package tries several sign-in methods in turn, and one of them is the Azure CLI. It gets a Microsoft Entra ID token for you, so your code contains **no API keys**.

Create a virtual environment and install the packages:

```bash
python3 -m venv ~/ai103
source ~/ai103/bin/activate
pip install "azure-ai-projects>=2.1" azure-identity openai
```

## Environment variables, never keys in code

Put the endpoint and deployment names in environment variables, not in your scripts. A new Cloud Shell session doesn't keep them, so activate the virtual environment and export them again when you come back:

```bash
export PROJECT_ENDPOINT="https://my-foundry-resource.services.ai.azure.com/api/projects/my-project"
export MODEL_DEPLOYMENT="gpt-5.4-mini"
```

## A worked example: the five-line check

This script proves the whole chain works: the role, the endpoint, the deployment and keyless sign-in.

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
client = project.get_openai_client()

response = client.responses.create(model=os.environ["MODEL_DEPLOYMENT"], input="Reply with the word ready")
print(response.output_text)
print(response.usage)
```

If it fails, the error tells you which link broke: a 401 or 403 points to a role, and a "not found" error usually means a wrong deployment name. When it works, `AIProjectClient` has connected to your project with your Entra ID token. `get_openai_client()` returns an OpenAI client already pointed at the project. `responses.create` sends the prompt to your deployment, and `response.usage` shows the input and output token counts.

## Try it

1. Create a budget with alerts at 50%, 80% and 100% in Cost Management.
2. Create the resource group **rg-ai103-labs** in East US 2 or Sweden Central.
3. In the Foundry portal, create a project with a new Foundry resource in that group, and copy the project endpoint.
4. Deploy `gpt-5.4-mini` (or a newer model) and `text-embedding-3-small`.
5. In Cloud Shell, create the virtual environment, set the two environment variables and run the script. You should see "ready" and the token counts.
6. Keep everything for later labs: idle Global Standard deployments cost nothing. When you have finished all the labs, delete **rg-ai103-labs**.

## Exam tips

- Keyless access means **Microsoft Entra ID with a managed identity or `DefaultAzureCredential`**, plus a role such as Foundry User, not an API key in code.
- A **401 or 403** after a successful deployment usually points to a missing role assignment, not a wrong model.
- Model availability and **quota are per region**; region choice is a planning decision.
- Code calls the **deployment name**, which can differ from the model name.

## Key terms

- **Budget alert**: an email when spending crosses a threshold; it never stops spending.
- **Resource group**: a container for Azure resources that you can delete as one unit.
- **Project endpoint**: the URL your code uses to reach a Foundry project.
- **DefaultAzureCredential**: a credential that tries several sign-in methods and returns an Entra ID token.
- **Foundry User**: the role that lets an identity call models and agents in a Foundry resource.
