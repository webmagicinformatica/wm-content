# Your Azure subscription for the labs: free account, budget alert, region and clean-up

You finish a lab late in the evening, close the browser and forget about it. A few weeks later a bill arrives for something you had stopped thinking about. Cloud labs are cheap when you clean up and surprisingly expensive when you don't. A few habits, set up once, keep your practice safe: the right subscription, a budget alert, one resource group per lab, one region, and Azure Cloud Shell for code.

## Which subscription to use

You need an Azure subscription where you can create resources. Two common choices:

- **Azure free account:** new accounts get some free credit and a set of free services. What is included changes over time, so check the Azure free account page.
- **Pay-as-you-go:** you pay for what you use. If your free credit has run out, this is the usual choice.

Most labs here cost a few cents if you clean up afterwards. Model deployments on the default Global Standard type bill per token, so an idle deployment costs nothing, but some resources bill for every hour they exist. The lab instructions say which.

Sign in with an account that has **Owner** or **Contributor** on the subscription. If a lab says you lack permission to use a Foundry project, ask the subscription owner to give you the **Foundry User** role on the Foundry resource.

## Budgets and alerts

In the Azure portal, **Cost Management > Budgets** lets you create a budget for a subscription or a resource group. A sensible lab budget:

- a **monthly** budget of a small amount, for example US$10;
- **email alerts** at 50%, 80% and 100% of **actual** cost.

Here is the part people miss: **a budget alert is not a spending cap.** When the alert fires, Azure sends an email. Your resources keep running and keep billing. Think of it as a smoke alarm, not a sprinkler: it tells you about the fire, and you still have to put it out. Cost data also isn't real-time, so an alert can arrive some hours after the spending happened.

## Resource groups as the unit of clean-up

A resource group is a container for related Azure resources. Put everything a lab creates into one group, and clean-up becomes a single action: **Delete resource group**, then type the group's name to confirm. Everything inside is deleted with it.

For these labs, use one group named `rg-ai901-labs`. The Foundry resource, its project and its model deployments all go there. Labs that need something extra say so, and the final lab deletes the whole group.

## Regions

A region is the Azure datacentre location where a resource lives. For AI work, the region matters more than usual:

- **Model availability** differs by region. A model in the catalog may not be deployable everywhere.
- **Quota**, the amount of model capacity you can use, is set per region and per subscription.
- Some features, such as the Responses API, are supported only in certain regions.

Pick one of the regions Microsoft Foundry recommends for the Responses API, for example **East US 2** or **Sweden Central**, and use it for every lab. Mixing regions leads to confusing "model not found" and quota errors. If a deployment fails because of quota, try another available gpt-5 or later model, or check the region list in the documentation.

## Azure Cloud Shell

Azure Cloud Shell is a terminal in your browser, opened from the **>_** icon in the Azure portal's top bar. Choose **Bash**. It already has Python and the Azure CLI, and the CLI is signed in as you, so Python code that uses `DefaultAzureCredential` can authenticate without extra set-up. The code labs run there, in a Python virtual environment.

The first time you open it, Cloud Shell may offer to create a storage account. Choose the option to continue without storage (an ephemeral session). You lose files when the session ends, but nothing is billed.

## Worked example: setting up for the labs

Asha has a new pay-as-you-go subscription. She:

1. creates a monthly budget of US$10 with alerts at 50%, 80% and 100% of actual cost;
2. creates the resource group `rg-ai901-labs` in Sweden Central;
3. opens Cloud Shell in Bash and checks her Python version and active subscription.

Step 2 can also be done from Cloud Shell:

```bash
az group create --name rg-ai901-labs --location swedencentral
python3 --version
az account show --query "{name:name, id:id}" --output table
```

The first command prints JSON with `"provisioningState": "Succeeded"`. The last shows the subscription name and id, so she knows the labs will run in the right place.

## Try it

1. In the Azure portal, open **Cost Management > Budgets** and look at the budgets on your subscription.
2. Open **Resource groups** and check which groups exist and in which regions.
3. Open Cloud Shell, choose Bash, and run `python3 --version` and `az account show`.
4. Nothing was created, so there is nothing to clean up. The lab that follows creates the budget and the resource group.

## Common mistakes

- Treating a budget alert as a limit. It only sends an email; you still stop or delete resources yourself.
- Scattering lab resources across several groups, then missing one during clean-up.
- Creating the Foundry resource in one region and trying to deploy a model that region doesn't offer.
- Working in the wrong subscription because the account has access to several. Check with `az account show`.
- Creating a Cloud Shell storage account you didn't need.

## Key terms

- **Subscription:** the billing boundary for Azure resources; everything you create belongs to one.
- **Budget:** a spending amount in Cost Management with alert thresholds.
- **Resource group:** a container for Azure resources that you manage and delete together.
- **Region:** the Azure location that hosts a resource; model availability and quota depend on it.
- **Quota:** the model capacity your subscription may use in a region.
- **Azure Cloud Shell:** a browser terminal with the Azure CLI and Python, signed in as you.
