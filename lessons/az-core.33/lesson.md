# Azure Monitor: metrics, Log Analytics, alerts and Application Insights

An online shop's checkout page takes eight seconds to load on a busy Saturday. Is a VM running out of CPU? Is the database slow? Is one dependency timing out? You can't fix what you can't see. **Azure Monitor** collects the numbers and records you need to find out, and can warn you before customers notice.

## What Azure Monitor is

**Azure Monitor** is a service to **collect, analyse and act on telemetry** from your resources and applications, in **Azure**, **on-premises** and in **other clouds**. Many Azure services send data to it automatically, and agents collect more from VMs and servers (on-premises servers can connect through **Azure Arc**).

## Two kinds of data: metrics and logs

| | **Metrics** | **Logs** |
|---|---|---|
| What | **Numbers** measured over time | **Records** of events, with text and properties |
| Examples | CPU percentage, requests per second, disk reads | Error messages, sign-ins, performance traces, audit records |
| Speed | **Near real time**, lightweight | Rich detail, queried when needed |
| Stored in | Azure Monitor metrics database | A **Log Analytics workspace** |

The **activity log** is a special log that records **control-plane operations** on your subscription: **who** created, changed or deleted a resource, and **when**.

## Log Analytics

**Log Analytics** is the tool in the Azure portal for **writing and running queries** against log data, using **Kusto Query Language (KQL)**. For example:

```kusto
AppRequests
| where Success == false
| summarize failures = count() by bin(TimeGenerated, 5m)
```

You can chart the results, save queries and pin them to dashboards.

## Azure Monitor alerts

**Alerts** notify you, or act automatically, when something important happens. An **alert rule** watches:

- a **metric** (for example CPU over 80% for 10 minutes),
- a **log query** (for example more than 20 failed requests in 5 minutes), or
- the **activity log** (for example someone deleting a VM).

When the rule fires, it calls an **action group**, which can send **email**, **SMS**, **push** or **voice** notifications, call a **webhook**, or run automation such as a **runbook** or **logic app**.

## Application Insights

**Application Insights** is the **application performance monitoring (APM)** feature of Azure Monitor, for **web applications**. It tracks:

- **Requests** and **response times**.
- **Failures** and exceptions.
- **Dependencies**, such as calls to databases and other APIs.
- **Availability tests** that check your site from locations around the world.
- **User behaviour**, such as page views and sessions.

It works with apps running in Azure, on-premises or in other clouds, and supports **OpenTelemetry**, the open standard for collecting telemetry.

## Which monitoring tool answers which question?

| Question | Tool |
|---|---|
| Is Azure itself having an outage in my region? | **Service Health** |
| Is this one resource healthy? | **Resource Health** |
| How busy is this VM right now? | Azure Monitor **metrics** |
| What errors did my app log last night? | **Log Analytics** |
| Who deleted this resource? | The **activity log** |
| Why is my web app slow for users? | **Application Insights** |
| How could I make my resources better? | **Azure Advisor** |

## Visualising data

Show your data on **Azure dashboards**, interactive **workbooks** that combine text, queries and charts, or **Azure Managed Grafana**.

## A worked example

1. **Application Insights** shows the checkout page's response time jumping to eight seconds.
2. Its **dependency** view shows calls to the payments API are slow.
3. A **Log Analytics** query on the API's logs finds timeouts starting at 11:02.
4. **Metrics** show the API's VM at 98% CPU.
5. The team scales out, then creates a **metric alert** at 80% CPU with an **action group** that emails the on-call engineer.

## Exam tips

- **Azure Monitor** = collect, analyse and act on telemetry.
- **Metrics** = numbers over time; **logs** = event records in **Log Analytics**, queried with **KQL**.
- **Alerts** call **action groups**.
- **Application Insights** = monitoring **web app** performance.

## Key terms

- **Telemetry**: data a system sends about how it's running.
- **KQL**: Kusto Query Language, used to query logs.
- **Action group**: a set of notifications and actions an alert triggers.
