# Lab: Create a Microsoft Foundry project, deploy gpt-5.4-mini and chat in the playground

**Goal:** create the Foundry resource and project that every later lab uses, deploy a chat model, and see how the playground keeps (and clears) conversation history.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal (`ai.azure.com`) in your browser. About 25 minutes. The project and resource cost nothing on their own. The model deployment uses the default **Global Standard** type, which bills only for the tokens you send and receive; a few chat messages cost a tiny fraction of a US dollar, and an idle deployment costs nothing.

**Before you start:** continue in the subscription and the resource group `rg-ai901-labs` from the previous lab, and use the same region (for example **East US 2** or **Sweden Central**).

Portal labels change from time to time. If a button name differs slightly from the one here, look for the same option nearby.

## Step 1: Create a project and a Foundry resource

1. Go to `https://ai.azure.com` and sign in with your Azure account. Close any tips or quick start panes.
2. If the top banner shows a **New Foundry** toggle, make sure it is **on**: the labs use the new portal.
3. Start a new project (for example **Create new** or **Create a project** from the home page or the project picker).
4. Enter a **Project name**, for example `ai901-project`.
5. Expand **Advanced options** and set:
   - **Foundry resource:** a new, globally unique name, for example `ai901-<your initials>-res`
   - **Subscription:** your lab subscription
   - **Resource group:** `rg-ai901-labs`
   - **Region:** the region you chose for the labs
6. If creation fails because of permissions, clear the option to set up recommended resources and try again.
7. Select **Create** and wait a minute or two. The project's **Home** page opens.

## Step 2: Find the endpoints and the key

On the project **Home** page, find three values:

- **Project endpoint**, of the form `https://<resource>.services.ai.azure.com/api/projects/<project>`: the Foundry SDK uses this, with Microsoft Entra ID only.
- **Azure OpenAI endpoint**, of the form `https://<resource>.openai.azure.com/...`: the OpenAI SDK uses this.
- **API key**: a secret. Don't copy it into any file, chat or screenshot you share. You only need to know where it is.

Write down the project endpoint and the resource name; later labs ask for them.

## Step 3: Deploy gpt-5.4-mini

1. Open **Build**, then **Models** (or the **Discover** / **Catalog** page and its **Models** tab).
2. Select **Deploy a base model** (or browse the catalog), search for `gpt-5.4-mini` and select it.
3. Select **Deploy** and accept the default settings (deployment type **Global Standard**).
4. Note the **deployment name**. It is usually the model name; later labs call it your deployment name.
5. When the deployment finishes, the model playground opens.

If you get an error about quota, or quota still being set up, select **Browse more models**, then search for and deploy any available **gpt-5 or later** chat model, and use its deployment name from now on. Newer models appear in the catalog often, so a newer one is fine.

## Step 4: Chat in the playground

1. In the chat box, enter `Who was Ada Lovelace?` and send it. A short biography appears.
2. Enter `Tell me more about her work with Charles Babbage.` The model knows who "her" is, because the playground sends the earlier messages with each new one.
3. Select **New chat** (the button that clears the conversation).
4. Enter `What did she write about it?` Now the model has no history, so it asks who you mean or guesses. The history was cleared.

## Step 5: Find the parent Foundry resource

1. Open the project name menu at the top of the portal and select **View all resources** (or the project's details or settings page).
2. Note that the project belongs to a **parent** resource: the Foundry resource you named in Step 1.
3. In a new tab, open `https://portal.azure.com`, go to **Resource groups > rg-ai901-labs** and select the Foundry resource. Its overview shows its type and region.

### Command-line check (optional)

In Azure Cloud Shell, list what the lab group now contains and the deployments on your resource (replace the resource name with yours):

```bash
az resource list --resource-group rg-ai901-labs --query "[].{name:name, type:type, location:location}" --output table
az cognitiveservices account deployment list --resource-group rg-ai901-labs --name ai901-xyz-res --output table
```

The first table includes your Foundry resource with type `Microsoft.CognitiveServices/accounts` (and the project as a child resource). The second lists your `gpt-5.4-mini` deployment.

## Check your work

- The project shows a **gpt-5.4-mini** deployment (or the gpt-5 or later model you used instead).
- The playground answered "Who was Ada Lovelace?" and a follow-up that relied on the earlier context, and after **New chat** the context was gone.
- You can name the **project endpoint** and the **parent Foundry resource** in `rg-ai901-labs`.

## Clean up

Keep the project and the deployment: the next labs use them. A deployment with no traffic costs nothing on the default Global Standard type. If you stop the course here, delete the resource group `rg-ai901-labs` in the Azure portal (**Resource groups > rg-ai901-labs > Delete resource group**, then type the name to confirm).
