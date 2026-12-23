# Naming metrics and labels: units, suffixes and base units

You open a dashboard someone else built and find three metrics: `requestLatencyMs`, `http_requests_get_count` and `disk_percent`. Is the latency an average or a total? Are there other methods besides GET? Is the disk number 0 to 100 or 0 to 1? Good names answer these questions without anyone reading the code. Prometheus has a naming guide, and following it makes your metrics easy to find, safe to aggregate and hard to misread.

## The shape of a good name

A metric name is written in `snake_case`: lowercase words joined by underscores. It is built from parts:

```text
myapp_http_request_duration_seconds
  |       |                 |
prefix  what is measured   unit
```

- **A single-word prefix**, sometimes called the namespace, says which application or domain the metric belongs to: `myapp_`, `process_`, `node_`, `prometheus_`.
- **The middle** says what is measured, from general to specific.
- **The unit** comes at the end, in the plural, when the metric has one.

Keep one unit and one quantity per metric. Never mix seconds and milliseconds in one metric, and never mix request size with request duration.

## Base units

Prometheus uses base units, so every metric can be combined and displayed the same way. Grafana and other tools then scale the number for people.

| Quantity | Use | Not |
|---|---|---|
| Time | seconds | milliseconds, minutes |
| Data | bytes | bits, kilobytes, megabytes |
| Length | meters | kilometers |
| Percentage | ratio from 0 to 1 | 0 to 100 |
| Temperature | celsius | |

The unit goes in the name: `_seconds`, `_bytes`, `_meters`, `_ratio`, `_celsius`. A ratio is often named `A_per_B` or ends in `_ratio`, for example `myapp_disk_usage_ratio`. Things you only count, such as connections or requests, are not units and get no unit suffix.

## Suffixes with a meaning

| Suffix | Meaning | Example |
|---|---|---|
| `_total` | A counter. Comes after any unit. | `myapp_http_requests_total`, `process_cpu_seconds_total` |
| `_info` | An info metric: value 1, the facts in labels | `myapp_build_info{version="1.4.2"} 1` |
| `_timestamp_seconds` | A point in time as a Unix timestamp | `myapp_last_success_timestamp_seconds` |
| `_bucket`, `_count`, `_sum` | Series of a histogram or summary | `myapp_request_duration_seconds_bucket` |

The last row is reserved. A histogram called `myapp_request_duration_seconds` produces `_bucket`, `_count` and `_sum` series by itself, so do not give your own metrics names ending in those suffixes. An info metric is useful for joins: you multiply by it with `group_left` to copy a label such as `version` onto other series.

## Labels: dimensions, not names

A label is a dimension of the same measurement: `method`, `code`, `route`, `instance`. Label names follow the same `snake_case` style.

The test the naming guide gives: **`sum()` or `avg()` over all the labels of a metric must make sense.** Summing `myapp_http_requests_total` over every `method` and `code` gives all requests, which is meaningful. If one label value is a queue's capacity and another its current length, the sum means nothing, so those belong in two metrics.

Never put a label value in the metric name. `http_requests_get_total` and `http_requests_post_total` should be one metric with a `method` label. Then you can sum over methods, filter to one, or graph them side by side with one query. And do not repeat the label name in the metric name either.

Keep label values bounded. Each new combination is a new time series, so user IDs or email addresses as label values make the number of series explode.

## UTF-8 names and OpenTelemetry

Prometheus 3 accepts UTF-8 characters in metric and label names by default, for example the dotted names OpenTelemetry uses. In PromQL, a name that is not a classic name goes in quotes inside the braces:

```promql
{"http.server.request.duration", "service.name"="checkout"}
```

When Prometheus receives metrics over OTLP, its `otlp` setting `translation_strategy` decides the name. The default, `UnderscoreEscapingWithSuffixes`, replaces characters such as dots with underscores and adds unit and type suffixes, so an OpenTelemetry duration in seconds becomes a name ending in `_seconds`. Other strategies keep the UTF-8 name. Check the current configuration documentation before you change it, because the names your queries use change with it.

Even with UTF-8 available, the classic style is still the safest choice for metrics you create yourself.

## Worked example

| Before | After | Why |
|---|---|---|
| `requestLatencyMs` | `myapp_request_duration_seconds` (histogram) | prefix, snake_case, base unit |
| `http_requests_get_count` | `myapp_http_requests_total{method="GET"}` | label value out of the name, `_total` for a counter |
| `disk_percent` | `myapp_disk_usage_ratio` | ratio from 0 to 1 |

## Try it

1. Open the `/metrics` page of any exporter or application you run.
2. Find one counter with `_total`, one metric with a unit suffix and one `_info` metric.
3. Look for a name that breaks a rule and write down a better one.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Base units: seconds, bytes, ratios from 0 to 1. Not milliseconds, not percent.
- Counters end in `_total`, after any unit: `_seconds_total`.
- `_info` metrics have the value 1 and carry their facts in labels.
- `_bucket`, `_count` and `_sum` belong to histograms and summaries.
- If summing over a label makes no sense, it should be a separate metric.

## Key terms

- **Namespace (prefix)**: the first word of a metric name, naming the application or domain.
- **Base unit**: the unit Prometheus names prefer, such as seconds or bytes.
- **Info metric**: a metric with the value 1 whose labels carry facts such as a version.
- **Translation strategy**: how Prometheus turns OTLP metric names into Prometheus names.
