# Lab: Set up your AI-103 lab environment with a Foundry project and keyless Python

**Goal:** prepare everything the course labs use: a budget alert, one resource group, a Microsoft Foundry project with a chat model and an embedding model, and a Python environment in Azure Cloud Shell that calls the model with Microsoft Entra ID instead of an API key.

**Where and cost:** your own Azure subscription, in the Azure portal, the Microsoft Foundry portal (https://ai.azure.com) and Azure Cloud Shell (Bash). About 25 minutes. The budget, the resource group and idle Global Standard deployments cost nothing; the test call costs a tiny fraction of a cent. The first time you open Cloud Shell it asks how to store files: choose to **mount a storage account** and let it create one (a few cents a month). Later labs reuse the scripts and the Python environment in your Cloud Shell home folder, and an ephemeral session (no storage account) loses them when it ends. Delete that storage account when you finish the course.

**Before you start:** sign in with an account that has **Owner** or **Contributor** on the subscription. Portal labels change from time to time: if a button has moved, look for the same words nearby.

## 1. Create a budget and the lab resource group

1. In the Azure portal (https://portal.azure.com), search for **Cost Management** and open it. Select **Budgets** > **Add**.
2. Check that the scope is your subscription. Enter:
   - Name: `ai103-labs-budget`
   - Reset period: **Monthly**
   - Amount: `15` (in your billing currency; pick what suits you)
3. Select **Next**. Add three alert conditions of type **Actual** at `50`, `80` and `100` percent, enter your email address under **Alert recipients**, and select **Create**.
4. Search for **Resource groups** > **Create**. Enter:
   - Resource group: `rg-ai103-labs`
   - Region: **East US 2** or **Sweden Central** (both are regions Foundry recommends for the Responses API and agents)
5. Select **Review + create** > **Create**.

CLI fallback for the resource group (run in Cloud Shell):

```bash
az group create --name rg-ai103-labs --location eastus2
```

Expect JSON with `"provisioningState": "Succeeded"`.

## 2. Create the Foundry project

1. Open https://ai.azure.com and sign in with the same account. If the classic portal opens, switch the **New Foundry** toggle in the top banner on.
2. Select **Create new** (or the project menu > **Create project**). Enter a project name such as `ai103-project`.
3. Expand **Advanced options** and set:
   - Foundry resource: a new, globally unique name such as `ai103-<your initials>-foundry`
   - Subscription: your subscription
   - Resource group: `rg-ai103-labs`
   - Region: the same region as the resource group
4. Select **Create** and wait a minute or two. If your permissions block the recommended extra resources, clear that option and try again.
5. On the project **Home** page, copy the **Project endpoint**. It looks like `https://ai103-xx-foundry.services.ai.azure.com/api/projects/ai103-project`. Keep it in a text file.

## 3. Deploy the two models

1. Select **Build** > **Models** > **Deploy a base model** (or open **Catalog** and search).
2. Search for `gpt-5.4-mini`, select it, and select **Deploy** with the default settings. If you see a quota error, pick any available gpt-5 or later chat model instead.
3. Repeat for `text-embedding-3-small`.
4. Note both deployment names (by default they match the model names). Wherever later labs say `gpt-5.4-mini` or `text-embedding-3-small`, use your own names.

## 4. Prepare Python in Cloud Shell

1. In the Azure portal, select the **Cloud Shell** icon in the top bar and choose **Bash**.
2. Create and activate a virtual environment, then install the packages:

   ```bash
   python3 -m venv ~/ai103
   source ~/ai103/bin/activate
   pip install "azure-ai-projects>=2.1" azure-identity openai
   ```

   Expect `Successfully installed` with the three packages and their dependencies. In a new Cloud Shell session later, run `source ~/ai103/bin/activate` again.
3. Export your values (replace the endpoint with yours):

   ```bash
   export PROJECT_ENDPOINT="https://ai103-xx-foundry.services.ai.azure.com/api/projects/ai103-project"
   export MODEL_DEPLOYMENT="gpt-5.4-mini"
   export EMBEDDING_DEPLOYMENT="text-embedding-3-small"
   ```

   Cloud Shell forgets variables when a session ends. Save the same three `export` lines at the end of the environment's activate script, so `source ~/ai103/bin/activate` restores them in every later lab (replace the endpoint with yours again):

   ```bash
   cat >> ~/ai103/bin/activate <<'ENV'
   export PROJECT_ENDPOINT="https://ai103-xx-foundry.services.ai.azure.com/api/projects/ai103-project"
   export MODEL_DEPLOYMENT="gpt-5.4-mini"
   export EMBEDDING_DEPLOYMENT="text-embedding-3-small"
   ENV
   ```

## 5. Call the model without a key

1. Create the script:

   ```bash
   cat > ready.py <<'PY'
   import os
   from azure.identity import DefaultAzureCredential
   from azure.ai.projects import AIProjectClient

   endpoint = os.environ["PROJECT_ENDPOINT"]
   deployment = os.environ["MODEL_DEPLOYMENT"]

   with DefaultAzureCredential() as credential, AIProjectClient(endpoint=endpoint, credential=credential) as project:
       client = project.get_openai_client()
       response = client.responses.create(model=deployment, input="Reply with the word ready")
       print(response.output_text)
       print("input tokens:", response.usage.input_tokens, "output tokens:", response.usage.output_tokens)
   PY
   ```

2. Run it with `python ready.py`. Expect a short reply containing `ready`, then a line with input and output token counts. The output count may be larger than the visible reply because a reasoning model also counts its thinking tokens.
3. If you get **401** or **403**, your account lacks a data role on the Foundry resource: in the Azure portal open the Foundry resource > **Access control (IAM)** > **Add role assignment**, choose **Foundry User**, assign it to yourself, wait a few minutes and run the script again.

Notice there is no API key anywhere: `DefaultAzureCredential` uses the identity Cloud Shell is already signed in with.

## Check your work

You're done when:

- the budget `ai103-labs-budget` shows three alerts (50%, 80%, 100%);
- the project shows both the chat and the embedding deployments;
- `ready.py` prints a reply containing `ready` with input and output token counts, and the script contains no API key.

## Clean up

Keep the resource group, the project and both deployments: every later lab uses them, and Global Standard deployments cost nothing while idle. Keep `ready.py` and the `~/ai103` virtual environment too. The final lab deletes the whole resource group.
