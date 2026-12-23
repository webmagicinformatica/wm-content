# Summaries vs histograms: choosing and querying

You run three copies of a web service behind a load balancer. Each copy reports its own 99th percentile latency: 0.2, 0.3 and 1.4 seconds. Your manager asks for one number: "What is the p99 for the whole service?" If each copy reports a summary, there is no correct way to answer. If each copy reports a histogram, it is one query. That difference decides which metric type you should choose.

## Two ways to measure a distribution

Both types track observations such as request durations or response sizes. Both expose a `_sum` series (total of all observed values) and a `_count` series (number of observations). They differ in where the quantiles are calculated.

**Summary.** The client library calculates the quantiles inside your application, over a sliding time window, and exposes them directly:

```text
http_request_duration_seconds{quantile="0.5"} 0.052
http_request_duration_seconds{quantile="0.99"} 0.31
http_request_duration_seconds_sum 1843.6
http_request_duration_seconds_count 29170
```

You pick the quantiles (0.5, 0.99) and the window when you write the code. You can't calculate a different quantile or a different window later.

**Histogram.** The application only counts observations into buckets. Prometheus calculates quantiles at query time with `histogram_quantile`, so you can ask for any quantile later. The price is that someone must choose good bucket boundaries, because the estimate is only as accurate as the bucket it falls in. Native histograms reduce that work, because their buckets are chosen automatically from a resolution setting.

## Why summary quantiles can't be aggregated

A quantile is a position in a sorted list of observations. You can't rebuild that list from three finished percentiles. Averaging them gives a number that doesn't describe any real request:

```promql
# Wrong: this average is statistically meaningless
avg(http_request_duration_seconds{quantile="0.99"})
```

The copy reporting 1.4 seconds might serve almost no traffic, or almost all of it. The average can't tell. Summing quantiles is just as wrong. A dashboard panel that shows the average of every instance's p99 is a common mistake: it looks reasonable and means nothing. The Prometheus documentation is direct about it: summaries are not aggregatable across instances.

Histograms do aggregate, because bucket counters can be added. Sum the bucket rates of all copies, then take the quantile once:

```promql
histogram_quantile(0.99, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))
```

That returns one valid estimate of the 99th percentile for the whole service. For this to work, every copy must use the same bucket boundaries.

## What works for both: the average

Both types expose `_sum` and `_count`, and both are counters. So the average works the same way for a summary or a classic histogram, and it aggregates safely, because you add sums and counts before you divide:

```promql
sum(rate(http_request_duration_seconds_sum[5m]))
/
sum(rate(http_request_duration_seconds_count[5m]))
```

Some client libraries, such as the Python one, expose a summary with only `_sum` and `_count` and no quantiles. That is still useful for averages and rates.

## Querying a summary correctly

To read the quantile a single instance reports, select it by label, with no `rate()`, because the quantile series is a gauge-like value, not a counter:

```promql
http_request_duration_seconds{quantile="0.99", instance="web-1:8080"}
```

Prometheus 3 stores `quantile` values in float form, like `le`, so match the value as it is stored, for example `quantile="0.99"`.

## How to choose

The rule of thumb from the Prometheus documentation:

1. If you can use native histograms, use them with a resolution that matches the accuracy you need.
2. If you need to aggregate across instances, use a classic histogram.
3. Only if aggregation isn't needed should you consider a summary, for example when one process needs a very accurate quantile and you know in advance which quantile you want.

| | Summary | Classic histogram |
|---|---|---|
| Quantiles calculated | In the client, over a sliding window | On the server, at query time |
| Choose later? | No: quantiles and window fixed in code | Yes: any quantile, any window |
| Aggregate instances | Not possible | Yes, with `sum by (le)` |
| Accuracy | Configurable, generally very low error | Limited by bucket width |
| Cost | Work in the client for every observation | One series per bucket on the server |

The cost row matters at scale. A summary makes each observation more expensive in your application. A classic histogram makes observations cheap, but each bucket is its own series, multiplied by every label combination, so ten buckets across many paths and instances add up quickly in Prometheus. Keep the bucket list short and the labels few.

## Try it

1. Open the Query page of a Prometheus server.
2. Run `go_gc_duration_seconds`. It is a summary exposed by many Go programs, including Prometheus itself. Read its `quantile` labels.
3. Run `prometheus_http_request_duration_seconds_bucket` and compare: buckets instead of quantiles.
4. Calculate the average for both with `rate(..._sum[5m]) / rate(..._count[5m])`.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- Summary quantiles are calculated in the client and can't be aggregated; `avg()` of p99 values is a classic wrong answer.
- Histograms aggregate across instances with `sum by (le)` before `histogram_quantile`.
- Both types expose `_sum` and `_count`, so average latency works for both.
- With a summary, the quantiles and the sliding window are fixed at instrumentation time.
- A histogram's cost is on the server (series per bucket); a summary's cost is in the client.

## Key terms

- **Summary**: a metric type whose client calculates quantiles over a sliding window.
- **Histogram**: a metric type that counts observations into buckets; quantiles are calculated in PromQL.
- **Sliding window**: the recent period of observations a summary's quantiles describe.
- **Aggregation**: combining series from several instances into one result.
