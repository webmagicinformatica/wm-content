# Shared observability lessons (wave 10: CB49 Observability: Prometheus, Grafana and OpenTelemetry)

One lesson, one video, many courses (README "One lesson, many courses"). This file registers the observability keys so
no two sessions write the same lesson under different keys.

**Rule:** before writing a new observability lesson (metrics, logs, traces, OpenTelemetry, Grafana, Loki, Tempo,
alerting, SLO measurement), look here and in `lessons/` on `main`. If a key fits, list it in your course (with your
own `exam` tags) instead of writing a new one. If you need one that isn't here, take the next free number in your own
family, add a row here in the same pull request, and merge it to `main` early. Shared lessons are written
course-neutral: no course name, no "in this course", no exam domain names in the script.

**Families and owners:**

| Family | Owner (writes it) | Scope |
|---|---|---|
| `core-obs.*` | library (written by CB7 PCA) | signals, metrics types, logs, tracing in one picture, alerting basics, SLIs/SLOs, push vs pull, service discovery |
| `obs-prometheus.*` | CB7 Prometheus Certified Associate | Prometheus architecture, configuration, PromQL, instrumentation, exporters, alerting rules, Alertmanager, SLO queries, Prometheus on Kubernetes |
| `obs-grafana.*` | CB7 Prometheus Certified Associate | Grafana with Prometheus: data source, panels, dashboard practice |
| `obs.*` | CB49 Observability: Prometheus, Grafana and OpenTelemetry | the open stack beyond Prometheus: OpenTelemetry (SDK, zero-code, Collector, Operator), Grafana as code and Grafana Alerting, Loki and LogQL, Tempo and TraceQL, Alloy, correlation, profiling, long-term storage, cost and cardinality, investigations |

Reused as written by CB49 (not rewritten): `core-obs.01`–`.07`, `obs-prometheus.01`, `.02`, `.04`–`.07`, `.11`–`.13`,
`.15`, `.17`, `.22`, `.25`, `.26`, `.28`–`.30`, `.32`, `.33`, `.35`–`.37`, `obs-grafana.01`, `.02`, `cloudnative.10`.

**Not here (other families):** SRE practice (incident management, postmortems, error-budget policy, toil, on-call
rotations) belongs to the Platform Engineering and SRE course (CB50); `obs.23` covers only the observability side of
an investigation (which signal to open next), and `core-obs.05`/`.06` the basics of alerting and SLOs.

## Planned by CB49, written by the CB49 session

Checked against the current releases (25 Dec 2026): Prometheus 3.17, Alertmanager 0.35, Grafana 13.4, OpenTelemetry
Collector 0.167 (core and contrib distributions), OpenTelemetry Python SDK 1.46, OpenTelemetry eBPF Instrumentation
(OBI) 1.0, OpenTelemetry Operator 0.165, semantic conventions 1.46, Loki 3.7, Tempo 3.1, Alloy 1.23, Pyroscope 2.5,
Jaeger 2.23, Thanos 0.42, kube-prometheus-stack chart 96.

| Key | Title | Minutes |
|---|---|---|
| `obs.01` | The open observability stack: Prometheus, Grafana, OpenTelemetry, Loki and Tempo | 6 |
| `obs.02` | Grafana dashboards as code: provisioning, Git Sync and the dashboard schema | 7 |
| `obs.03` | Grafana Alerting: alert rules, contact points and notification policies | 7 |
| `obs.04` | OpenTelemetry explained: API, SDK, OTLP and the status of each signal | 7 |
| `obs.05` | Resources, semantic conventions and context propagation | 7 |
| `obs.06` | Instrumenting a service with the OpenTelemetry SDK: spans, attributes and metrics | 7 |
| `obs.07` | Zero-code instrumentation: language agents and eBPF with OBI | 6 |
| `obs.08` | The OpenTelemetry Collector: receivers, processors, exporters and pipelines | 7 |
| `obs.09` | Collector processors in practice: memory_limiter, filter, transform with OTTL, and batching | 7 |
| `obs.10` | Collector deployment and sampling: agent and gateway, head and tail sampling | 7 |
| `obs.11` | OpenTelemetry and Prometheus together: OTLP ingestion, metric names and resource attributes | 7 |
| `obs.12` | Trace backends: Grafana Tempo and Jaeger | 6 |
| `obs.13` | TraceQL: searching traces and TraceQL metrics | 7 |
| `obs.14` | Grafana Loki: streams, labels, chunks and structured metadata | 6 |
| `obs.15` | LogQL: filters, parsers and metric queries over logs | 7 |
| `obs.16` | Shipping logs: Grafana Alloy, the OpenTelemetry Collector and the end of Promtail | 6 |
| `obs.17` | Correlating signals: exemplars, trace IDs in logs and trace-to-logs links | 7 |
| `obs.18` | Continuous profiling: Grafana Pyroscope and OpenTelemetry profiles | 6 |
| `obs.19` | kube-prometheus-stack: monitoring a Kubernetes cluster with Helm | 7 |
| `obs.20` | The OpenTelemetry Operator: Collectors and auto-instrumentation on Kubernetes | 7 |
| `obs.21` | Long-term metrics: remote write, Thanos and Grafana Mimir | 7 |
| `obs.22` | Cost and cardinality: keeping telemetry useful and affordable | 6 |
| `obs.23` | Debugging with observability: from an alert to the root cause | 7 |
