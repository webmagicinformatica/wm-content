# Rapid review: instrumentation, exporters, alerting and dashboards

Instrumentation and Exporters (16%) and Alerting and Dashboarding (18%) together make up about a third of the exam. Their questions are full of exact names: a client library method, a suffix, an Alertmanager timer, a Grafana variable. This page is the second cheat sheet: read it in one pass, then check yourself against the tips at the end.

## Client libraries and metric types

The pattern is always the same: create a metric once with a name, help text and label names; update it in code; expose it over HTTP. In the Python `prometheus_client` library:

```python
from prometheus_client import Counter, Gauge, Histogram, start_http_server

REQUESTS = Counter("shop_requests_total", "Requests served", ["path", "code"])
IN_PROGRESS = Gauge("shop_in_progress_requests", "Requests being served")
LATENCY = Histogram("shop_request_duration_seconds", "Request duration", ["path"])

start_http_server(8000)
REQUESTS.labels(path="/", code="200").inc()
IN_PROGRESS.inc()
with LATENCY.labels(path="/").time():
    pass  # handle the request
IN_PROGRESS.dec()
```

| Type | Methods | Query with |
|---|---|---|
| Counter | `inc()` | `rate()`, `increase()` |
| Gauge | `set()`, `inc()`, `dec()`, `set_to_current_time()` | As is, `*_over_time`, `deriv()` |
| Histogram | `observe()`, `time()` | `histogram_quantile()`, `_sum` / `_count` |
| Summary | `observe()`, `time()` | Pre-computed quantiles; can't be aggregated |

The default registry also exports process metrics such as `process_cpu_seconds_total`. Initialise label combinations you know about, so they show 0 instead of being missing.

## What to instrument

- **Online services**: requests, errors, duration (RED), and requests in progress.
- **Offline processing** (queues, pipelines): items in and out, queue length, processing time, last processed timestamp.
- **Batch jobs**: last success timestamp, duration, records processed. Short-lived jobs push to the Pushgateway.

## Naming and units

- `snake_case` with an application prefix: `shop_http_requests_total`.
- Base units: seconds, bytes, ratios from 0 to 1. Not milliseconds, not percent.
- Suffixes: `_total` for counters, `_seconds` or `_bytes` for units, `_info` for info metrics (value 1), `_timestamp_seconds` for timestamps. `_bucket`, `_sum` and `_count` belong to histograms and summaries.
- Label values never go into the metric name: `http_requests_total{method="GET"}`, not `http_requests_get_total`.

## Exporters, blackbox and the Pushgateway

- An **exporter** translates another system's statistics into metrics on each scrape. The node exporter covers Linux hosts; its textfile collector picks up values that cron jobs write to files.
- The **blackbox exporter** probes from the outside (HTTP, TCP, DNS, ICMP). The multi-target pattern relabels `__address__` into `__param_target`, copies `__param_target` into `instance`, and points `__address__` at the exporter. Watch `probe_success`.
- The **Pushgateway** caches metrics pushed by service-level batch jobs. Scrape it with `honor_labels: true` so the pushed `job` and `instance` labels are kept. Pushed metrics never expire until deleted, and there is no `up` per job, so it is not a general push model.

## Alerting rules

```yaml
groups:
  - name: availability
    rules:
      - alert: InstanceDown
        expr: up == 0
        for: 5m
        keep_firing_for: 2m
        labels:
          severity: page
        annotations:
          summary: "{{ $labels.instance }} is down"
```

- States: **inactive**, **pending** (true, but `for` hasn't passed), **firing**.
- `keep_firing_for` keeps an alert firing for a while after the condition clears, which avoids flapping.
- Annotations use templates such as `{{ $labels.instance }}` and `{{ $value }}`.

## Alertmanager

| Setting | Default | What it controls |
|---|---|---|
| `group_wait` | 30s | Wait before the first notification of a new group |
| `group_interval` | 5m | Wait before notifying about new alerts in an existing group |
| `repeat_interval` | 4h | Wait before re-sending a notification that hasn't changed |

- The **routing tree** matches alerts on labels, top-down; the first matching child wins unless `continue: true` is set.
- **Inhibition**: a firing source alert mutes matching target alerts (a cluster-down alert mutes its instance alerts). Configured in `inhibit_rules`.
- **Silences**: time-limited mutes created in the UI or with `amtool`, with matchers and a comment.
- Time intervals (`mute_time_intervals`, `active_time_intervals`) mute routes on a schedule.
- **HA**: run several Alertmanagers as a cluster and let Prometheus send to all of them. Never load-balance between them.

## Dashboards and SLO alerts

- Grafana: add a Prometheus data source by URL, then panels (time series, stat, gauge, table, heatmap for histograms).
- Variables: `label_values(up, job)`; use multi-value variables with `=~"$instance"`.
- `$__rate_interval` picks a safe range for `rate()` from the scrape interval and the panel step.
- Alert on symptoms users feel, and only page for urgent, actionable problems.
- **Burn rate**: how fast the error budget is spent; 1 spends exactly the budget over the SLO window. A common page fires when the burn rate exceeds 14.4 over both 1 hour and 5 minutes.

## Try it

1. Cover the tables and write down the three Alertmanager defaults.
2. Name the three relabel steps of the blackbox multi-target pattern.
3. Write an alerting rule from memory with `for`, `labels` and one annotation, then check it with `promtool check rules`.

## Exam tips

- `group_wait` 30s, `group_interval` 5m, `repeat_interval` 4h.
- A silence is created by a person for a time; an inhibition is a rule triggered by another alert.
- `honor_labels: true` belongs on the Pushgateway scrape job.
- Base units only: `_seconds`, `_bytes`, ratios 0 to 1; counters end in `_total`.
- Pending means the expression is true but the `for` duration hasn't passed yet.

## Key terms

- **Receiver**: where Alertmanager sends a notification (email, chat, pager, webhook).
- **Inhibition**: muting alerts because a related, more important alert is firing.
- **Burn rate**: the speed at which an SLO's error budget is used up.
