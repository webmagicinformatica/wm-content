# Designing a monitoring solution: alerts, Application Insights, insights and workbooks

Logs in a workspace are the raw material. Monitoring turns them into action: someone is told when something breaks, the cause is easy to find, and the team can see the health of the whole workload at a glance. This lesson puts the Azure Monitor pieces together.

## Alerts

| Alert type | Fires on | Typical use |
|---|---|---|
| **Metric alert** | A metric crossing a threshold, near real time; can use dynamic thresholds | CPU, response time, queue length |
| **Log search alert** | The result of a KQL query, run on a schedule | Error patterns, missing heartbeats, complex conditions |
| **Activity log alert** | A control-plane event | Someone deletes a resource or changes a policy |
| **Service health alert** | A Microsoft service issue, planned maintenance or advisory | An outage in your regions and services |

**Action groups** say what happens when an alert fires: email, SMS, push or voice notifications, and automation through **webhooks**, **Logic Apps**, **Azure Functions**, **Automation runbooks** or an **ITSM** connection. One action group can be shared by many alert rules.

**Alert processing rules** act on fired alerts: they **suppress** notifications during a maintenance window, or add an action group to every alert in a scope, such as a subscription.

## Application Insights

**Application Insights** is the application performance monitoring feature of Azure Monitor. New resources are **workspace-based**, so app telemetry sits in Log Analytics with everything else. Instrument code with the **Azure Monitor OpenTelemetry Distro** (or autoinstrumentation for App Service and others). You get:

- **Requests, dependencies and exceptions**, with end-to-end transaction tracing.
- **Availability tests:** standard tests that call your endpoint from several regions.
- **Application map:** the components of a distributed app and the calls between them, with failure rates.
- **Live metrics**, smart detection and usage analysis.

## Insights experiences

Ready-made monitoring for common resources:

- **VM insights:** performance and dependency maps for VMs and Arc servers (through the Azure Monitor Agent).
- **Container insights** for AKS, with **Azure Monitor managed service for Prometheus** for metrics.
- **Network Watcher** and **Connection monitor:** reachability and latency between endpoints, including on premises.
- **Storage, Key Vault and database insights**.

## Visualisation

- **Azure Monitor workbooks:** interactive reports that mix queries, metrics, text and parameters. The usual choice for operational reports.
- **Azure dashboards:** pinned tiles for a quick shared view.
- **Azure Managed Grafana:** for teams who already use Grafana, or who need dashboards across Azure Monitor, Prometheus and other sources.

## Health and advice

- **Azure Service Health:** incidents, planned maintenance and health advisories for the services and regions you use. Create service health alerts.
- **Resource Health:** whether one particular resource is available, and if not, whether the cause is on Microsoft's side.
- **Azure Advisor:** recommendations for reliability, security, performance, cost and operational excellence.

## Worked example

An online booking app runs on App Service with Azure SQL Database and Service Bus. Requirements: know within minutes when bookings fail; page the on-call engineer only in working hours, email otherwise; no alerts during the Saturday maintenance window; a weekly report for managers; notice Azure outages in West Europe.

The design: a **workspace-based Application Insights** resource with OpenTelemetry; an **availability test** on the booking page; a **metric alert** on failed requests and a **log search alert** on payment exceptions; two **action groups** (paging and email); an **alert processing rule** that suppresses alerts on Saturday mornings; a **workbook** with the application map and booking trends; a **service health alert** for App Service and SQL in West Europe.

## Try it

1. Create a workspace-based Application Insights resource in the portal.
2. Under **Availability**, add a **standard test** against a public URL you own.
3. Create an **action group** that sends you an email, then a **metric alert** on availability below 100%.
4. Open **Monitor**, then **Service Health**, and create a service health alert for one region.
5. Clean up: delete the resource group and the service health alert rule.

## Exam tips

- Near real time on a numeric value: **metric alert**. Complex conditions over logs: **log search alert**.
- Notifications and automation: **action groups**. Silence during maintenance: **alert processing rules**.
- Distributed app tracing and dependency map: **Application Insights**.
- Microsoft-side outages in your regions: **Service Health** alerts.

## Key terms

- **Action group:** a reusable set of notifications and actions for alerts.
- **Alert processing rule:** suppresses or adds actions to fired alerts in a scope.
- **Application Insights:** application performance monitoring in Azure Monitor.
- **Workbook:** an interactive report built from queries and metrics.
- **Service Health:** personalised status of Azure services in your regions.
