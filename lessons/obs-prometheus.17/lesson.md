# Aggregating over dimensions: sum, avg, count and topk with by and without

Your web service runs on six instances, and a query for the request rate returns six lines on a graph. Your manager wants one number per service, not six. Another engineer wants to know which three instances are the busiest right now. Both questions are answered by the same family of PromQL tools: aggregation operators.

## What aggregation does

A PromQL query often returns many series, one for each combination of label values. An aggregation operator takes all the series of an instant vector, at one point in time, and combines them into fewer series. It works **across series**, not across time: every sample it combines comes from the same moment.

You choose which series are combined by naming labels:

- `by (label, ...)` keeps only the listed labels. Series that share the same values for those labels are combined into one.
- `without (label, ...)` removes the listed labels and keeps all the others. Series that are equal after those labels are removed are combined.
- With neither clause, everything is combined into a single series with no labels.

The clause can go before or after the expression. Both of these are the same query:

```promql
sum by (job) (rate(http_requests_total[5m]))
sum(rate(http_requests_total[5m])) by (job)
```

Aggregation always drops the **metric name**. The result is a new value (a total, an average, a count), so it is no longer the original metric. The result of `sum by (job) (...)` has only the `job` label.

## How by and without change the result

Imagine `rate(http_requests_total[5m])` returns these six series:

| job | instance | path | value |
|---|---|---|---|
| api | api-1:8080 | /orders | 4 |
| api | api-2:8080 | /orders | 6 |
| api | api-1:8080 | /login | 1 |
| api | api-2:8080 | /login | 1 |
| web | web-1:8080 | / | 3 |
| web | web-2:8080 | / | 5 |

- `sum by (job) (...)` returns two rows: `{job="api"}` 12 and `{job="web"}` 8.
- `sum without (instance) (...)` returns three rows: `{job="api", path="/orders"}` 10, `{job="api", path="/login"}` 2 and `{job="web", path="/"}` 8.

`without` is often the safer choice in shared dashboards and rules. If a new label such as `region` is added later, `without (instance)` keeps it, while `by (job)` silently drops it.

## The aggregation operators

| Operator | What it returns |
|---|---|
| `sum`, `avg`, `min`, `max` | Total, mean, smallest or largest value in each group |
| `count` | How many series are in each group |
| `group` | The value 1 for each group (useful to list label combinations) |
| `stddev`, `stdvar` | Standard deviation or variance across the group |
| `topk(k, v)`, `bottomk(k, v)` | The k largest or smallest series |
| `quantile(φ, v)` | The φ quantile (0 to 1) of the values in each group |
| `count_values("label", v)` | One series per distinct sample value, with the count |
| `limitk(k, v)`, `limit_ratio(r, v)` | A sample of k series, or a ratio of series (experimental) |

Only `topk`, `bottomk`, `quantile`, `count_values`, `limitk` and `limit_ratio` take a parameter. `limitk` and `limit_ratio` are experimental in Prometheus 3 and work only when the server runs with `--enable-feature=promql-experimental-functions`.

### topk and bottomk keep the original series

`topk(3, rate(http_requests_total[5m]))` does not create new series. It returns the three original series with the highest values, with **all their labels**. Here `rate` has already removed the metric name; on a plain selector, such as `topk(3, node_load1)`, the metric name is kept too. With `by`, it picks the top k in each group: `topk by (job) (1, ...)` returns the busiest series of each job. Here `by` and `without` only decide the groups; they do not remove labels from the output.

In a graph, every step of a range query is evaluated on its own, so the top three can change over time and the graph can show more than three lines.

### Counting things

`count` answers "how many": `count by (job) (up == 1)` returns the number of healthy targets in each job. The comparison `up == 1` keeps only targets that are up, and `count` counts them.

`count_values` counts how many series have each sample value. If a metric `build_version` holds a version number as its value, `count_values("version", build_version)` returns one series per version, with a `version` label and the number of series that report it. When the version is a label instead, for example on a `build_info` metric, use `count by (version) (build_info)`.

### quantile vs histogram_quantile

`quantile(0.9, ...)` works across series: give it the latency of 20 instances and it returns the value that 90% of the instances are at or below. It tells you about the spread of your instances. `histogram_quantile` works across the buckets of a histogram, so it estimates how slow individual requests are. They answer different questions.

## Worked example

```promql
# Total request rate per job
sum by (job) (rate(http_requests_total[5m]))

# The three busiest series, with all their labels
topk(3, rate(http_requests_total[5m]))

# Healthy targets per job
count by (job) (up == 1)
```

Read each one from the inside out. `rate` turns each counter into a per-second rate for each series. The aggregation then combines those per-series rates into the answer you need. Always take the `rate` first and aggregate second.

## Try it

1. Open the Query page of any Prometheus server (port 9090).
2. Run `prometheus_http_requests_total` and look at its `handler` and `code` labels.
3. Run `sum by (code) (rate(prometheus_http_requests_total[5m]))`, then `sum without (handler) (rate(prometheus_http_requests_total[5m]))`, and compare the labels in each result.
4. Run `topk(3, rate(prometheus_http_requests_total[5m]))` and check that the results keep every label.
5. Run `count by (job) (up == 1)`.

Nothing is created, so there is nothing to clean up.

## Exam tips

- `by` keeps only the listed labels; `without` removes the listed labels and keeps the rest. Both drop the metric name.
- `topk` and `bottomk` return original series with all their labels; other aggregations return new series.
- Know which operators take a parameter: `topk`, `bottomk`, `quantile`, `count_values` (and the experimental `limitk`, `limit_ratio`).
- Aggregation is across series at one instant; for values across time, use the `_over_time` functions.
- Apply `rate` before `sum`, never `rate` of a `sum`.

## Key terms

- **Aggregation operator**: combines the series of an instant vector into fewer series.
- **Grouping clause**: `by` or `without`, which decides which series are combined.
- **Instant vector**: a set of series, each with one sample at the same time.
- **count_values**: an aggregation that counts series per distinct sample value.
