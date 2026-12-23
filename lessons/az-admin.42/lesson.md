# Azure Monitor metrics, the activity log and diagnostic settings

A storage account starts returning errors to an app. The admin opens Azure Monitor and finds plenty of charts, but no record of which requests failed, because nobody ever switched on the account's logs. Knowing what Azure collects **automatically** and what you must **turn on** is the first step in monitoring.

## The kinds of data

| Data | What it is | Collected | Kept |
|---|---|---|---|
| **Platform metrics** | Numbers about a resource, such as CPU or transactions | Automatically, every minute | **93 days** |
| **Resource logs** | Detailed records of operations inside a resource | Only with a **diagnostic setting** | Where you send them |
| **Activity log** | Control-plane events per subscription: who created, changed or deleted what | Automatically | **90 days** |
| **Guest OS data** | Performance counters, event logs and syslog from inside VMs | With the **Azure Monitor Agent** and a **data collection rule** | In the workspace |

## Metrics explorer

Metrics explorer charts platform metrics. You choose:

- The **metric**, such as Percentage CPU or Transactions.
- The **aggregation**: **average**, **minimum**, **maximum**, **sum** or **count**. Pick the one that matches the question: sum for totals, max for spikes.
- The **time range** and **granularity** (the time grain, for example 1 minute or 1 hour).
- **Splitting** by a dimension, such as splitting Transactions by **ResponseType** or **API name**, to see one line per value.
- **Filtering** to one dimension value.

You can **pin** a chart to a **dashboard** or create an alert rule from it.

## The activity log

The activity log is per **subscription** and records **control-plane** operations: deployments, configuration changes, role assignments, service health events and more. It answers "who stopped this VM?" To keep entries longer than 90 days, or to query them alongside other logs, add a **diagnostic setting** on the activity log that sends it to a workspace.

## Diagnostic settings

A **diagnostic setting** on a resource chooses:

- Which **log categories** (or category groups such as **allLogs** or **audit**) and whether to include **metrics**.
- Where to send them:

| Destination | Use |
|---|---|
| **Log Analytics workspace** | Query with KQL, alerts, workbooks |
| **Storage account** | Cheap long-term **archive** |
| **Event hub** | **Stream** to a SIEM or another tool |
| **Partner solution** | Supported monitoring partners |

A resource can have **several** diagnostic settings (up to five), for example one to a workspace and one to an archive account. Storage accounts set diagnostic settings per service: blob, file, queue and table.

## Log Analytics workspace

- **Region**: put it where data residency rules require; data from other regions can still be sent.
- **Retention**: **interactive** retention (queried normally, 30 days by default for Analytics tables, up to 2 years) plus **long-term** retention up to **12 years** at lower cost.
- **Access control mode**: workspace permissions, or resource-context permissions so people only see logs for resources they can access.
- **Table plans**: **Analytics** (full features), **Basic** (cheaper, for high-volume debug logs) and **Auxiliary** (cheapest, for rarely queried data).

## The agent

The **Log Analytics agent** retired on **31 August 2024**. Use the **Azure Monitor Agent** with **data collection rules**, which choose exactly what to collect from which VMs and send it to which workspace.

## Worked example

The admin adds a diagnostic setting to the storage account's **blob** service, sending **StorageRead**, **StorageWrite** and **StorageDelete** to the operations workspace and to an archive storage account. In Metrics explorer, **Transactions** with **sum**, split by **ResponseType**, shows a spike of **AuthorizationError** at 14:00. The activity log shows that a firewall rule on the account was changed at 13:58. From now on, the new resource logs will name each failed request.

## Try it

Open Metrics explorer for a VM, chart **Percentage CPU** with **max** at 1-minute granularity, then switch to **avg** and compare.

## Common mistakes

- Expecting resource logs without a diagnostic setting.
- Looking for in-guest data without the Azure Monitor Agent.
- Reading an average when the question is about spikes.
- Relying on the 90-day activity log for an audit that needs a year of history: export it to a workspace or storage.
- Sending verbose debug logs to an Analytics table when the cheaper Basic plan would hold them.

## Exam tips

- Who deleted a resource: **activity log**.
- Archive cheaply: **storage account**. Stream to a SIEM: **event hub**. Query: **workspace**.
- Guest data: **Azure Monitor Agent** with **data collection rules**.

## Key terms

- **Dimension**: a property you can split a metric by.
- **Granularity**: the time grain of each chart point.
- **Data collection rule**: what the agent collects and where it goes.
