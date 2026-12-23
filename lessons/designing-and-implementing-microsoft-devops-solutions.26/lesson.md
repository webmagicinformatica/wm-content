# Azure SRE Agent: what it is and how to deploy and configure it

It is two in the morning and an alert fires on the octo-app production API. Someone has to read the metrics, search the logs, check today's deployments and decide whether to restart, scale out or roll back. Azure SRE Agent does that first pass for you, within the permissions and approval rules you give it.

## What it is

Azure SRE Agent has been generally available since March 2026. Each agent is an Azure resource (type `Microsoft.App/agents`) that connects to:

- **Azure resources** in the resource groups you assign to it
- **Monitoring and incident tools**: Azure Monitor alerts, or an incident platform such as PagerDuty or ServiceNow
- **Code repositories**: GitHub and Azure DevOps, for code search, issues and work items

When an incident arrives, it gathers signals, works out a likely cause, and proposes or carries out a mitigation. You can also chat with it and give it scheduled tasks.

## Before you create one

- **Permission to assign roles** (`Microsoft.Authorization/roleAssignments/write`), from **User Access Administrator** or **Role Based Access Control Administrator**. The agent assigns roles to its own identity at creation.
- The **Microsoft.App** resource provider registered on the subscription.

```bash
az provider register --namespace Microsoft.App
az provider show --namespace Microsoft.App --query registrationState
```

## Creating the agent

In the Azure portal, open Azure SRE Agent and select **Create**:

1. Choose the **subscription** and a **new resource group** for the agent itself.
2. Enter an **agent name** and pick a **region** from the list the portal offers. Only some regions host the agent, but it can manage resources in any region.
3. **Choose resource groups**: these are the *managed resource groups* the agent watches.
4. Choose the **permission level** (below), then review and create.

You can change the managed resource groups later under **Settings > Managed resource groups**. Removing one removes only the agent's access, not the resource group. Bicep and the Azure CLI can deploy agents too; check the current documentation.

## The agent's identity and permissions

Each agent gets its own **user-assigned managed identity**. On every managed resource group it always receives **Reader**, **Log Analytics Reader** and **Monitoring Reader**, plus **Monitoring Contributor** at subscription scope so it can acknowledge and close alerts. On top of that, you choose a permission level:

| Permission level | What it adds | Effect |
|---|---|---|
| **Reader** | Reader roles for the resource types it finds | It asks for elevation when it must change something |
| **Privileged** | Contributor-type roles, such as Container App Contributor | It can make changes itself, subject to the run mode |

When the identity lacks a permission, the agent asks for it through the Microsoft Entra **on-behalf-of** flow. An **SRE Agent Administrator** signed in with a work or school account authorizes that one action, and the permission isn't kept afterwards. An agent with no managed resource groups has no access at all.

## User roles on the agent

Access to the agent itself uses Azure RBAC on the agent resource, with four built-in roles:

| Role | Can |
|---|---|
| **SRE Agent Reader** | View threads, incidents and settings |
| **SRE Agent Standard User** | Chat, run diagnostics, request actions, create scheduled tasks, upload knowledge |
| **SRE Agent Author** | Build custom agents and incident response plans; can't chat or approve |
| **SRE Agent Administrator** | Approve actions, manage connectors, delete the agent |

Only an Administrator approves actions, and whoever creates the agent becomes an Administrator. Owner or Contributor on the subscription doesn't replace these roles: they manage the resource, not the agent's data actions.

## Integrations and customisation

- **Incidents**: Azure Monitor alerts are connected by default. Or connect **one** incident platform at a time, such as **PagerDuty** or **ServiceNow**; disconnect it before switching.
- **Code**: connect **GitHub** (OAuth, a personal access token or your own GitHub App) or **Azure DevOps**, so the agent can search code, link errors to source, and create issues or work items.
- **Customise**: custom instructions, a **knowledge base** of runbooks, **skills**, MCP servers and **scheduled tasks**.
- **Run mode**: the agent-level default (Settings > Basics) is Review; each incident response plan and scheduled task sets its own.

## Billing in Azure Agent Units

The agent is billed in **Azure Agent Units (AAU)**, in two flows:

- **Always-on flow**: a fixed charge per agent-hour, from creation until the agent is **deleted**. Stopping the agent doesn't stop it.
- **Active flow**: usage measured in tokens, which depends on the model and how much work the agent does.

Set a **monthly active-flow limit** in the agent's consumption settings. When it's reached, chat and actions stop until the next month. Time spent waiting for an approval isn't billed. Check the current pricing page for the price of an AAU.

## Worked example: an agent for octo-app

The octo-app team creates `sre-octo-app` in its own resource group, `rg-sre-agent`, with two managed resource groups: `rg-octo-app-prod` and `rg-octo-app-staging`. They choose the **Reader** level, keep Azure Monitor alerts as the incident source, and connect the `my-org/octo-app` GitHub repository. The platform lead is an Administrator, the on-call group are Standard Users, and the service owner is a Reader. They set a monthly active-flow limit.

```bash
az role assignment create \
  --assignee "<on-call-group-object-id>" \
  --role "SRE Agent Standard User" \
  --scope "/subscriptions/<subscription-id>/resourceGroups/rg-sre-agent/providers/Microsoft.App/agents/sre-octo-app"
```

## Try it

An agent starts its always-on charge when you create it, so use a subscription where that cost is approved.

1. Register the Microsoft.App provider with the commands above.
2. In the portal, create an agent in a new resource group, with one test resource group as its managed resource group and the Reader level.
3. In the agent's chat, ask which resources it can see.
4. Clean up: delete the agent and its resource group. Deleting is what stops the always-on charge.

## Exam tips

- Creating an agent needs role-assignment rights and the Microsoft.App provider.
- Reader or Privileged level; missing permissions go through on-behalf-of approval by an SRE Agent Administrator and aren't kept.
- Four roles: Reader, Standard User, Author, Administrator. Only Administrators approve; Authors can't chat.
- Always-on AAU billing runs until deletion; active flow is token-based, with a monthly limit.

## Key terms

- **Managed resource group**: a resource group the agent watches and gets roles on.
- **On-behalf-of flow**: a one-time elevation an SRE Agent Administrator authorizes.
- **Azure Agent Unit (AAU)**: the billing unit for Azure SRE Agent.
