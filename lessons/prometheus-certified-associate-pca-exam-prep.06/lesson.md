# Rapid review: PromQL queries to know cold

PromQL is 28% of the exam, and many questions show a query and ask what it returns, or show four queries and ask which one is right. You don't need hundreds of patterns for that. Twenty, known well, cover most of what you will see. For each one, know what it returns and the wrong variant that sits next to it in the options.

## How to read any query

Work from the inside out:

1. **Selectors**: which series, and is there a range `[5m]`?
2. **Functions**: what does each one turn the data into?
3. **Aggregation**: which labels survive (`by` keeps the listed ones, `without` drops them)?
4. **Operators**: does a comparison filter series, or return 0 and 1 with `bool`?

Two rules predict most result labels: aggregations such as `sum` keep only the grouping labels, and both those aggregations and arithmetic operators drop the metric name. A comparison without `bool` only filters, so the series that pass keep all their labels, name included, and `topk` returns the original series unchanged.

## Selecting data

| # | Query | Returns | Common wrong variant |
|---|---|---|---|
| 1 | `http_requests_total{job="api", code=~"5.."}` | Instant vector: every 5xx series of the job | `code=~"5"`: regexes are fully anchored, so it matches only the value `5` |
| 2 | `rate(http_requests_total[5m] offset 1h)` and `up @ 1767225600` | The same data shifted back one hour, or pinned to a Unix time | `rate(http_requests_total[5m]) offset 1h`: `offset` must follow a selector, not a function |

## Rates and derivatives

| # | Query | Returns | Common wrong variant |
|---|---|---|---|
| 3 | `rate(http_requests_total[5m])` | Per-second average increase over 5 minutes, handling counter resets | A raw counter value, or `rate()` on a gauge |
| 4 | `irate(http_requests_total[5m])` | Per-second rate from the last two samples | Using `irate` in an alert: it is noisy |
| 5 | `increase(http_requests_total[1h])` | Total increase over the hour, extrapolated, so it can be a fraction | Expecting a whole number |
| 6 | `delta(node_temperature_celsius[1h])`, `deriv(node_memory_MemAvailable_bytes[10m])` | Change of a gauge over the window; per-second slope by linear regression | `delta` on a counter: resets break it |
| 7 | `predict_linear(node_filesystem_avail_bytes[6h], 4 * 3600) < 0` | Filesystems forecast to be full within 4 hours | Using it on a counter |

A range window should be at least four times the scrape interval, so it always holds several samples.

## Aggregation

| # | Query | Returns | Common wrong variant |
|---|---|---|---|
| 8 | `sum by (job) (rate(http_requests_total[5m]))` | One series per job, labels: `job` only | Summing before the rate, which hides counter resets |
| 9 | `sum without (instance) (rate(http_requests_total[5m]))` | Every label except `instance` | Thinking `without` keeps only `instance` |
| 10 | `topk(5, rate(http_requests_total[5m]))` | The five highest series, with all their labels | Expecting a single aggregated number |
| 11 | `count by (job) (up == 1)` | How many healthy targets each job has | `count by (job) (up)`, which counts every target, up or down |
| 12 | `max_over_time(node_load1[1h])` | The highest value of **each series** over the hour | Confusing it with `max(...)`, which works across series at one instant |
| 13 | `max_over_time(rate(http_requests_total[5m])[1h:1m])` | A subquery: the rate at 1-minute steps over 1 hour, then the max | `max_over_time(rate(x[5m])[1h])`: a range on a function needs the `[range:step]` form |

## Operators and missing data

| # | Query | Returns | Common wrong variant |
|---|---|---|---|
| 14 | `sum(rate(http_errors_total[5m])) / sum(rate(http_requests_total[5m]))` | The error ratio, 0 to 1 | Dividing series whose labels don't match, which returns nothing |
| 15 | `up == bool 0` | 1 for each down target, 0 for the rest; every series stays | `up == 0`, which filters and keeps only the down targets |
| 16 | `rate(http_requests_total[5m]) * on(instance) group_left(version) app_build_info` | The rate with a `version` label copied from the info metric | Leaving out `group_left`, which fails with a many-to-one matching error |
| 17 | `up{job="api"} == 0 or absent(up{job="api"})` | Down targets, or 1 when the series is missing entirely | Only `up == 0`, which returns nothing when the series is gone |

`a and b` keeps series of `a` that have a match in `b`; `a unless b` keeps those that don't.

## Histograms and timestamps

| # | Query | Returns | Common wrong variant |
|---|---|---|---|
| 18 | `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))` | The estimated 95th percentile | `sum by (job)` without `le`: the function needs the buckets |
| 19 | `rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m])` | Average duration per request | Dividing the raw `_sum` by the raw `_count`, an average since process start |
| 20 | `time() - process_start_time_seconds` | Uptime in seconds | Subtracting the other way round, giving a negative number |

## A worked example

A question shows `histogram_quantile(0.9, sum by (job) (rate(app_latency_seconds_bucket[5m])))` and asks why the result is empty. Work inside out: the rate is fine; the aggregation keeps only `job`, so the `le` label is gone; `histogram_quantile` has no buckets to work with. The fix is `sum by (job, le)`.

## Try it

1. In your Prometheus lab, run patterns 3, 8, 11 and 18 against `prometheus_http_requests_total` and `prometheus_http_request_duration_seconds_bucket`.
2. For each, predict the result labels before you press **Execute**, then check.
3. Run pattern 15 with and without `bool` and compare the number of series.

## Exam tips

- Rate first, then aggregate: `sum(rate(x[5m]))`, never `rate(sum(x)[5m])`.
- Keep `le` in every `histogram_quantile` aggregation.
- A comparison filters; add `bool` to get 0 and 1 instead.
- `_over_time` works per series over time; `sum`, `max` and friends work across series.
- Regex matchers are fully anchored.

## Key terms

- **Instant vector**: one sample per series at the evaluation time.
- **Range vector**: a window of samples per series, written `[5m]`.
- **Subquery**: `expr[range:step]`, an inner query evaluated at steps.
- **Info metric**: a series with value 1 whose labels carry metadata, such as a version.
