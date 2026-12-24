# KQL for application telemetry: requests, dependencies, traces, exceptions and metrics

Since this morning's release, users say the API feels slow, and a few get errors. The average response time on the dashboard looks normal. Averages hide the slow tail, though, and they don't tell you which operation fails or why. A few lines of **KQL** (Kusto Query Language) against your **Application Insights** telemetry answer all three questions: how slow, what fails, and which dependency is behind it.

## Where the data lives

Application Insights stores telemetry in a Log Analytics workspace. You can query it two ways, and the table and column names differ:

| From the Application Insights resource | From the Log Analytics workspace | Holds |
|---|---|---|
| `requests` | `AppRequests` | Incoming requests (server spans) |
| `dependencies` | `AppDependencies` | Outgoing calls: HTTP, databases, queues |
| `traces` | `AppTraces` | Log messages |
| `exceptions` | `AppExceptions` | Exceptions with stack traces |
| `customMetrics` | `AppMetrics` | Custom metrics, such as OpenTelemetry counters |

Columns follow the same pattern: `timestamp`, `duration`, `success`, `operation_Id` and `cloud_RoleName` in the first set; `TimeGenerated`, `DurationMs`, `Success`, `OperationId` and `AppRoleName` in the second. The examples below use the Application Insights names.

## Building a latency query

```kusto
requests
| where timestamp > ago(1h)
| where cloud_RoleName == "search-api"
| summarize percentiles(duration, 50, 95, 99) by bin(timestamp, 5m)
| render timechart
```

- `where` filters rows early, which also makes the query faster.
- `summarize ... by bin(timestamp, 5m)` groups rows into five-minute buckets.
- `percentiles(duration, 50, 95, 99)` shows the median and the slow tail. The 95th percentile is the time that 95% of requests beat.
- `render timechart` draws one line per percentile.

Other everyday operators: `project` (choose or rename columns), `extend` (add a calculated column), `top` and `order by`.

## Failure rate and the slowest operations

```kusto
requests
| where timestamp > ago(24h)
| summarize failed = countif(success == false), total = count() by name
| extend failure_pct = round(100.0 * failed / total, 1)
| top 5 by failure_pct desc
```

`countif` counts only rows that match a condition, so one pass gives both numbers. For the slowest operations, use `summarize p95 = percentile(duration, 95) by name` and `top 5 by p95 desc`.

If telemetry is sampled, each row stands for `itemCount` items, so use `sum(itemCount)` (and `sumif(itemCount, success == false)`) for true counts. Rates and percentiles stay close either way.

## Following one transaction with operation_Id

Every item from one distributed operation shares an **`operation_Id`** (the trace ID). Join on it to see which dependency is behind failed requests:

```kusto
requests
| where timestamp > ago(1h) and success == false
| project operation_Id, request = name, request_ms = duration
| join kind=inner (
    dependencies
    | where timestamp > ago(1h)
    | project operation_Id, dependency = name, target, dep_ms = duration, dep_ok = success
  ) on operation_Id
| summarize failures = count(), avg_dep_ms = avg(dep_ms) by dependency, target, dep_ok
| order by failures desc
```

Filter both sides by time before joining; it keeps the join small. The same pattern works with `exceptions` (`summarize count() by type, outerMessage`) and with `traces` for the log lines of one operation.

## Exceptions and log lines

Once you know the failing operation, look at what went wrong inside it. The `exceptions` table holds each exception's `type`, `outerMessage` and the full stack trace in `details`. Grouping by type shows whether one bug or many are behind the failures:

```kusto
exceptions
| where timestamp > ago(1h)
| summarize count() by type, outerMessage
| top 10 by count_ desc
```

The `traces` table holds your log messages. Its `severityLevel` column runs from 0 (verbose) to 4 (critical), so `where severityLevel >= 3` keeps errors and above. To read the log of one failing request, copy its `operation_Id` from the results and filter `traces` with `where operation_Id == "<id>"`, ordered by `timestamp`.

## Metrics

- **Azure Monitor metrics** (platform metrics such as CPU or Service Bus message counts) live in a fast time-series store and are charted in Metrics explorer. They reach the `AzureMetrics` table only if a diagnostic setting sends them to the workspace.
- **Log-based metrics** are computed from logs with queries like the ones above.
- Custom metrics from your code are in `customMetrics`:

```kusto
customMetrics
| where name == "searches" and timestamp > ago(1d)
| summarize total = sum(valueSum) by bin(timestamp, 1h)
```

- **`make-series`** builds a regular time series with empty buckets filled in, which suits trends and comparisons:

```kusto
requests
| make-series calls = count() default = 0 on timestamp from ago(1d) to now() step 1h by name
| render timechart
```

## From query to alert

Any query that returns a number can become a **log search alert rule**: open **New alert rule** from the Logs page, choose how to measure the result (for example the failure rate), the evaluation frequency, the threshold and an **action group** to notify. **Workbooks** combine queries, charts and text into shared, interactive reports.

## Try it

1. Open an Application Insights resource with some traffic, then **Logs**.
2. Run the latency query, then change `bin(timestamp, 5m)` to `bin(timestamp, 1m)` and compare.
3. Run the failure-rate query and the join; note which dependency appears most.
4. Clean up: nothing to delete, unless you created an alert rule for practice.

## Exam tips

- Tail latency: `percentiles(duration, 50, 95, 99) by bin(timestamp, 5m)`, then `render timechart`.
- Failure rate: `countif(success == false)` and `count()` in one `summarize`.
- Follow a transaction across tables: `join ... on operation_Id`.
- Workspace queries use `AppRequests`, `AppDependencies`, `AppTraces`, `AppExceptions`.

## Key terms

- **operation_Id**: the ID shared by all telemetry of one operation.
- **Percentile**: the value below which a given share of results fall.
- **Log search alert**: an alert rule that runs a query on a schedule.
