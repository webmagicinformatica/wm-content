# Histograms and histogram_quantile: percentiles from buckets

Your service answers most requests in about 50 milliseconds, and the average looks fine. Yet some users say the checkout page "hangs". An average hides the slow tail. What you want is a percentile: "95% of requests finished within X seconds". Prometheus gets that number from a histogram, and the function that reads it is `histogram_quantile`.

## What a classic histogram exposes

A histogram counts observations, such as request durations, into **buckets**. Each bucket has an upper bound, stored in the `le` label ("less than or equal"). A classic histogram called `http_request_duration_seconds` exposes three kinds of series:

- `http_request_duration_seconds_bucket{le="..."}`: one counter per bucket.
- `http_request_duration_seconds_sum`: the total of all observed values.
- `http_request_duration_seconds_count`: how many observations there were.

The buckets are **cumulative**. A request that took 0.2 seconds is counted in the `le="0.3"` bucket, the `le="0.5"` bucket and every bucket above. The last bucket, `le="+Inf"`, counts everything, so it always equals `_count`.

```text
http_request_duration_seconds_bucket{le="0.1"} 600
http_request_duration_seconds_bucket{le="0.3"} 850
http_request_duration_seconds_bucket{le="0.5"} 960
http_request_duration_seconds_bucket{le="+Inf"} 1000
http_request_duration_seconds_sum 145.2
http_request_duration_seconds_count 1000
```

All of these are counters, so you query them with `rate()` first, exactly like any other counter.

## The 95th percentile with histogram_quantile

```promql
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))
```

Read it from the inside out:

1. `rate(...[5m])` turns each bucket counter into observations per second over the last five minutes.
2. `sum by (le)` adds the buckets of all instances together, one series per bucket boundary.
3. `histogram_quantile(0.95, ...)` finds the value below which 95% of observations fall.

The first argument is the quantile, between 0 and 1: 0.95 is the 95th percentile, 0.99 the 99th. A value above 1, such as 95, returns `+Inf`. **Keep `le` in the `by` clause.** The function needs the `le` label to know which bucket is which. If you write `sum by (job)`, the `le` label disappears and the function has nothing to work with, so the result is empty. To get one percentile per handler, keep both: `sum by (le, handler)`.

## How the estimate works

Prometheus does not store each request, only bucket counts. So `histogram_quantile` estimates. It finds the bucket the quantile falls into and assumes the observations are spread evenly inside it, which is **linear interpolation**.

Worked example, using per-second rates for the buckets 0.1, 0.3, 0.5, 1 and +Inf:

| Bucket `le` | Requests per second (cumulative) |
|---|---|
| 0.1 | 60 |
| 0.3 | 85 |
| 0.5 | 96 |
| 1 | 99 |
| +Inf | 100 |

The 95th percentile is request number 95 out of 100. The `le="0.3"` bucket holds 85, the `le="0.5"` bucket holds 96, so the answer lies between 0.3 and 0.5 seconds. Request 95 is 10 of the 11 requests in that bucket, so Prometheus returns 0.3 + (10/11 × 0.2), about **0.48 seconds**. The real value could be anywhere from 0.3 to 0.5.

This is why **bucket boundaries decide accuracy**. Put boundaries close together around the values you care about, such as your latency target. If the quantile lands in the highest bucket, the function returns the upper bound of the second-highest bucket, because +Inf has no upper bound to interpolate towards.

## Averages and "share under a threshold"

You don't need buckets for an average. Divide the rate of the sum by the rate of the count:

```promql
rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m])
```

To know what share of requests finished within 0.3 seconds, divide one bucket by the count:

```promql
rate(http_request_duration_seconds_bucket{le="0.3"}[5m]) / rate(http_request_duration_seconds_count[5m])
```

With the table above, that is 85 / 100 = 0.85. This ratio is a common **service level indicator (SLI)**. It only works for a threshold that is an existing bucket boundary. Add `sum by (job)` around both sides to see it per job.

Prometheus 3 stores `le` values in a float form, so a bucket exposed as `le="1"` is stored as `le="1.0"`. Selectors such as `{le="1"}` from older Prometheus 2 material no longer match.

## Native histograms

Native histograms store all buckets inside one series with a composite sample, with no `_bucket` series and no `le` label. Prometheus 3 has to be told to scrape them (the `scrape_native_histograms` setting). The query gets simpler:

```promql
histogram_quantile(0.95, sum(rate(http_request_duration_seconds[5m])))
```

Helper functions read the parts: `histogram_count()`, `histogram_sum()`, `histogram_avg()` and `histogram_fraction(0, 0.3, ...)` for the share of observations between two values.

## Try it

1. Open the Query page of any Prometheus server.
2. Run `prometheus_http_request_duration_seconds_bucket` and look at the `le` values of one handler. Check that `le="+Inf"` equals `prometheus_http_request_duration_seconds_count`.
3. Run `histogram_quantile(0.9, sum by (le, handler) (rate(prometheus_http_request_duration_seconds_bucket[5m])))` on the Graph tab.
4. Run the same query with `sum by (handler)` and see that it returns nothing.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- The correct classic form is `histogram_quantile(φ, sum by (le) (rate(x_bucket[5m])))`: rate first, then sum, and `le` kept.
- The quantile argument is between 0 and 1: 0.95, not 95.
- Average latency is `rate(x_sum) / rate(x_count)`, and it needs no buckets.
- `le="+Inf"` always equals `_count`; buckets are cumulative.
- The result is an estimate whose error depends on the width of the bucket it falls in.

## Key terms

- **Bucket**: a counter of observations less than or equal to its `le` bound.
- **Cumulative**: each bucket includes all smaller buckets.
- **Quantile / percentile**: the value below which a given share of observations fall (0.95 = 95th percentile).
- **Linear interpolation**: estimating a value inside a bucket by assuming an even spread.
- **Native histogram**: a histogram stored as one series with composite samples.
