# Microsoft Foundry: resources, projects, the portal and Foundry Tools

Two teams in the same company want to build with AI on Azure. One is building a support chatbot, the other an invoice reader. Should they share one Azure resource or create two? Where do their models live, and where do their agents and files go? The answers come from how Microsoft Foundry is organised.

## What Microsoft Foundry is

**Microsoft Foundry** is Azure's platform for building AI applications and agents. It brings models, agents, tools, knowledge, guardrails and monitoring into one place, with one portal and one SDK. You may meet older names in tutorials: it was called **Azure AI Foundry**, and before that **Azure AI Studio**.

## The Foundry resource and its projects

Foundry has two levels, and exam questions often test the difference.

| | Foundry resource | Foundry project |
|---|---|---|
| What it is | The Azure resource that provides the platform | A workspace inside the resource |
| Holds | Model deployments, quota, security, networking | Agents, files and datasets, evaluations, connections |
| How many | Often one per team or application | Many inside one resource |

The Foundry resource is an ordinary Azure resource. It sits in a subscription and a resource group, and its resource type is still `Microsoft.CognitiveServices/accounts`, a reminder of its history. Model deployments, quotas and network settings belong to the resource. Projects inside it are where teams build: each project keeps its own agents, uploaded files, evaluations and connections.

A useful picture: the Foundry resource is the office building, with the power, the security desk and the network. Each project is a team's room inside it. Teams share the building's services but keep their own work separate.

## The Foundry portal

You work with Foundry in the portal at `ai.azure.com`. The new portal is organised into a few main areas:

- **Home**: your project's overview, including the **project endpoint**, the **Azure OpenAI endpoint** and an **API key**.
- **Discover** (the model **Catalog**): browse and compare models.
- **Build**: create **agents**, deploy **models**, open **services** (the Foundry Tools), add **tools**, connect **knowledge** and set **guardrails**.
- **Manage**: quota, cost, compliance and connectivity.

Portal labels change from time to time, so if a menu name differs slightly, look for the same idea nearby. Older hub-based projects open only in the **Foundry (classic)** portal; a toggle in the top banner switches between the classic and new experiences.

## Foundry Models

The model catalog holds thousands of models from Microsoft (the MAI models), OpenAI (the GPT models), Anthropic, Meta and others. Models fall into two groups: **sold directly by Azure**, hosted by Microsoft under Microsoft's product terms, and **from partners and the community**. You deploy a model into your Foundry resource before you call it.

## Foundry Tools

**Foundry Tools** are Azure's ready-made AI services, formerly called **Azure AI services** and, before that, **Cognitive Services**. Each solves one kind of task without you training a model:

- **Azure Speech**: speech to text, text to speech, speech translation and Voice Live.
- **Azure Language**: language detection, entity recognition and PII detection.
- **Translator**: text translation.
- **Azure Vision**: image analysis (now a legacy option, with multimodal models preferred).
- **Azure Content Understanding** and **Document Intelligence**: extracting fields from documents, images, audio and video.
- **Content Safety**: detecting harmful content; guardrails use its classifiers.
- **Foundry IQ**: the knowledge layer for grounding agents (Azure AI Search is now Foundry IQ).

## Foundry Agent Service

**Foundry Agent Service** lets you build, test and publish agents that combine a deployed model, instructions and tools, including the Foundry Tools above.

## Worked example: two teams, one resource

The company creates one Foundry resource, `octo-ai`, in resource group `rg-octo-ai`. It deploys one chat model there. Inside it, it creates two projects:

- `support-bot`: the support team's agent, its instructions and its knowledge files;
- `invoice-reader`: the finance team's extraction work and test documents.

Both projects can use the model deployment on the shared resource, and the quota is managed in one place. Each team sees its own agents and files, not the other team's. When the invoice project ends, the team deletes that project; the resource and the other project stay.

## Try it

1. Sign in to `ai.azure.com` with your Azure account.
2. If you already have a project, open its **Home** page and find the project endpoint and the Azure OpenAI endpoint. Don't copy keys into anything you share.
3. Open the **Discover** or **Catalog** area and filter the models by provider.
4. Open **Build** and look at the list of services: find Speech, Language and Content Understanding.

If you only browsed, there is nothing to clean up. If you created a project to explore, delete its resource group in the Azure portal when you finish.

## Exam tips

- Model deployments and quota belong to the **Foundry resource**; agents, files and evaluations belong to a **project**.
- One Foundry resource can hold many projects.
- "Azure AI services" in older questions means **Foundry Tools** today.
- Speech tasks map to **Azure Speech**, text tasks to **Azure Language**, document and media extraction to **Azure Content Understanding**.
- Microsoft Foundry was formerly Azure AI Foundry, and before that Azure AI Studio.

## Key terms

- **Microsoft Foundry:** Azure's platform for AI apps and agents.
- **Foundry resource:** the Azure resource that holds deployments, quota, security and networking.
- **Foundry project:** a workspace inside a Foundry resource for agents, files, evaluations and connections.
- **Foundry Tools:** ready-made AI services such as Azure Speech and Azure Language.
- **Foundry Agent Service:** the part of Foundry for building and publishing agents.
