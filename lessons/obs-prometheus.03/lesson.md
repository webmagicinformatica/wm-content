# The exposition format: reading a /metrics page

A scrape target is down and you want to know whether the problem is the application or Prometheus. The quickest check is to open the target's `/metrics` page yourself. What comes back is plain text, and once you can read it you can see every metric, its type, its labels and its current value in a few seconds.

## What the exposition format is

The **exposition format** is the way a target presents its metrics to Prometheus. The classic Prometheus **text format** is line-based UTF-8 text, served with the content type `text/plain; version=0.0.4`. Every client library and exporter can produce it, and you can read it with a browser or `curl`.

There are three kinds of line:

| Line | Example | Meaning |
|---|---|---|
| `# HELP` | `# HELP queue_length Jobs waiting in the queue.` | A description of the metric |
| `# TYPE` | `# TYPE queue_length gauge` | The metric type |
| Sample | `queue_length 12` | A metric name, optional labels, a value and an optional timestamp |

Other lines that start with `#` are comments, and empty lines are ignored.

A sample line has this shape:

```text
metric_name{label="value",other="value"} 42 1767000000000
```

- The labels in braces are optional.
- The value is a floating-point number. `NaN`, `+Inf` and `-Inf` are allowed.
- The timestamp is optional, in milliseconds since the Unix epoch.

## TYPE values

The `# TYPE` line takes one of five values: `counter`, `gauge`, `histogram`, `summary` or `untyped`. A metric with no TYPE line is treated as untyped. There is at most one TYPE line per metric, and it comes before that metric's first sample.

## A sample page

```text
# HELP http_requests_total Total HTTP requests handled.
# TYPE http_requests_total counter
http_requests_total{method="GET",code="200"} 1027
http_requests_total{method="POST",code="500"} 3
# HELP queue_length Jobs waiting in the queue.
# TYPE queue_length gauge
queue_length 12
# HELP http_request_duration_seconds Request latency.
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{le="0.1"} 800
http_request_duration_seconds_bucket{le="0.5"} 1010
http_request_duration_seconds_bucket{le="+Inf"} 1030
http_request_duration_seconds_sum 61.7
http_request_duration_seconds_count 1030
```

Read it from the top:

- `http_requests_total` is a **counter** with two series, one per label combination.
- `queue_length` is a **gauge** with one series and no labels.
- `http_request_duration_seconds` is a **histogram**, and one histogram becomes several lines.

## How histograms and summaries appear

A histogram exposes three kinds of line:

- `_bucket{le="..."}`: how many observations were **less than or equal to** each upper bound. Buckets are cumulative, so each one includes the ones below it.
- `_bucket{le="+Inf"}`: the bucket that holds every observation. Its value always equals `_count`.
- `_sum`: the total of all observed values, and `_count`: how many observations there were.

In the page above, 800 requests took 0.1 seconds or less, 1,010 took 0.5 seconds or less, and all 1,030 are in the `+Inf` bucket.

A summary has `_sum` and `_count` too, but instead of buckets it exposes precalculated quantiles with a `quantile` label:

```text
rpc_duration_seconds{quantile="0.5"} 0.052
rpc_duration_seconds{quantile="0.99"} 0.31
rpc_duration_seconds_sum 1830.4
rpc_duration_seconds_count 27000
```

## Escaping and timestamps

In label values, three characters must be escaped: a backslash as `\\`, a double quote as `\"` and a line feed as `\n`. In HELP text, backslash and line feed are escaped.

Explicit timestamps are rarely used. Normally a target leaves them out and Prometheus uses the time of the scrape. Exposing your own timestamps changes how Prometheus handles staleness and can hide problems, so leave them out unless you have a specific reason, such as federation.

## OpenMetrics and content negotiation

**OpenMetrics** is a standard, developed under the CNCF, that grew out of the Prometheus text format. It looks almost the same, with a few differences:

- A counter's TYPE line names the family without `_total`, and its samples carry the `_total` suffix.
- A counter can have a `_created` sample with the time the counter started.
- The page must end with a `# EOF` line.
- Samples can carry **exemplars**, such as a trace ID attached to a histogram bucket.

Prometheus chooses the format through **content negotiation**. It sends an `Accept` header listing the formats it understands, and the target replies with the best one it supports and a matching `Content-Type` header. Prometheus 3 is stricter here than 2.x: a missing or invalid `Content-Type` makes the scrape fail unless you set a fallback protocol in the scrape configuration.

## Checking a page by hand

```bash
curl -s http://localhost:9100/metrics | head -20
curl -s http://localhost:9100/metrics | promtool check metrics
```

The first command shows the top of the page. The second runs `promtool`'s linter on the page and reports problems such as a counter without `_total` or a missing HELP line. No output means no problems.

## Try it

1. Start a node exporter: `docker run -d --name ne -p 9100:9100 prom/node-exporter:v1.13.1`.
2. Run `curl -s localhost:9100/metrics | grep -A3 '^# HELP node_load1 '` and read the HELP, TYPE and sample lines.
3. Find a counter: `curl -s localhost:9100/metrics | grep '^# TYPE.*counter' | head -5`.
4. Clean up: `docker rm -f ne`.

## Exam tips

- `# HELP` gives the description and `# TYPE` gives one of counter, gauge, histogram, summary or untyped.
- A histogram exposes `_bucket` lines with an `le` label (including `le="+Inf"`), plus `_sum` and `_count`. Buckets are cumulative.
- A summary exposes `quantile` labels, plus `_sum` and `_count`.
- OpenMetrics ends with `# EOF`, uses `_total` on counter samples and supports exemplars.
- The optional value after the sample value is a timestamp in milliseconds.

## Key terms

- **Exposition format**: how a target presents metrics to Prometheus.
- **HELP / TYPE lines**: metadata comments that describe a metric and give its type.
- **`le`**: "less than or equal", the label on a histogram bucket's upper bound.
- **OpenMetrics**: the standard based on the Prometheus text format.
- **Exemplar**: an example observation, such as a trace ID, attached to a sample.
