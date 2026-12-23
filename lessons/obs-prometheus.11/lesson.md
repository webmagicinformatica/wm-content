# Prometheus limitations: long-term storage, HA, federation and remote write

A finance team asks you to bill customers per API request using Prometheus data. Another team wants a year of history, and a third wants one dashboard across ten clusters. Prometheus can help with two of these, with the right patterns, and should not be used for the first. Knowing where its design stops is as useful as knowing what it does well.

## What Prometheus is not designed for

- **100% accuracy.** If you need every single event counted, such as per-request billing, Prometheus is not a good choice. Scrapes can be missed when a target is slow or restarts, and functions such as `rate()` and `increase()` return estimates from the samples they have.
- **Logs, traces and events.** Prometheus stores numeric time series. Keep individual events in a log system and request paths in a tracing system.
- **High-cardinality data.** Every label value combination is a new series with a memory cost. User ids, email addresses and request ids do not belong in labels.

## A single server on a local disk

One Prometheus server stores its data on its own local disk. There is no built-in clustering, the local storage is not replicated or durable, and each server only knows about the targets it scrapes, so there is no global view across servers. Retention is limited by the size of that one disk. These are deliberate choices that keep each server simple and independent, and the patterns below fill the gaps.

## High availability: run two

For a highly available setup, run **two identical Prometheus servers** with the same configuration, scraping the same targets. If one fails, the other keeps scraping and alerting. Both send their alerts to Alertmanager, which **deduplicates** them, so people get one notification, not two. If each server sets an external label such as `replica` to tell them apart, drop that label with `alert_relabel_configs` so the alerts from both servers are identical. The two servers' data will differ slightly, because they scrape at slightly different moments.

## Federation

With **federation**, one Prometheus server scrapes selected series from others through their `/federate` endpoint. You choose the series with one or more `match[]` selectors, usually aggregated series from recording rules, so the higher-level server stays small:

```yaml
scrape_configs:
  - job_name: federate
    honor_labels: true
    metrics_path: /federate
    params:
      "match[]":
        - '{__name__=~"job:.*"}'
    static_configs:
      - targets: ["prom-eu.example.com:9090", "prom-us.example.com:9090"]
```

`honor_labels: true` keeps the original `job` and `instance` labels from the source servers. Federation suits a global view of aggregated numbers. It is not a way to copy all raw data into one place.

## Remote write and remote read

For long-term, durable storage and a global view of raw data, Prometheus sends samples to another system:

- `remote_write` streams samples as they are ingested to a remote endpoint. `write_relabel_configs` choose what is sent.
- `remote_read` lets PromQL queries also read from that remote system.

Systems that accept remote write include Thanos, Cortex, Grafana Mimir and others. Several of them add a global query view, long retention on object storage and deduplication of HA pairs.

**Agent mode**, started with the `--agent` flag, runs Prometheus as a lightweight forwarder: it scrapes, keeps a write-ahead log and remote-writes, but does not store data for local queries and does not evaluate rules. It suits edge locations and many small clusters that all send to one central store.

## Limits of the pull model

Prometheus pulls, so it must be able to reach every target over the network. Targets behind NAT or a strict firewall need a different path, such as a Prometheus server or agent inside that network that remote-writes out. The Pushgateway is for service-level batch jobs that end before they can be scraped. It is not a general way to turn Prometheus into a push system: it keeps the last pushed value forever and has no `up` series per job.

## Worked example

Choose a pattern for each request from the opening:

| Need | Pattern |
|---|---|
| Per-request billing | not Prometheus; count requests in the billing system or logs |
| Survive one server failing | two identical servers, Alertmanager deduplicates |
| One dashboard of totals across ten clusters | federation of recording-rule series, or remote write to a central store |
| A year of raw history | remote write to a long-term store such as Thanos, Cortex or Mimir |
| Edge sites with no local queries | agent mode with remote write |

## Try it

1. On a test server, open `/federate?match[]=up` in your browser and read the series it returns in the text format.
2. Find `remote_write` on **Status > Configuration**; on a default setup it is empty.
3. Decide, for one service you know, whether it needs HA, federation or remote write, and why.

## Exam tips

- Prometheus is not for 100% accurate counts such as billing; rates are estimates.
- HA means two identical servers scraping the same targets; Alertmanager deduplicates their alerts.
- Federation uses the `/federate` endpoint with `match[]` selectors and `honor_labels: true`.
- Remote write sends samples to long-term storage such as Thanos, Cortex or Mimir; agent mode only scrapes and forwards.
- The Pushgateway is for service-level batch jobs, not a general push model.

## Key terms

- **High availability (HA)**: running two identical servers so one failure loses nothing.
- **Federation**: one Prometheus server scraping selected series from others.
- **Remote write**: streaming samples from Prometheus to another storage system.
- **Agent mode**: a Prometheus that scrapes and remote-writes without local querying or rules.
