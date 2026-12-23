# Designing Azure infrastructure for AI apps and agents

A bike shop's support agent works well on a developer's laptop. Now it has to run for real: on a server, with no keys in the code, with conversations kept somewhere the shop controls, and with a way to see what went wrong at two in the morning. The model is only one box in that picture. This is about the other boxes, and how they fit together.

## The core: the Foundry resource and its projects

A **Foundry resource** is an Azure resource of type `Microsoft.CognitiveServices/accounts`. Inside it you create **projects**, usually one for each app or team.

Some things live at the **resource** level and are shared by every project in it:

- **model deployments and quota**;
- **networking**, such as private endpoints;
- **guardrails** applied to deployments.

Projects hold the work itself: agents, files, evaluations and connections. A common pattern is **one Foundry resource per environment or per team**, with a project for each app.

## Agent setups: basic or standard

Agents need somewhere to keep files, conversations and vector stores. You choose this when you set up the Agent Service:

| | Basic setup | Standard setup |
|---|---|---|
| Files and vector stores | Microsoft-managed storage | Your own **Azure Storage** and **Foundry IQ (Azure AI Search)** |
| Conversation state | Microsoft-managed | Your own **Azure Cosmos DB** |
| Choose it for | Quick start, prototypes | Data control, compliance and network isolation |

With standard setup, the data sits in resources in your subscription, so you control encryption, retention, networking and access.

## Where the app runs

Your application code calls the **project endpoint**. It can run on:

- **Azure Container Apps**: containers with scaling, a good default for APIs and agent front ends;
- **Azure App Service**: web apps and APIs without managing containers;
- **Azure Functions**: event-driven code, such as processing a new file in storage.

A **hosted agent** is different: your agent code runs in Foundry itself, as a container image that Foundry hosts and scales.

## Identity and secrets

- Give the app a **managed identity**: an identity in Microsoft Entra ID that Azure manages for you, with no password to store.
- Grant that identity the **Foundry User** role on the Foundry resource, or more specific roles on other services, such as **Search Index Data Reader** on the search service.
- In code, `DefaultAzureCredential` picks up the managed identity automatically, so the same code that ran in Cloud Shell runs in Azure with no changes.
- Put any secret that remains, such as a third-party API key, in **Azure Key Vault**, and let the managed identity read it.

## Observability

Connect **Application Insights** to the Foundry project. Traces from your app and agents then land in one place, where you can follow each request, see tool calls, and watch latency and token use.

## Environments and shared models

- Keep **dev, test and prod** apart, as separate projects or separate Foundry resources, so a test can't break production and quota is not shared by accident.
- When several apps share the same models, put **Azure API Management** in front as an **AI gateway**: one place for authentication, token limits and usage tracking across apps. Check the current documentation for the gateway policies available.

## A worked example: the reference picture

The bike shop's production design:

1. The support app runs on **Azure Container Apps** with a **managed identity**.
2. It calls a **Microsoft Foundry** resource with two projects: `support-prod` and `support-test`.
3. The agent uses **standard setup**: **Azure Storage** for files, **Foundry IQ** for vector stores and knowledge, **Azure Cosmos DB** for conversations.
4. A courier partner's API key sits in **Azure Key Vault**.
5. **Application Insights** is connected to both projects.

You can reuse this picture for most exam scenarios. When a question adds a requirement, such as "conversation data must stay in our subscription", find the box that changes: here, basic setup becomes standard setup.

## Try it

1. In the Azure portal, open your Foundry resource and note its resource type and region.
2. In the Microsoft Foundry portal, open your project's settings and find the connected resources and the Application Insights connection.
3. Sketch the reference picture for an app of your own, and mark which boxes change between basic and standard setup.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Conversation data must stay in our own subscription" or "network isolation" for agents points to **standard setup** with Azure Cosmos DB, Azure Storage and Foundry IQ.
- "No secrets in code" points to a **managed identity** plus a role such as **Foundry User**; Key Vault is for secrets that can't be removed.
- Model deployments, quota and networking are set at the **Foundry resource**, not the project.
- "Several apps share models with token limits and tracking" points to **Azure API Management** as an AI gateway.
- "Trace and monitor agents" points to **Application Insights** connected to the project.

## Key terms

- **Foundry resource**: the Azure resource that holds deployments, quota and networking, with projects inside.
- **Basic setup**: agent storage managed by Microsoft.
- **Standard setup**: agent storage in your own Azure Storage, Foundry IQ and Azure Cosmos DB.
- **Managed identity**: an Entra ID identity for an Azure resource, with no secret to manage.
- **AI gateway**: Azure API Management placed in front of AI models to control and track their use.
