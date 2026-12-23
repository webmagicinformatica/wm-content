# Metric types in Prometheus: counter, gauge, histogram and summary

You add a metric for "requests handled" and graph it. The line climbs steadily all day, then drops to zero after a deploy. Is traffic falling? No: it is a counter, and the application restarted. Knowing the four metric types tells you what a value means and which PromQL functions turn it into something useful.

## The four types at a glance

| Type | What it holds | Query it with |
|---|---|---|
| **Counter** | A total that only goes up, and resets to zero on restart | `rate()`, `increase()` |
| **Gauge** | A value that goes up and down | the value itself, `*_over_time`, `deriv()`, `predict_linear()` |
| **Histogram** | Counts of observations in buckets, plus a sum and a count | `histogram_quantile()`, `_sum / _count` |
| **Summary** | Quantiles calculated in the client, plus a sum and a count | the quantile series, `_sum / _count` |

## Counter

A counter is a number that only increases: requests served, errors, bytes sent. When the process restarts, it starts again from zero.

The raw value is rarely useful. It tells you how much has happened since the process started, which depends on when it last restarted. Use:

- `rate(http_requests_total[5m])` for the average per-second increase over the last five minutes;
- `increase(http_requests_total[1h])` for the total increase over the last hour.

Both functions detect resets and handle them, so a restart does not show as a huge negative drop. Counter names end in `_total` by convention.

## Gauge

A gauge is a current value that can go up and down: memory in use, queue length, temperature, the number of requests in progress.

You can use a gauge as it is: `node_memory_MemAvailable_bytes` is meaningful on its own. Useful functions:

- `avg_over_time()`, `max_over_time()` and the other `*_over_time` functions summarise a gauge over a window;
- `deriv()` gives its per-second slope;
- `predict_linear()` forecasts where it will be, for example when a disk will be full.

Never use `rate()` on a gauge. It treats every drop as a counter reset and gives wrong answers.

## Histogram

A histogram measures the distribution of values, usually request durations or response sizes. The client sorts each observation into **buckets** with upper bounds. On the `/metrics` page it becomes:

- `_bucket{le="..."}` series, one per bucket. They are **cumulative**: the `le="0.5"` bucket counts every observation of 0.5 or less, including those in smaller buckets.
- `_sum`, the total of all observed values, and `_count`, the number of observations.

Quantiles are calculated **at query time** on the server:

```promql
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))
```

Because buckets are just counters, you can **sum them across instances** first and then calculate one quantile for the whole service. That is the main strength of histograms. The accuracy depends on the bucket boundaries you choose.

## Summary

A summary also tracks a distribution, but the **client** calculates the quantiles over a sliding time window and exposes them directly:

```text
rpc_duration_seconds{quantile="0.99"} 0.31
rpc_duration_seconds_sum 1830.4
rpc_duration_seconds_count 27000
```

Querying is cheap, because the quantile is already there. The catch: **quantiles cannot be aggregated across instances**. The average of three instances' 99th percentiles is not the 99th percentile of the service. You also have to choose the quantiles in advance. The `_sum` and `_count` series are counters, so average latency (`rate(_sum) / rate(_count)`) still works across instances.

## Native histograms

Prometheus also supports **native histograms**. A native histogram stores all of its buckets inside a single series, with buckets chosen automatically at a set resolution, so you don't pick boundaries by hand and storage is more efficient. Native histograms are stable in Prometheus 3, but ingesting them must be switched on in the configuration and the client must expose them; check the current documentation for the setting. Classic histograms remain common, so you need to read both.

## The types are a client-side contract

The type is declared on the `# TYPE` line by the client. On the server, every type becomes ordinary float series: a counter is one series per label set, and a classic histogram is a set of bucket, sum and count series. PromQL does not stop you from calling `rate()` on a gauge. Choosing the right function is your job.

## Worked example

A web service needs four measurements. Choose a type for each:

- Requests handled since start: **counter** (`app_requests_total`), queried with `rate()`.
- Requests being handled right now: **gauge** (`app_in_progress_requests`).
- Request duration, across 10 instances, with a service-wide 95th percentile: **histogram** (`app_request_duration_seconds`).
- Duration of a single batch process where you only need its own 99th percentile: a **summary** works, though a histogram is still the safer default.

## Try it

1. Start Prometheus: `docker run -d --name prom -p 9090:9090 prom/prometheus:v3.17.0`.
2. Run `curl -s localhost:9090/metrics | grep '^# TYPE' | awk '{print $4}' | sort | uniq -c` to count each type on the page.
3. On the **Query** page, compare `prometheus_http_requests_total` with `rate(prometheus_http_requests_total[5m])`.
4. Clean up: `docker rm -f prom`.

## Exam tips

- A value that goes up and down is a gauge. A value that only increases is a counter.
- Query counters with `rate()` or `increase()`, not raw, and never use `rate()` on a gauge.
- Histograms can be aggregated across instances before `histogram_quantile`. Summary quantiles cannot be aggregated.
- Both histograms and summaries expose `_sum` and `_count`.
- Histogram buckets are cumulative, and `le` means "less than or equal".

## Key terms

- **Counter**: a monotonically increasing total that resets on restart.
- **Gauge**: a current value that can go up or down.
- **Histogram**: bucketed counts of observations, quantiles calculated at query time.
- **Summary**: quantiles calculated in the client.
- **Native histogram**: a histogram with automatic buckets stored in one series.
