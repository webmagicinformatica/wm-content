# Analysing performance: infrastructure indicators, application telemetry and distributed traces

Users say checkout got slow this afternoon. The CPU chart looks a bit high, the error rate looks normal, and a release went out at two o'clock. Is it the release, the server, or a service the app calls? Answering that takes three views of the same moment: the infrastructure, the application, and a single slow request traced end to end.

## Infrastructure indicators

Four families of metrics describe a machine, a node or a container:

| Indicator | What to watch | Saturation looks like |
|---|---|---|
| **CPU** | CPU percentage | Close to 100% for long periods, not short spikes |
| **Memory** | Available memory | Available memory falling steadily, or containers restarting |
| **Disk** | IOPS and latency | Latency rising while IOPS hit the disk's limit |
| **Network** | Bytes in and out | Traffic flat at a ceiling, or connection errors |

Azure Monitor collects platform metrics for virtual machines automatically. **VM insights** adds guest-level performance charts and a map of connections; **Container insights** shows CPU and memory for AKS nodes, pods and containers. Both write their data to a Log Analytics workspace, so you can query it.

```kusto
InsightsMetrics
| where TimeGenerated > ago(1d)
| where Namespace == "Processor" and Name == "UtilizationPercentage"
| summarize avgCpu = avg(Val) by bin(TimeGenerated, 5m), Computer
| render timechart
```

Performance counters collected by a data collection rule land in the `Perf` table instead (for example `CounterName == "% Processor Time"`).

## What to look for

- **Saturation**: a resource that stays at its limit. Short spikes are normal; a flat line at the top is not.
- **Sudden changes after a deployment**: a step change in CPU, memory or latency that starts at the release time points at the release.
- **Correlation**: put infrastructure and app charts on the same time axis. If p95 duration rises exactly when CPU saturates, the server is the bottleneck. If duration rises while CPU is quiet, look at dependencies.

## Application performance

Application Insights records **requests** and **dependencies** (calls your app makes to databases, APIs and storage). The core signals:

- **Request rate**: how much traffic.
- **Failure rate**: the share of failed requests.
- **Duration percentiles**: p50 is the typical request; **p95** and **p99** show what the slowest 5% and 1% of users experience. An average hides a slow tail, so alert and report on percentiles.
- **Dependency duration**: how long each downstream call takes.

```kusto
requests
| where timestamp > ago(1d)
| summarize p50 = percentile(duration, 50), p95 = percentile(duration, 95), p99 = percentile(duration, 99) by bin(timestamp, 5m)
| render timechart
```

To find which dependency got slow:

```kusto
dependencies
| where timestamp > ago(1h)
| summarize p95 = percentile(duration, 95), calls = count() by target
| order by p95 desc
```

These queries use the Application Insights table names (`requests`, `dependencies`). In a Log Analytics workspace the same data is in `AppRequests` and `AppDependencies`, with slightly different column names.

## Distributed tracing

One user request can pass through a front end, an API and a database. Application Insights gives every item in that chain the same **operation ID** (`operation_Id`), so you can follow one request across services.

```kusto
union requests, dependencies
| where operation_Id == "4bf92f3577b34da6a3ce929d0e0e4736"
| project timestamp, itemType, name, target, duration
| order by timestamp asc
```

In the portal, the **end-to-end transaction details** view draws the same data as a waterfall: each hop is a bar, and the longest bar is the slow hop. **Application Map** shows the services and their dependencies, with call counts, durations and failure rates on each link.

## Worked example: the slow checkout

1. The **p95** request duration chart shows a step up at 14:05; p50 barely moved, so only some requests are slow.
2. The CPU, memory, disk and network charts for the API are flat. The infrastructure isn't saturated.
3. The dependencies query shows the payment API's p95 rose sharply at the same time.
4. One slow operation's waterfall shows most of the time in a single call to the payment API, which the 14:00 release now calls twice.
5. The team rolls back, and the p95 chart returns to normal.

## Turn findings into alerts and dashboards

- Create **log search alerts** on p95 duration and failure rate, and **metric alerts** on sustained CPU or low available memory, each with an action group.
- Pin the charts to an **Azure dashboard** or an **Azure Monitor workbook**, with the infrastructure and app views side by side.
- **Annotate deployments**: Application Insights release annotations mark each release on the charts, so a step change lines up with the deployment that caused it. You can create them from a pipeline; check the current documentation for the script.

## Try it

1. In an Application Insights resource with some traffic, open **Logs** and run the p50/p95/p99 query above.
2. Open **Transaction search**, select a request, and view its end-to-end transaction details.
3. Note the slowest hop and its `operation_Id`, then run the union query with that ID.
4. Clean up: nothing was created.

## Exam tips

- Infrastructure indicators: CPU percentage, available memory, disk IOPS and latency, network in and out.
- Use p95 and p99 duration, not averages, to see the slow tail.
- `operation_Id` ties requests and dependencies across services into one trace.
- VM insights and Container insights write to Log Analytics (`InsightsMetrics`, `Perf`).
- Release annotations line up performance changes with deployments.

## Key terms

- **Saturation**: a resource held at its limit.
- **Percentile (p95)**: the value 95% of requests are faster than.
- **Dependency**: a call from your app to another service.
- **Operation ID**: the identifier shared by every item in one distributed trace.
- **Release annotation**: a marker for a deployment on Application Insights charts.
