# The open observability stack: Prometheus, Grafana, OpenTelemetry, Loki and Tempo

You search for "open source observability" and get a wall of names: Prometheus, Grafana, OpenTelemetry, Loki, Tempo, Jaeger, Alloy, Mimir, Pyroscope. Some do the same job, some have been replaced, and a few are really standards rather than tools. This page sorts them by the job each one does, so you can read any architecture diagram and know what every box is for.

## The jobs in any observability stack

Every stack, open source or managed, does the same five jobs:

1. **Instrument**: code or an agent in your application produces metrics, logs and traces.
2. **Collect and process**: something receives that telemetry, adds context, drops noise and sends it on.
3. **Store**: a database built for one kind of signal keeps it.
4. **Query and visualize**: a person asks questions and looks at dashboards.
5. **Alert**: rules watch the data and tell someone when it matters.

Think of a postal system. OpenTelemetry is the standard envelope, the Collector is the sorting office, the stores are warehouses, and Grafana is the counter where you ask for what you need.

## Producing and moving telemetry: OpenTelemetry

**OpenTelemetry** (often shortened to OTel) is a CNCF project that standardizes how telemetry is produced and moved. It gives you APIs, SDKs and zero-code agents for many languages, a wire protocol called **OTLP**, and the **OpenTelemetry Collector**. It is vendor-neutral and it does not store or show data. It is one of the most active CNCF projects, second only to Kubernetes.

Because every backend in this list accepts OTLP, you instrument once and can change where the data goes later without touching application code.

## Collecting: the Collector and Grafana Alloy

- The **OpenTelemetry Collector** receives telemetry (OTLP, Prometheus scrapes, log files and more), processes it and exports it to one or more backends.
- **Grafana Alloy** is Grafana's OpenTelemetry Collector distribution with Prometheus pipelines built in. It uses its own configuration syntax and suits teams that run Grafana's backends.

## Storing: one store per signal

| Signal | Store | Notes |
|---|---|---|
| Metrics | **Prometheus** | Pulls metrics by scraping, queried with PromQL; a CNCF graduated project |
| Long-term metrics | **Grafana Mimir** (or Thanos) | Scales Prometheus-style metrics across many servers on object storage |
| Logs | **Grafana Loki** | Indexes labels, not log text, so it is cheap to run |
| Traces | **Grafana Tempo** | Stores traces in object storage, queried with TraceQL |
| Traces | **Jaeger** | CNCF graduated tracing backend; v2 is built on the OpenTelemetry Collector |
| Profiles | **Grafana Pyroscope** | Continuous profiling: where code spends CPU and memory |

Loki, Grafana, Tempo and Mimir together are often called the **LGTM stack**.

## Looking and alerting: Grafana

**Grafana** is where people look. It stores no telemetry itself: each panel queries a data source such as Prometheus, Loki or Tempo when the dashboard loads. Grafana also links the signals, so you can jump from a metric spike to a trace and from the trace to its logs. For alerts you can use Prometheus with Alertmanager, Grafana Alerting, or both, as long as two systems don't page for the same thing.

## What changed recently

The stack moves quickly, and older guides still mention tools that have been replaced:

- **Promtail** reached end of life on 2 March 2026. **Grafana Agent** was retired before it. Both are replaced by **Grafana Alloy**.
- **Jaeger v1** is retired in favour of **Jaeger v2**, which is built on the OpenTelemetry Collector.
- **Prometheus 3** can receive OTLP metrics directly, as well as scraping.
- **OpenTelemetry profiles**, a fourth signal, are in public alpha: try them, but not for critical production.
- **OpenTelemetry eBPF Instrumentation (OBI)** reached 1.0. It creates spans and metrics from network calls the Linux kernel sees, with no code change.

If a tutorial tells you to install Promtail or Grafana Agent, follow the Alloy documentation instead.

## Open source or managed

The same tools are offered as managed services: **Grafana Cloud**, **Amazon Managed Service for Prometheus**, **Google Cloud Managed Service for Prometheus** and **Azure Monitor managed Prometheus**. You give up some control and pay per use; you stop running storage yourself. Because they speak the same protocols (PromQL, OTLP, Prometheus remote write), applications instrumented with OpenTelemetry can move between self-run and managed backends without re-instrumenting. Check each provider's current pricing page before you choose.

## Worked example: one request through the stack

A checkout service is instrumented with the OpenTelemetry SDK.

1. A customer places an order. The SDK records a trace span, increments a request counter and writes a log line with the trace id.
2. The SDK sends all three over OTLP to a Collector.
3. The Collector adds the environment name, drops health-check spans and sends metrics to Prometheus, logs to Loki and traces to Tempo.
4. An alert rule on the error rate fires and links to a Grafana dashboard.
5. On the dashboard, you click from the error spike to an example trace, then open that trace's logs.

Each box did one job, and you could swap any store without changing the checkout service.

## Try it

Reading only, about ten minutes:

1. Open the documentation home pages of Prometheus, OpenTelemetry, Grafana Loki and Grafana Tempo, and find the "getting started" or "architecture" page of each.
2. Draw the five jobs (instrument, collect, store, query, alert) as boxes and write which tool does each in a stack you use or would like to build.
3. Search your own notes or runbooks for Promtail or Grafana Agent, and note where Alloy should replace them.

## Common mistakes

- Expecting OpenTelemetry to store or display data. It produces and moves telemetry; a backend stores it.
- Thinking Grafana keeps a copy of your metrics. It queries the data source every time.
- Following old guides that install Promtail, Grafana Agent or Jaeger v1.
- Running two alerting systems that page for the same problem.

## Key terms

- **Telemetry**: the metrics, logs, traces and profiles a system emits about itself.
- **OTLP**: the OpenTelemetry Protocol, the standard way to send telemetry to a Collector or backend.
- **Collector**: a process that receives, processes and exports telemetry.
- **Backend (store)**: a database for one signal, such as Prometheus for metrics or Loki for logs.
- **LGTM stack**: Loki, Grafana, Tempo and Mimir used together.
