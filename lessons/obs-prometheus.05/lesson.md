# Label cardinality: why too many labels hurt

A developer adds a `user_id` label to a request counter so they can see traffic per customer. It works in testing. A week later, Prometheus is using several times more memory, dashboards take ages to load, and the server restarts after running out of memory. Nothing else changed. The cause is **cardinality**, and it is the most common way to hurt a Prometheus server.

## What cardinality is

**Cardinality** is the number of unique time series. Every unique combination of a metric name and label values is its own series, so the cardinality of one metric is, at most, the product of the number of distinct values of each of its labels.

Think of a filing cabinet in which every label value gets its own drawer. A `method` label with five values needs five drawers. Add a `user_id` label and you need a drawer for every customer, for every method, for every status code.

## Worked example: multiplying it out

Take `http_requests_total` on a web service:

| Label | Distinct values |
|---|---|
| `instance` | 10 |
| `method` | 5 |
| `code` | 10 |
| `route` (route templates such as `/cart/{id}`) | 20 |

At most 10 x 5 x 10 x 20 = **10,000 series**. That is already a lot for one metric, but manageable.

Now add `user_id` with 100,000 active users. The upper bound becomes 10,000 x 100,000 = **1,000,000,000 series**. Not every combination will appear, but even a small fraction is far more than a single Prometheus server is built for.

## Values that should never be labels

Avoid labels whose values are unbounded or unique per event:

- user IDs, customer IDs and email addresses;
- full URLs or paths that contain IDs, such as `/orders/83412`;
- request IDs, trace IDs and session IDs;
- timestamps, and free-text error messages.

Good labels have a **small, bounded** set of values that you want to aggregate by: `method`, `code` or a status class such as `5xx`, a **route template** such as `/orders/{id}`, a region or a queue name. The Prometheus instrumentation guidance suggests keeping most metrics' cardinality low (under about ten series per metric as a general guideline), and keeping only a handful of metrics across the system above that.

## What high cardinality costs

Every active series costs resources, **whether anyone queries it or not**:

- **Memory**: each active series has an entry in the in-memory head block and the index. Memory use grows with the number of active series.
- **Disk**: more series means more chunks and a bigger index in each block.
- **Queries**: a query that touches a metric with millions of series has to load and process all of them, so dashboards and rules slow down.

Cardinality is a cost of the whole system, not of one query, which is why a single bad label can affect every user of the server.

## Series churn

Some labels have bounded values at any one moment, but the values keep changing. A `pod` label in Kubernetes, or a `version` label, creates a brand-new set of series on every deploy, and the old ones stop receiving samples. This is **series churn**. The old series no longer receive samples, but they still take space in the head block and the index until they age out, so frequent deploys can multiply the series count over a few hours.

## Finding the worst offenders

- **Status > TSDB status** in the web UI shows head block statistics and the top metric names and label names by series count. Start here.
- The metric `prometheus_tsdb_head_series` shows the number of series in the head block. Graph it to spot sudden growth.
- A PromQL query can count series per metric name:

```promql
topk(10, count by (__name__)({__name__=~".+"}))
```

This query touches every series in the server, so it is expensive. Run it with care, ideally over a short time range on a quiet server, and prefer the TSDB status page.

As a safety net, scrape configurations accept limits such as `sample_limit`: a scrape that returns more samples than the limit fails, instead of filling the server.

## How to fix it

- Remove the unbounded label from the instrumentation, or replace it with a bounded one (a path with a route template, a status code with a status class).
- Drop the label or the whole metric at scrape time with relabeling, as a short-term fix.
- Put per-request or per-user detail where it belongs: in **logs** or **traces**, which are designed for high-cardinality data.

## Try it

1. Start Prometheus: `docker run -d --name prom -p 9090:9090 prom/prometheus:v3.17.0`.
2. Open **Status > TSDB status** and read the number of head series and the top metric names.
3. On the **Query** page, run `prometheus_tsdb_head_series`.
4. Run `count(prometheus_http_request_duration_seconds_bucket)` and work out which labels produce that number.
5. Clean up: `docker rm -f prom`.

## Exam tips

- Cardinality is the number of unique series; for one metric it is at most the product of each label's distinct values.
- User IDs, email addresses, request IDs and full URLs with IDs are classic high-cardinality labels to avoid.
- Each active series costs memory in the head block whether or not it is queried.
- Use bounded labels such as method, status code class and route template; put per-request detail in logs or traces.
- The TSDB status page shows which metric names have the most series.

## Key terms

- **Cardinality**: the number of unique time series.
- **High-cardinality label**: a label with many or unbounded values.
- **Series churn**: series replaced by new ones as label values change, for example on every deploy.
- **Head block**: the in-memory part of the TSDB that holds recent data for active series.
- **Route template**: a path pattern such as `/orders/{id}` used instead of the real path.
