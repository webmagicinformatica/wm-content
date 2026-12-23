# Rapid review: observability concepts and Prometheus fundamentals

The exam is a week away, and you want one page that holds the facts of the first two domains: Observability Concepts (18%) and Prometheus Fundamentals (20%). Together they are almost two fifths of the exam, and many of their questions test a default value, a definition or the right tool for a situation. Read this page as a cheat sheet, then test yourself with the questions at the end.

## Signals and collection

| Signal | What it is | Best for |
|---|---|---|
| Metrics | Numbers sampled over time, with labels | Trends, dashboards, alerts |
| Logs | Timestamped records of single events | The detail of one event |
| Traces | The path of one request across services, made of spans | Where the time went |

- **Monitoring** watches known failure modes with predefined checks. **Observability** is being able to ask new questions from a system's outputs.
- **Pull** (Prometheus): the server scrapes each target's `/metrics` endpoint. If a scrape fails, `up` is 0, so a dead target is noticed.
- **Push** suits short-lived jobs and targets the server can't reach. In the Prometheus world: the Pushgateway for service-level batch jobs, remote write and the OTLP receiver for sending data in.
- **Service discovery** asks a source of truth (Kubernetes, a cloud API, DNS, Consul, a file) for the current targets, so new instances are monitored without a config change.

## SLIs, SLOs and error budgets

- **SLI**: a measured ratio of good events to valid events, such as requests served without a 5xx.
- **SLO**: the target for an SLI over a window, such as 99.9% over 30 days.
- **SLA**: a contract with customers, with consequences such as credits. SLOs are internal and stricter.
- **Error budget**: 100% minus the SLO. For 99.9% over 30 days: 0.1% of 43,200 minutes is **43.2 minutes** of full outage.

## Architecture and data flow

Targets (instrumented apps and exporters) expose `/metrics`. Service discovery tells the Prometheus server what to scrape. The server's retrieval part scrapes, the local TSDB stores, and the HTTP server answers PromQL queries for the UI, Grafana and the API. Rule evaluation runs recording and alerting rules; alerts go to **Alertmanager**, which deduplicates, groups, routes and notifies. Short-lived jobs push to the **Pushgateway**, which Prometheus scrapes.

## Data model, cardinality and exposition

- A **time series** is identified by its metric name plus its full set of labels. Change any label value and you get a new series.
- The name is the label `__name__`: `http_requests_total{method="GET"}` equals `{__name__="http_requests_total", method="GET"}`.
- A **sample** is a float64 value (or a native histogram) with a millisecond timestamp.
- Prometheus adds `job` and `instance` at scrape time.
- **Cardinality** is the number of unique series. Every label multiplies it, so user ids, request ids or full URLs as labels are dangerous.
- The text format has `# HELP` and `# TYPE` lines, then `name{labels} value`. A histogram shows `_bucket{le="..."}` lines up to `le="+Inf"`, plus `_sum` and `_count`.

## Configuration, defaults and relabeling

```yaml
global:
  scrape_interval: 1m       # default
  scrape_timeout: 10s       # default
  evaluation_interval: 1m   # default
```

| Default | Value |
|---|---|
| Scrape interval | 1m |
| Scrape timeout | 10s |
| Evaluation interval | 1m |
| Local retention (`--storage.tsdb.retention.time`) | 15d |
| Lookback delta | 5m |

Storage path, retention and the listen address are command-line flags. Check a file with `promtool check config`, and reload with a SIGHUP or `POST /-/reload` (needs `--web.enable-lifecycle`).

Relabeling phases: `relabel_configs` before the scrape (targets and their labels), `metric_relabel_configs` after the scrape (samples), `alert_relabel_configs` before alerts are sent, `write_relabel_configs` before remote write. Regexes are fully anchored.

## Limitations and the standard answers

| Limitation | Standard answer |
|---|---|
| Not for 100% accuracy such as per-request billing | Use another system for billing data |
| Not for logs, traces or high-cardinality data | Logs and tracing tools |
| Single server, local disk, not clustered | Two identical servers for HA; Alertmanager deduplicates |
| No global view across servers | Federation (`/federate`) for aggregated series |
| No long-term durable storage | Remote write to Thanos, Cortex, Mimir and others |
| Only scrapes and forwards needed | Agent mode (`--agent`) |

## Rapid-fire recap

1. Which signal shows which service made a request slow? **Traces.**
2. Why does pull reveal a dead target? **The scrape fails and `up` becomes 0.**
3. 99.9% over 30 days allows how much full outage? **About 43 minutes.**
4. Which component groups and routes alerts? **Alertmanager.**
5. What identifies a series? **Metric name plus all labels.**
6. Which labels are added at scrape time? **`job` and `instance`.**
7. Default scrape interval and timeout? **1m and 10s.**
8. Default retention? **15 days.**
9. Which relabeling phase can drop samples after a scrape? **`metric_relabel_configs`.**
10. How do you get HA for Prometheus? **Run two identical servers; Alertmanager deduplicates their alerts.**

## Try it

1. Cover the answers above and answer all ten aloud.
2. In your lab, open **Status > Configuration** and find the default `scrape_timeout` filled in.
3. Note any question you missed and reread that topic.

## Exam tips

- Learn the defaults as a set: 1m scrape, 10s timeout, 1m evaluation, 15d retention, 5m lookback.
- "A target died and nobody noticed" points to pull and `up`; "a five-second cron job" points to the Pushgateway.
- `relabel_configs` work on targets, `metric_relabel_configs` on samples.
- For HA, run two identical Prometheus servers that scrape the same targets, not a load-balanced cluster sharing one database.

## Key terms

- **Lookback delta**: how far back an instant query looks for the latest sample (5m by default).
- **Federation**: one Prometheus scraping selected series from another's `/federate` endpoint.
- **Remote write**: sending samples to another system as they are ingested.
