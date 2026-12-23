# Azure Copilot Observability Agent: investigations and Azure Monitor issues

A latency alert fires on an AKS-hosted API. The metrics chart shows the spike, but is the cause a node running out of memory, a slow dependency, or a platform event in the region? Answering that by hand means jumping between Application Insights, Container insights, Log Analytics and the activity log. The Azure Copilot Observability Agent does that correlation for you, and keeps the result as a record your team can work from.

## What it is

The **Azure Copilot Observability Agent** is an AI agent built into Azure Monitor. It does two main things:

- **Chat with your data**: ask questions in plain language about the logs and metrics of the resource you launched it from.
- **Deep investigations**: correlate application, infrastructure and platform signals into a report with likely causes, evidence and next steps. It works best for **AKS**, **Application Insights** and **virtual machines**.

The core agent is generally available. **Azure Monitor issues**, **autonomous operations** and the Observability Agent resource are still in **preview**, so check the current documentation before you rely on them.

## Starting an investigation

You can start one from several places:

- **Investigate** on a fired alert's page (or from the alert email)
- The **Observability Agent** button in the Application Insights or Logs toolbar
- Agent chat, by asking it to investigate a problem

The result lists:

| Section | Example |
|---|---|
| **Likely causes** | Memory pressure on one node pool |
| **Evidence** | An anomalous metric, a related change, log lines that match the time window |
| **Next steps** | Check the deployment that changed memory limits; scale the node pool |

Chat context is temporary. To keep an investigation, you save it as an issue.

## Azure Monitor issues

An **Azure Monitor issue** is the saved record of an investigation. It holds a title, **severity**, **state**, background, the investigations, and the related **alerts** and **resources**.

- Issues are stored in an **Azure Monitor workspace**. You can set a default workspace per subscription, and view issues across workspaces in Azure Monitor.
- Creating or saving an issue needs **Issue Contributor**, **Monitoring Contributor** or **Contributor** on that workspace. Access to issues follows the workspace's Azure RBAC.
- **Action groups** on the workspace send issue notifications: email, SMS, webhooks, Logic Apps, Azure Functions, or a secure webhook to ServiceNow. A Logic App can create an Azure DevOps or Jira work item.

## Setting it up

| Feature | What you need |
|---|---|
| **Chat and investigations** | Nothing to deploy. Users need **Azure Copilot** access, which tenant administrators control |
| **Autonomous operations** (preview) | An **Observability Agent resource** with a managed identity, target resources, and custom instructions |

Autonomous operations run in the background: the agent correlates alerts into issues and can run a deep investigation automatically on the issues it creates. You create the resource in the portal or with ARM or Bicep, choose a system-assigned or user-assigned managed identity, pick the Application Insights resources it watches, and write custom instructions (for example, which alerts matter most). Check the documentation for supported regions and limits.

## It never remediates

The Observability Agent informs people; it doesn't change anything. It doesn't restart resources, change configuration or resolve issues. Someone reads the issue and decides what to do.

**Billing** is in **Azure Agent Credits**, charged to the subscription of the monitored resource. Chat and deep investigations are billable. This is a different unit from the **Azure Agent Units** used by Azure SRE Agent. Check the current pricing page for prices.

## Observability Agent or Azure SRE Agent

| | Azure Copilot Observability Agent | Azure SRE Agent |
|---|---|---|
| Role | Investigator that informs people | Operations agent that can act |
| Changes resources | Never | Yes, within permissions and run mode |
| Result | Investigation and Azure Monitor issue | Incident thread, approved actions, issues in GitHub or Azure DevOps |
| Billing | Azure Agent Credits | Azure Agent Units |
| Set-up | Azure Copilot access; a resource only for autonomous operations | An agent resource with managed resource groups |

A team can use both: the Observability Agent for analysis across Azure Monitor, and Azure SRE Agent where approved actions are wanted.

## Worked example

1. A latency alert fires on the `octo-app` API running in AKS. On the alert page, you select **Investigate**.
2. The findings show an anomalous memory metric on one node pool, a deployment twenty minutes earlier that raised a container's memory request, and out-of-memory log lines in the same window.
3. Next steps: review the deployment's resource requests and scale the node pool.
4. You save it as an issue with severity 2 in the team's Azure Monitor workspace. An action group posts it to the on-call channel and a Logic App opens a work item in Azure Boards.
5. An engineer fixes the memory request through a pull request; then the issue is closed by a person, not the agent.

## Try it

You need an Azure subscription with Application Insights receiving data, and Azure Copilot access. Investigations are billable.

1. Open the Application Insights resource and select the **Observability Agent** button, then ask: "Were there any failures in the last 24 hours?"
2. Open a fired alert and select **Investigate**. Read the likely causes and evidence.
3. If issues are available to you, save the investigation as an issue and note the workspace it lands in.
4. Clean up: close the issue. Nothing else was created.

## Exam tips

- Investigations are saved as Azure Monitor issues in an Azure Monitor workspace.
- Creating an issue needs Issue Contributor, Monitoring Contributor or Contributor on that workspace.
- Chat and investigations need only Azure Copilot access; autonomous operations need an Observability Agent resource with a managed identity.
- It never remediates. If a question needs an agent that acts, the answer is Azure SRE Agent.
- Azure Agent Credits (Observability Agent) are not Azure Agent Units (Azure SRE Agent).

## Key terms

- **Deep investigation**: a correlated analysis with likely causes, evidence and next steps.
- **Azure Monitor issue**: the saved record of an investigation.
- **Azure Monitor workspace**: where issues are stored and secured.
- **Autonomous operations**: background alert correlation and automatic investigation (preview).
