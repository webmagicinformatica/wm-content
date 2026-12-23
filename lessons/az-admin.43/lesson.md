# Querying logs with KQL in Log Analytics

An admin is asked three questions on a Monday morning: which storage operations failed over the weekend, which VMs stopped reporting, and which servers ran hot on CPU. All the data is in a Log Analytics workspace. **Kusto Query Language (KQL)** turns each question into a few lines.

## The query flow

A KQL query starts with a **table name**, then passes rows through **pipes** (`|`). Each step takes the rows from the step before.

| Operator | What it does |
|---|---|
| **where** | Keeps rows that match a condition |
| **project** | Chooses (and renames) columns |
| **extend** | Adds a calculated column |
| **summarize ... by** | Aggregates, such as `count()`, `avg()`, `max()`, grouped by columns |
| **bin(TimeGenerated, 5m)** | Rounds time into buckets, for charts over time |
| **order by** | Sorts rows (`desc` or `asc`) |
| **top 10 by** | The first 10 rows by a column |
| **take 10** | Any 10 rows, with no order: good for a quick look |
| **render timechart** | Draws the result as a chart |

Put `where` filters, especially time filters, **early**: less data flows through the rest of the query, so it runs faster.

## Common tables

- **AzureActivity**: the activity log, when exported to the workspace.
- **AzureDiagnostics**: resource logs from services that use the shared table. Many services now use **resource-specific tables** instead, such as **StorageBlobLogs**.
- **Heartbeat**: one row a minute from each VM with the Azure Monitor Agent.
- **Perf**: performance counters collected by a data collection rule.
- **Event** (Windows event logs) and **Syslog** (Linux).
- **InsightsMetrics**: performance data from VM insights.

## Filters

- Time: `where TimeGenerated > ago(1h)`, or `between (datetime(2026-12-01) .. datetime(2026-12-02))`.
- **==** is an exact, **case-sensitive** match; **=~** ignores case.
- **has** matches a whole term and is fast, because terms are indexed.
- **contains** matches any substring, and is slower.
- **startswith** matches the start of a value.

## let and join

- **let** names a value or a sub-query for reuse: `let threshold = 80;`
- **join** combines two tables on a shared column: `| join kind=inner (Heartbeat) on Computer`.

## Three everyday queries

Failed storage requests by operation:

    StorageBlobLogs
    | where TimeGenerated > ago(2d)
    | where StatusText != "Success"
    | summarize Failures = count() by OperationName
    | order by Failures desc

VMs that stopped sending heartbeats:

    Heartbeat
    | summarize LastSeen = max(TimeGenerated) by Computer
    | where LastSeen < ago(15m)

CPU above 80% per computer:

    Perf
    | where TimeGenerated > ago(1h)
    | where CounterName == "% Processor Time" and InstanceName == "_Total"
    | summarize AvgCpu = avg(CounterValue) by Computer, bin(TimeGenerated, 5m)
    | where AvgCpu > 80

Counter names depend on what your data collection rule collects, so run `Perf | take 10` first to see which counters arrive. Drop the last line and add `| render timechart` to chart every computer instead.

## Scope, saving and alerts

- **Scope**: opening **Logs** from the workspace queries all its data (**workspace context**). Opening Logs from a VM or storage account limits the query to that resource (**resource context**).
- **Save** a query to reuse it. Saved queries live in **query packs**, which you can share across a team and workspaces.
- Turn a query into a **log search alert rule**: it runs on a schedule and fires when results cross a threshold, such as any rows returned by the heartbeat query.

## Worked example

The admin opens Logs in the workspace and builds the heartbeat query line by line. `Heartbeat` alone returns thousands of rows. Adding `summarize ... by Computer` gives one row per VM. Adding `where LastSeen < ago(15m)` leaves two VMs: one was shut down for maintenance, one crashed. The admin saves the query to the team's query pack and creates a log search alert from it, so next time they hear about it within minutes.

## Try it

1. Create a resource group and a workspace: `az group create -n rg-kql-lab -l <region>`, then `az monitor log-analytics workspace create -g rg-kql-lab -n law-lab`.
2. Create a small VM: `az vm create -g rg-kql-lab -n vm-lab --image Ubuntu2204 --size Standard_B1s --admin-username azureuser --generate-ssh-keys --nsg-rule NONE`.
3. In the portal, open the VM's **Insights** page, choose **Enable**, and pick **law-lab**. This installs the Azure Monitor Agent and a data collection rule.
4. After about 15 minutes, open **Logs** in the workspace and run `Heartbeat | summarize count() by bin(TimeGenerated, 1h), Computer | render timechart`.
5. Stop the VM with `az vm deallocate -g rg-kql-lab -n vm-lab`, wait 15 minutes, and run the missing machines query above: the VM appears.
6. Clean up: `az group delete -n rg-kql-lab --yes`, and delete any data collection rule the Insights wizard created in another resource group (**Monitor > Data Collection Rules**).

## Building a query safely

Write one line, run it, and look at the result before adding the next. The **schema** pane lists every table and column, and `take 10` on a new table shows what its rows look like. When a query is slow, check that the time filter comes first and that you're not using `contains` where `has` would do.

## Exam tips

- Group and count: **summarize ... by**. Time buckets: **bin()**. Filter on time first, so a query doesn't scan weeks of data.
- Charts: **render timechart**.
- Missing VMs: **Heartbeat** with **max(TimeGenerated)**.
- Highest values need **top**, not `take`; `==` is case-sensitive, and `=~` ignores case.

## Key terms

- **Pipe**: passes rows to the next operator.
- **Resource context**: a query limited to one resource's data.
- **Query pack**: a shared container for saved queries.
