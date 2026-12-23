# Metrics: counters, gauges, histograms and the RED and USE methods

You have just put a new web service and the server it runs on into production. You could measure hundreds of things. Which ones tell you that users are happy, and which ones warn you before the server runs out of room? And once you know what to measure, what kind of number should each value be?

## What a metric is

A **metric** is a numeric measurement sampled over time. Each sample is a value with a timestamp. **Labels** are key-value pairs that describe where the value came from, for example `method="GET"`, `code="500"` or `instance="web-1"`. One metric name with different label values gives you many separate series that you can filter and add up.

Metrics are aggregated numbers, so they are cheap to store and fast to query, even over months. A count of requests takes the same space whether you served ten requests or ten million. The price is detail: a metric cannot tell you about one individual request. For that you need a log or a trace.

## The four metric types

| Type | Behaviour | Good for | Example |
|---|---|---|---|
| **Counter** | Only goes up; resets to zero when the process restarts | Things that happen: requests, errors, bytes sent | `http_requests_total` |
| **Gauge** | Goes up and down | Current state: memory in use, queue length, temperature | `queue_length` |
| **Histogram** | Counts observations in buckets, plus a sum and a count | Distributions such as request durations or response sizes | `http_request_duration_seconds` |
| **Summary** | Calculates quantiles (such as the 95th percentile) in the client | Quantiles for one process when you cannot use buckets | `rpc_duration_seconds` |

A few rules of thumb:

- You almost never care about a counter's raw value. You care how fast it grows, so you query its rate. Query functions such as `rate()` handle the reset to zero after a restart.
- If a value can go down, it is a gauge. "Requests in progress" is a gauge; "requests served" is a counter.
- Prefer a histogram over a summary for latency. Histogram buckets from many instances can be added together and then turned into a percentile on the server. Quantiles already calculated in each client cannot be combined correctly.

## What to measure: RED for services

The **RED method**, described by Tom Wilkie, covers request-driven services such as APIs and websites:

- **Rate**: requests per second.
- **Errors**: failed requests per second, or the share of requests that fail.
- **Duration**: how long requests take, as a distribution.

RED measures what users feel. Rate and errors come from counters; duration comes from a histogram.

## What to measure: USE for resources

The **USE method**, described by Brendan Gregg, covers resources such as CPU, memory, disks and network links:

- **Utilization**: how busy the resource is, such as CPU at 70%.
- **Saturation**: work that is waiting, such as a run queue or swap activity.
- **Errors**: error events, such as disk read errors or dropped packets.

USE helps you find the bottleneck when a server struggles. Utilization and saturation are usually gauges; errors are counters.

## The four golden signals

The Google SRE book names four golden signals for a user-facing system: **latency**, **traffic**, **errors** and **saturation**. They overlap with RED (latency is duration, traffic is rate) and add saturation: how full your service is. If you can measure only four things, measure these.

## Worked example

Here are the three common types in the text format that many monitoring systems scrape:

```text
# TYPE http_requests_total counter
http_requests_total{method="GET",code="200"} 1027

# TYPE queue_length gauge
queue_length 42

# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{le="0.1"} 800
http_request_duration_seconds_bucket{le="0.5"} 990
http_request_duration_seconds_bucket{le="+Inf"} 1027
http_request_duration_seconds_sum 61.4
http_request_duration_seconds_count 1027
```

- The counter has served 1,027 successful GET requests since the process started.
- The gauge says 42 items are waiting right now.
- The histogram buckets are cumulative: 800 requests took 0.1 seconds or less, 990 took 0.5 seconds or less, and all 1,027 fall in the `+Inf` bucket. `le` means "less than or equal to". The sum and count let you work out the average: 61.4 divided by 1,027 is about 0.06 seconds.

## Try it

1. Pick one service and the server it runs on.
2. Write the RED metrics for the service and the USE metrics for the server.
3. Next to each one, write counter, gauge or histogram.
4. Check your list: every "per second" value should start from a counter, and every "right now" value should be a gauge.

## Exam tips

- A counter only increases and resets to zero on restart; anything that can decrease is a gauge.
- Histograms are aggregatable across instances; summary quantiles are not.
- Histogram buckets are cumulative and labelled `le`; the `+Inf` bucket equals the `_count`.
- RED is for services (rate, errors, duration); USE is for resources (utilization, saturation, errors); the golden signals are latency, traffic, errors and saturation.

## Key terms

- **Metric**: a number sampled over time, identified by a name and labels.
- **Label**: a key-value pair that describes a series, such as `code="500"`.
- **Counter**, **gauge**, **histogram**, **summary**: the four common metric types.
- **Quantile**: the value below which a given share of observations fall, such as the 95th percentile.
- **Saturation**: how much work is waiting because a resource is full.
