# Exporters: node exporter and the exporter ecosystem

You want CPU and disk numbers from a Linux server, and connection counts from a database. You can't add a client library to the Linux kernel or to the database server. Prometheus still monitors them, through small programs called exporters.

## What an exporter is

An **exporter** is a program that runs beside a system you cannot instrument directly. When Prometheus scrapes it, the exporter asks that system for its current statistics, translates them into Prometheus metrics, and returns them on its own `/metrics` page.

```text
Prometheus --scrape--> exporter --asks--> the system (kernel, database, proxy)
```

The system itself needs no change. The exporter speaks whatever the system speaks (files in `/proc`, a SQL query, a status page) and Prometheus only ever sees the familiar text format.

## The node exporter

The **node exporter** is the standard exporter for Linux and other Unix hosts. It listens on port 9100 and exposes hardware and operating system metrics:

| Area | Example metrics |
|---|---|
| CPU | `node_cpu_seconds_total` by `cpu` and `mode` |
| Memory | `node_memory_MemAvailable_bytes`, `node_memory_MemTotal_bytes` |
| Filesystems | `node_filesystem_avail_bytes` by `mountpoint` |
| Network | `node_network_receive_bytes_total` by `device` |
| Load | `node_load1`, `node_load5`, `node_load15` |

Its work is split into **collectors**. Most are on by default. You turn one on with a `--collector.<name>` flag and off with `--no-collector.<name>`. The node exporter's README lists which collectors are on by default.

### The textfile collector

The **textfile collector** reads `*.prom` files from a directory you choose with `--collector.textfile.directory`. Any script can write metrics there in the text format, and they appear on the node exporter's page. This suits values that belong to the host, such as the result of a cron job:

```bash
cat > /var/lib/node_exporter/textfile/backup.prom.tmp <<'EOF'
backup_last_success_timestamp_seconds 1767000000
EOF
mv /var/lib/node_exporter/textfile/backup.prom.tmp /var/lib/node_exporter/textfile/backup.prom
```

Write to a temporary file and rename it, so the node exporter never reads a half-written file.

## The exporter ecosystem

There are exporters for most common systems. Some are maintained by the Prometheus project, many by the community or the vendor. A few you will meet often:

- **Databases**: the MySQL exporter (`mysqld_exporter`) and the PostgreSQL exporter (`postgres_exporter`), Redis.
- **Messaging**: Kafka.
- **Proxies**: HAProxy.
- **Java applications**: the JMX exporter, which turns JMX MBeans into metrics.
- **Windows**: the Windows exporter, the counterpart of the node exporter.
- **Kubernetes**: cAdvisor for container resource use, and kube-state-metrics for the state of Kubernetes objects such as deployments and pods.

The Prometheus documentation keeps a list on its "Exporters and integrations" page. The project's wiki keeps a list of **default port allocations**, so each exporter has its own port (9100 for the node exporter, for example) and they can run side by side.

## Where exporters run

The guidance is **one exporter per instance**, running next to the application it watches, often on the same host or as a sidecar container. Then:

- the exporter's `up` metric tells you about that one instance;
- network trouble between Prometheus and one host affects only that host's metrics;
- you add the exporter as one more target in service discovery.

## When you don't need an exporter

Many modern applications expose `/metrics` themselves. Kubernetes components, etcd and Traefik all do. Prometheus also exposes its own metrics. For these you add a scrape job and you are done. Check an application's documentation for a native Prometheus endpoint before you install an exporter.

## Writing your own exporter

If no exporter exists, you can write one with a client library. The rules from the "Writing exporters" guide:

- **Collect on each scrape.** Fetch fresh values when Prometheus asks, rather than on your own timer.
- **Use the right types.** A counter in the source system is a counter in Prometheus; a current level is a gauge.
- **Don't cache stale values.** If the source cannot be reached, return an error metric or fail the scrape. Old numbers that look current are worse than no numbers.

In Python, a custom collector builds its metrics inside `collect()`, which runs on every scrape:

```python
from prometheus_client.core import GaugeMetricFamily, REGISTRY

class QueueCollector:
    def collect(self):
        g = GaugeMetricFamily("myqueue_messages", "Messages waiting.", labels=["queue"])
        for name, depth in read_queue_depths():
            g.add_metric([name], depth)
        yield g

REGISTRY.register(QueueCollector())
```

## Try it

1. Run a node exporter with Docker: `docker run -d --name ne -p 9100:9100 prom/node-exporter:v1.13.1`.
2. Run `curl -s localhost:9100/metrics | grep ^node_load` and read the load averages.
3. Search the output for `node_cpu_seconds_total` and count the `mode` values.
4. Clean up with `docker rm -f ne`.

## Exam tips

- An exporter translates another system's statistics into Prometheus metrics when it is scraped.
- The node exporter covers host metrics; its textfile collector adds custom values from `*.prom` files.
- Run one exporter per instance, beside the application.
- Applications with a native `/metrics` endpoint need no exporter.

## Key terms

- **Exporter**: a program that exposes another system's statistics as Prometheus metrics.
- **Collector**: one part of an exporter that gathers one group of metrics.
- **Textfile collector**: the node exporter collector that reads metrics from files.
- **Native instrumentation**: an application exposing its own `/metrics` endpoint.
