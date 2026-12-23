# Azure Monitor and Log Analytics for Azure DevOps and GitHub, and alerts for pipeline events

On Monday morning, three questions arrive. The security team asks who changed a production pipeline's permissions last month. Your manager asks whether lead time is improving. And a developer asks why nobody noticed that the main branch build had been red since Friday. All three answers come from the same idea: send the events from Azure DevOps and GitHub somewhere you can query, chart them, and alert on the ones that matter.

## Stream audit events

**Azure DevOps auditing** records changes such as permission updates, pipeline edits, policy changes and token events. Turn it on under **Organization settings > Policies** (the organization must be connected to Microsoft Entra ID), then view events under **Organization settings > Auditing**. Azure DevOps keeps them for a limited time (90 days), so for longer retention and queries create a **stream** under **Auditing > Streams**. Stream targets are:

- **Azure Monitor Logs**: a Log Analytics workspace, where events land in the `AzureDevOpsAuditing` table.
- **Splunk**.
- **Azure Event Grid**, to route events to other services.

**GitHub audit log streaming** is set at the **enterprise** level on GitHub Enterprise Cloud. Enterprise owners can stream to targets that include **Azure Event Hubs** and **Azure Blob Storage** (and other services such as Splunk and Datadog). From Event Hubs you can load the events into Log Analytics or Microsoft Sentinel; check the current documentation for the steps.

A first query in Log Analytics:

```kusto
AzureDevOpsAuditing
| where TimeGenerated > ago(30d)
| where Area == "Pipelines"
| summarize changes = count() by OperationName, ActorUPN
| order by changes desc
```

It lists who made which kind of pipeline change in the last 30 days, which answers the security team's question.

## Dashboards for flow

Flow metrics tell you how work moves:

- **Lead time**: from when an item is created to when it's done.
- **Cycle time**: from when work starts to when it's done.
- **Time to recovery**: how long it takes to restore service after a failure.

Where to build them:

- **Azure Boards Analytics**: the **Lead Time** and **Cycle Time** widgets on an Azure DevOps dashboard, plus Analytics views for Power BI.
- **Azure Monitor workbooks**: interactive reports over Log Analytics, combining audit data, deployment events and incident data. Time to recovery usually comes from incident and alert data, so a workbook is a natural place for it.
- **GitHub Projects insights**: charts you create and configure from a project's fields, such as items by status over time.

## GitHub insights

- **Repository Insights**: Pulse (recent pull requests and issues), Contributors, Traffic (views and clones; you need push access to see it), and more.
- **Projects insights**: current and historical charts you configure per project.
- **Actions usage metrics** and **Actions performance metrics**: organization-level views of minutes used, job run times, queue times and failure rates by workflow, job and runner type. Availability depends on your plan; check the current documentation.

## Alerts for Azure Pipelines

- **Notifications**: under **Project settings > Notifications**, subscribe a team or person to events such as a failed build or run.
- **Microsoft Teams**: the Azure Pipelines app for Microsoft Teams subscribes a channel to pipeline events, including failed runs and approvals waiting.
- **Service hooks**: send events such as **Run state changed** or **Run stage waiting for approval** to a webhook or another service.
- **Environment checks**: the **Query Azure Monitor alerts** check holds a deployment to an environment while matching alerts are active.

## Alerts for GitHub Actions

- **Notification settings**: each person can choose to be notified about workflow runs, for example only failed runs, by email or on the web.
- **Webhooks**: subscribe a repository or organization webhook to `workflow_run`, `workflow_job` or `check_run` events, and send them to a chat or incident tool that filters for failures on the default branch.

## Alerts on the deployed app

The pipeline is only half of it. On the running app, create **Azure Monitor alert rules**:

- **Metric alerts**: for example, failed requests or response time above a threshold.
- **Log search alerts**: a KQL query over Application Insights or Log Analytics, run on a schedule.

Each rule calls an **action group**: email, SMS, a webhook, a Logic App or Azure Function, or an ITSM connection that opens an incident. **Azure SRE Agent** can also pick up Azure Monitor alerts through its incident response plans and start an investigation.

## Worked example: the whole picture

1. Azure DevOps streams audit events to a Log Analytics workspace; GitHub streams its audit log to Azure Event Hubs, and from there into the same workspace.
2. An Azure Monitor workbook charts pipeline changes and deployments next to Application Insights failures.
3. Azure Pipelines failures go to a Teams channel through the Azure Pipelines app; GitHub `workflow_run` failures go to the same channel through a webhook.
4. An alert rule on the app's failure rate calls an action group that opens an incident.

## Try it

1. In your Azure DevOps organization, open **Organization settings > Auditing** and filter events for the last day.
2. Under **Project settings > Notifications**, add a subscription for failed builds in project az401-lab.
3. In your GitHub repository, open **Insights > Pulse** and **Insights > Traffic**.
4. Clean up: delete the notification subscription if you don't want the emails. Nothing else was created.

## Exam tips

- Azure DevOps audit streams go to Azure Monitor Logs, Splunk or Azure Event Grid.
- GitHub audit log streaming is an enterprise setting; targets include Azure Event Hubs and Azure Blob Storage.
- Lead time and cycle time come from Azure Boards Analytics widgets; workbooks combine sources.
- Service hooks, Teams subscriptions and `workflow_run` webhooks alert on pipeline events.
- Azure Monitor metric and log search alerts call action groups.

## Key terms

- **Audit stream**: a continuous export of audit events to another service.
- **Log Analytics workspace**: where Azure Monitor stores logs you query with KQL.
- **Workbook**: an interactive Azure Monitor report.
- **Service hook**: an Azure DevOps subscription that sends events to another service.
- **Action group**: the list of actions an Azure Monitor alert takes.
