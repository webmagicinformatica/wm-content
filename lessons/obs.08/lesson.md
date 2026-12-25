# The OpenTelemetry Collector: receivers, processors, exporters and pipelines

Your services send traces straight to one backend, metrics to another and logs to a third, each with its own address and credentials. Now you want to try a different trace backend, and every service needs a new release. The **OpenTelemetry Collector** removes that coupling: applications send OTLP to the Collector, and the Collector decides where everything goes.

## Why a Collector

- **One place** to receive, process and send telemetry.
- **Change backends without touching apps**: edit the Collector's configuration, not forty services.
- **Process centrally**: add attributes, drop noise, redact personal data, sample traces.
- **Offload work** from applications: batching, retries and credentials live in the Collector.

Think of it as a sorting office: parcels come in at the receiving dock, get weighed and relabelled, and leave by the right van.

## Components

| Kind | What it does | Examples |
|---|---|---|
| **Receivers** | Get data in, by listening or by pulling | `otlp`, `prometheus` (scrapes `/metrics`), `filelog` (reads log files), `hostmetrics` |
| **Processors** | Change data in flight | `memory_limiter`, `batch`, `attributes`, `filter`, `transform` |
| **Exporters** | Send data out | `otlp` (gRPC), `otlphttp`, `prometheus` (exposes a scrape endpoint), `prometheusremotewrite`, `debug` |
| **Connectors** | Join pipelines: an exporter for one and a receiver for another | `spanmetrics` (traces to metrics), `count` |
| **Extensions** | Things that are not about data flow | `health_check`, `pprof`, `zpages` |

You can run several instances of one component type by giving each a name after a slash, such as `otlp/tempo` and `otlp/jaeger`.

## The service section and pipelines

Defining a component does nothing on its own. The **`service`** section turns components on by listing them in **pipelines**, one or more per signal:

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  memory_limiter:
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 20
  batch:

exporters:
  otlp/tempo:
    endpoint: tempo:4317
    tls:
      insecure: true
  prometheusremotewrite:
    endpoint: http://prometheus:9090/api/v1/write
  otlphttp/loki:
    endpoint: http://loki:3100/otlp
  debug:
    verbosity: detailed

connectors:
  spanmetrics:

extensions:
  health_check:

service:
  extensions: [health_check]
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [otlp/tempo, spanmetrics]
    metrics:
      receivers: [otlp, spanmetrics]
      processors: [memory_limiter, batch]
      exporters: [prometheusremotewrite]
    logs:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [otlphttp/loki, debug]
```

Rules to remember:

- **Processors run in the order listed.** Order matters: the memory limiter goes first and batch goes last.
- A receiver can feed several pipelines, and a pipeline can have several exporters, which each get a copy.
- The `spanmetrics` connector is an exporter in the traces pipeline and a receiver in the metrics pipeline, turning spans into request metrics.
- `tls: insecure: true` is only for a lab network; use TLS between hosts in production.
- Prometheus accepts remote write only when it is started with `--web.enable-remote-write-receiver`.

## Distributions

The Collector is built from components, and each **distribution** includes a different set:

- **Core** (`otelcol`): a small set of components maintained by the core team.
- **Contrib** (`otelcol-contrib`, image `otel/opentelemetry-collector-contrib`): almost every component, the usual choice for learning.
- **Kubernetes** and **OTLP-only** distributions with a focused set.
- **Your own**: list the components you need in a manifest and build a binary with the **OpenTelemetry Collector Builder** (`ocb`). Smaller binaries mean fewer things to patch.

Vendors also ship their own distributions; Grafana Alloy is one.

## Checking a configuration

- **Validate before you deploy**: `otelcol-contrib validate --config=config.yaml` reports unknown components, typos and components used in a pipeline but not defined.
- **See what flows through**: add the `debug` exporter with `verbosity: detailed` to a pipeline and read the Collector's output.
- **Watch the Collector itself**: it exposes its own metrics, by default on port 8888, including how many items each receiver accepted and each exporter sent or failed to send. Scrape them with Prometheus.

## Versions

The Collector releases about every two weeks, and components move through stability levels (development, alpha, beta, stable) independently. Pin an exact image version, such as `otel/opentelemetry-collector-contrib:0.167.0`, read the changelog before upgrading, and run `validate` against the new version first.

## Worked example: reading the configuration above

1. An application sends OTLP to port 4317 or 4318.
2. Traces go through the memory limiter and batch, then to Tempo and to the `spanmetrics` connector.
3. The metrics pipeline receives both the application's metrics and the span metrics, and remote-writes them to Prometheus.
4. Logs go to Loki's OTLP endpoint and, while you debug, to the console.
5. The `health_check` extension gives your orchestrator an endpoint to probe.

Swap Tempo for another trace backend by changing one exporter. No application changes.

## Try it

1. Save the configuration above as `config.yaml`, but keep only the `otlp` receiver, the `debug` exporter and one traces pipeline.
2. Validate it: `docker run --rm -v "$(pwd)/config.yaml:/etc/otelcol-contrib/config.yaml" otel/opentelemetry-collector-contrib:0.167.0 validate --config=/etc/otelcol-contrib/config.yaml`.
3. Introduce a typo in an exporter name, validate again and read the error.
4. Clean up: delete `config.yaml`.

## Common mistakes

- Defining a component but never adding it to a pipeline, then wondering why nothing happens.
- Putting `batch` before `memory_limiter`.
- Using `latest` images, so an upgrade arrives unannounced.
- Sending OTLP over HTTP to the gRPC port.
- Leaving the `debug` exporter on with `detailed` verbosity in production.

## Key terms

- **Receiver, processor, exporter**: the in, change and out stages of a pipeline.
- **Connector**: a component that links two pipelines.
- **Pipeline**: the ordered list of components for one signal in the `service` section.
- **Distribution**: a Collector build with a particular set of components.
- **ocb**: the OpenTelemetry Collector Builder.
