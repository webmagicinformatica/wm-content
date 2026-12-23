# Measuring SLOs with PromQL: availability and latency SLIs

Your team has agreed on a target: 99.9% of requests should succeed over 30 days. Good. Now someone asks, "So where are we today, and how much room do we have left?" Without a query, nobody knows. This page turns service level indicators (SLIs) into PromQL, records them as rules, and works out the remaining error budget.

## Quick reminder: SLI, SLO and error budget

- An **SLI** (service level indicator) is a measurement of good behaviour, written as a ratio: **good events / valid events**.
- An **SLO** (service level objective) is the target for that ratio over a window, such as 99.9% over 30 days.
- The **error budget** is what the SLO allows to fail: 100% − 99.9% = 0.1% of valid requests in the window.

Prometheus counters fit this well, because you can count good events and all events and divide the two.

## Availability SLI

For an HTTP service with a counter `http_requests_total` that has a `code` label, a good request is one that did not fail with a server error (a 5xx code). Client errors such as 404 are usually counted as good, because the service did its job.

```promql
sum(rate(http_requests_total{code!~"5.."}[5m]))
/
sum(rate(http_requests_total[5m]))
```

The top line is good requests per second, the bottom line is all requests per second, and the result is a ratio between 0 and 1. An equivalent form is one minus the error ratio:

```promql
1 - (
  sum(rate(http_requests_total{code=~"5.."}[5m]))
  /
  sum(rate(http_requests_total[5m]))
)
```

Add `by (job)` to both sides to get one SLI per service.

## Latency SLI from histogram buckets

A latency SLO says something like "99% of requests finish within 300 ms". A histogram already counts that for you: the bucket with `le="0.3"` counts requests that took 0.3 seconds or less.

```promql
sum(rate(http_request_duration_seconds_bucket{le="0.3"}[5m]))
/
sum(rate(http_request_duration_seconds_count[5m]))
```

This is "requests under the threshold over all requests". Two rules apply:

- The threshold must be **an existing bucket boundary**. If your buckets are 0.25 and 0.5, you cannot measure 0.3 exactly; choose bucket boundaries that match your SLO when you instrument.
- Use the bucket ratio, not `histogram_quantile()`. A quantile is an estimate, and you cannot average quantiles over 30 days. Counts add up correctly.

## Recording rules at short windows

Computing a 30-day ratio from raw counters on every dashboard refresh is slow. Record the SLI at short windows, then build longer windows from the recorded series. Recording rule names follow the `level:metric:operations` convention:

```yaml
groups:
  - name: slo-availability
    rules:
      - record: job:http_requests_good:rate5m
        expr: sum by (job) (rate(http_requests_total{code!~"5.."}[5m]))
      - record: job:http_requests:rate5m
        expr: sum by (job) (rate(http_requests_total[5m]))
      - record: job:sli_availability:ratio_rate5m
        expr: job:http_requests_good:rate5m / job:http_requests:rate5m
```

`job:sli_availability:ratio_rate5m` reads as: aggregated to the `job` level, the availability SLI, a ratio of 5-minute rates. Check the file with `promtool check rules` before you load it.

## SLO compliance over 30 days

Two ways to get the 30-day value from the recorded series:

```promql
# simple: the average of the 5-minute ratios
avg_over_time(job:sli_availability:ratio_rate5m[30d])

# weighted by traffic: sum good and total, then divide
sum_over_time(job:http_requests_good:rate5m[30d])
/
sum_over_time(job:http_requests:rate5m[30d])
```

The first gives every 5-minute window the same weight, so a quiet night counts as much as a busy afternoon. The second sums the rates over the same windows before dividing, so busy periods count for more, which matches "share of requests". Either way, the query needs 30 days of data: the default retention is 15 days, so raise `--storage.tsdb.retention.time` or keep long-term data in remote storage.

## Remaining error budget

With the SLI as a ratio and a target of 0.999:

```promql
100 * (1 - (1 - job:sli_availability:ratio_30d) / (1 - 0.999))
```

Here `job:sli_availability:ratio_30d` would be a recorded version of one of the 30-day queries above. The inner part divides the errors you had by the errors you were allowed.

## Worked example

Over 30 days, a service's availability SLI is 99.95% against a 99.9% SLO.

- Allowed errors: 0.1% of requests.
- Actual errors: 0.05% of requests.
- Budget used: 0.05 / 0.1 = 50%. **Budget remaining: 50%.**

On a dashboard, a gauge panel showing 99.95% with a threshold at 99.9%, next to a stat of "50% budget remaining", tells everyone where things stand in one look. If the SLI dropped to 99.8%, the remaining budget would be −100%: the SLO is broken.

## Tools that generate the rules

Tools such as **Sloth** and **Pyrra** take a short SLO definition and generate the recording rules, and the burn-rate alerting rules, for you.

## Try it

1. On a Prometheus server with an HTTP service, run the availability SLI query in the Query page.
2. Write the three recording rules above into a rules file, check it with `promtool check rules`, and reload Prometheus.
3. Query `job:sli_availability:ratio_rate5m` and compare it with the raw query.
4. Clean up: remove the rules file from your test server if you don't want to keep it.

## Exam tips

- An SLI is a ratio of good events to valid events; counters and `rate()` give you both sides.
- A latency SLI divides one histogram bucket (`le` at your threshold) by `_count`; the threshold must be a bucket boundary.
- Don't average percentiles over time; add up counts instead.
- Recording rule names follow `level:metric:operations`, such as `job:sli_availability:ratio_rate5m`.
- Error budget = 1 − SLO; remaining budget compares actual errors with allowed errors.

## Key terms

- **SLI**: service level indicator, a ratio of good to valid events.
- **SLO**: service level objective, a target for an SLI over a window.
- **Error budget**: the share of events the SLO allows to fail.
- **Recording rule**: a rule that stores a query's result as a new series.
- **Bucket boundary**: a histogram's `le` value, the upper limit of a bucket.
