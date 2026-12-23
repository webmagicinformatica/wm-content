# Prometheus architecture: server, TSDB, exporters, Pushgateway and Alertmanager

A web shop's checkout slows down at 10:00. Within a minute, an engineer gets a message, opens a dashboard and sees the error rate climbing. Several separate pieces did that work: something collected the numbers, something stored them, something checked a rule, something sent the message and something drew the chart. Knowing which piece does which job is the first step to running Prometheus well, and to fixing it when a number goes missing.

## What Prometheus is

Prometheus is an open-source monitoring system and time-series database. It collects numeric measurements (metrics) from the systems you run, stores them with a timestamp, and lets you query, graph and alert on them.

- It is a **CNCF graduated project**, the second project to graduate after Kubernetes.
- It is written in **Go** and ships as **one static binary**, so you can run it on a laptop, a virtual machine or in a container with no other dependencies.
- It **pulls** metrics: the server scrapes each target over HTTP on a schedule.

## The parts of a Prometheus system

| Part | What it does |
|---|---|
| **Targets** | Applications and exporters that expose metrics on an HTTP endpoint, usually `/metrics` |
| **Service discovery** | Tells the server which targets exist right now |
| **Prometheus server** | Scrapes targets, stores samples, evaluates rules, answers queries |
| **Pushgateway** | Holds metrics pushed by short-lived batch jobs so the server can scrape them |
| **Alertmanager** | Receives alerts, deduplicates, groups, routes and sends notifications |
| **Visualisation** | The built-in web UI, Grafana, and anything that calls the HTTP API |

### Inside the server

The Prometheus server has three main parts:

1. **Retrieval** (the scrape manager). On every scrape interval it sends an HTTP GET to each target and parses the metrics it returns.
2. **The TSDB** (time-series database). It stores every sample on the server's local disk. Recent data lives in memory in the head block, protected by a write-ahead log, and older data is written to disk in blocks.
3. **The HTTP server**. It hosts the PromQL query engine, the web UI and the HTTP API. Grafana and other tools send PromQL queries to this API.

A **rule evaluator** also runs inside the server. It evaluates recording rules (which save the result of a query as a new series) and alerting rules (which turn a query result into alerts) on a fixed interval.

### Targets and exporters

A target is anything that serves metrics over HTTP. There are two kinds:

- **Instrumented applications**: your own code uses a Prometheus client library and exposes `/metrics` directly.
- **Exporters**: small programs that sit next to a system you can't change, such as a Linux host or a database, and translate its statistics into Prometheus metrics. The node exporter, for Linux hosts, is the best-known example.

### Service discovery

In a static setup, you list targets in the configuration file. In dynamic environments, where containers and virtual machines come and go, Prometheus asks a source of truth instead: Kubernetes, a cloud API, DNS, Consul or a file that another tool writes. Discovery feeds the scrape targets, and their metadata can become labels.

### The Pushgateway

Some jobs finish before Prometheus can scrape them: a nightly backup that runs for ten seconds, for example. Such a job pushes its final metrics to the **Pushgateway**, which keeps them, and Prometheus scrapes the Pushgateway like any other target. It is meant for service-level batch jobs, not as a general way to push all metrics.

### Alertmanager

Prometheus decides **when** an alert fires. It does not send emails or chat messages itself. It sends firing alerts to **Alertmanager**, a separate program, which:

- **deduplicates** the same alert arriving from two Prometheus servers,
- **groups** related alerts into one notification,
- **routes** each group to the right receiver (email, chat, a paging service or a webhook),
- applies silences and inhibition rules.

### Long-term storage

Local storage lives on one server's disk and is not replicated. For long retention or a global view, Prometheus can **remote write** samples to another system and **remote read** them back. Many long-term storage systems accept remote write.

## Worked example: following one number

Follow one number from a web application to an engineer's phone:

1. Service discovery lists `app-1:8080` as a target.
2. Every 15 seconds, retrieval sends `GET http://app-1:8080/metrics` and gets back a counter of HTTP 500 errors.
3. The TSDB stores the new sample with its timestamp and labels.
4. Every evaluation interval, the rule evaluator runs an alerting rule on the error rate. The rate stays too high, so the alert fires.
5. Prometheus sends the alert to Alertmanager, which groups it with similar alerts and routes it to the on-call receiver.
6. The engineer opens a Grafana dashboard, which queries the same data through the HTTP API.

## Try it

1. Start Prometheus with Docker: `docker run -d --name prom -p 9090:9090 prom/prometheus:v3.17.0`.
2. Open `http://localhost:9090` and go to **Status > Target health**. The default configuration scrapes Prometheus itself, so you see one target.
3. On the **Query** page, run `up` and read the result: a value of 1 means the last scrape worked.
4. Open `http://localhost:9090/metrics` to see what a target page looks like.
5. Clean up: `docker rm -f prom`.

## Exam tips

- Alertmanager, not the Prometheus server, deduplicates, groups, routes and silences alerts. Prometheus only evaluates the rules and sends the alerts.
- The Pushgateway is for short-lived, service-level batch jobs. It is not a way to turn Prometheus into a push-based system.
- Exporters translate metrics from systems you can't instrument; client libraries instrument your own code.
- Local storage is a single node. Remote write and remote read are the answer for long-term or global storage.
- Grafana and the built-in UI both read data through the server's HTTP API with PromQL.

## Key terms

- **Target**: an endpoint Prometheus scrapes.
- **Exporter**: a program that exposes another system's statistics as Prometheus metrics.
- **Retrieval**: the part of the server that scrapes targets.
- **TSDB**: the time-series database that stores samples on local disk.
- **Pushgateway**: a metrics cache for short-lived jobs.
- **Alertmanager**: the program that turns alerts into notifications.
- **Remote write / remote read**: the protocols for sending samples to, and reading them from, other storage systems.
