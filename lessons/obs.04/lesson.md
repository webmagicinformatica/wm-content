# OpenTelemetry explained: API, SDK, OTLP and the status of each signal

Your team uses one vendor's agent for traces, a different library for metrics, and a third tool for logs. Changing any backend means changing code in every service. OpenTelemetry exists to end that: one standard way to produce telemetry and move it, whatever stores it in the end. This page explains its parts and how mature each signal is.

## What OpenTelemetry is, and is not

**OpenTelemetry** (OTel) is a CNCF project that standardizes how telemetry is produced and moved. It is vendor-neutral: every major open source backend and commercial vendor accepts its data. It does **not** store or show data. You still need a backend such as Prometheus, Grafana Loki, Grafana Tempo or a managed service.

## The parts

| Part | Who uses it | What it does |
|---|---|---|
| **Specification** | Project maintainers | Defines how every language must behave |
| **API** | Libraries and your code | The calls that create spans, metrics and log records; does nothing on its own |
| **SDK** | The application owner | Implements the API: providers, processors, samplers and exporters |
| **Instrumentation libraries** | Everyone | Produce telemetry for frameworks and clients (HTTP servers, database drivers) |
| **Collector** | Operators | Receives, processes and exports telemetry |
| **OTLP** | Everything | The OpenTelemetry Protocol that carries the data |

A good picture: the **API** is the electrical socket in the wall, the **SDK** is the wiring behind it, and **OTLP** is the standard plug shape every appliance uses.

The split matters. A library author calls only the API, so a library can be instrumented without forcing a backend on anyone. If the application never installs an SDK, those calls cost almost nothing. When the application installs and configures the SDK, the same calls produce real data.

## Inside the SDK

For traces, the SDK has a **TracerProvider**. It holds:

- a **Resource** that describes the service (at least `service.name`);
- a **sampler** that decides which traces to keep;
- **span processors**, such as the batch processor that groups finished spans;
- **exporters** that send them, usually over OTLP.

Metrics have a **MeterProvider** with **metric readers** and exporters, and logs have a **LoggerProvider**. The shape is the same for every signal.

## OTLP

OTLP has two transports:

- **gRPC** on port **4317**;
- **HTTP with protobuf** on port **4318** (paths `/v1/traces`, `/v1/metrics`, `/v1/logs`).

Most SDKs and the Collector support both. HTTP is often easier through proxies and load balancers.

## Standard environment variables

Every SDK reads the same variables, so you can configure services without code changes:

```bash
export OTEL_SERVICE_NAME=checkout
export OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_RESOURCE_ATTRIBUTES=service.version=1.4.2,deployment.environment.name=staging
```

- `OTEL_SERVICE_NAME` sets `service.name`.
- `OTEL_EXPORTER_OTLP_ENDPOINT` is the base address; the SDK adds the signal path for HTTP.
- `OTEL_EXPORTER_OTLP_PROTOCOL` is `grpc` or `http/protobuf`.
- `OTEL_RESOURCE_ATTRIBUTES` adds more resource attributes as comma-separated `key=value` pairs.

## Status of each signal

| Signal | Status |
|---|---|
| Traces | Stable in the specification and the main languages |
| Metrics | Stable |
| Logs | Stable |
| Baggage | Stable |
| Profiles | Public alpha since March 2026: try it, not for critical production |

Status also differs by language. Each language has a status page on opentelemetry.io; check it before you rely on a signal in a less common language.

## The logs bridge

OpenTelemetry does not ask you to replace your logging library. Instead, a **logs bridge** connects your existing library (for example Python's `logging` module) to the LoggerProvider. Your log calls stay the same, and the bridge adds the current trace and span ids, so every log line can be linked to its trace.

## Declarative configuration

Environment variables cover the common settings. For more complex setups, OpenTelemetry also defines **declarative configuration**: one YAML file that describes the whole SDK, including providers, processors, exporters and samplers. Support varies by language, so check each language's documentation before you depend on it.

## Worked example: following one span

1. A checkout service calls `tracer.start_as_current_span("place order")` through the API.
2. The SDK's sampler keeps the trace, the span ends, and the batch span processor holds it briefly.
3. The OTLP exporter sends a batch over HTTP to `http://otel-collector:4318/v1/traces`.
4. The Collector forwards it to a trace backend, where you see the span with `service.name=checkout`.

Swap the backend and only the Collector's configuration changes. The service code stays the same.

## Try it

1. Open the OpenTelemetry documentation's language list and find the status of traces, metrics and logs for a language you use.
2. Save this as `config.yaml`. It accepts OTLP over HTTP and prints what it receives:

```yaml
receivers:
  otlp:
    protocols:
      http:
        endpoint: 0.0.0.0:4318
exporters:
  debug:
    verbosity: detailed
service:
  pipelines:
    traces:
      receivers: [otlp]
      exporters: [debug]
```

3. Run it: `docker run --rm -p 4318:4318 -v "$(pwd)/config.yaml:/etc/otelcol-contrib/config.yaml" otel/opentelemetry-collector-contrib:0.167.0`.
4. Point any OpenTelemetry-instrumented app at `http://localhost:4318` with the variables above and watch spans appear in the Collector's output.
5. Clean up: stop the container with Ctrl+C.

## Common mistakes

- Expecting OpenTelemetry to store or visualize data.
- Sending HTTP traffic to port 4317, or gRPC to 4318.
- Forgetting `OTEL_SERVICE_NAME`, so every service shows up as `unknown_service`.
- Calling only the API in an application and wondering why nothing is exported: the SDK must be installed and configured.
- Treating profiles as production-ready.

## Key terms

- **API**: the interface libraries and code call to create telemetry.
- **SDK**: the implementation that processes and exports telemetry.
- **OTLP**: the OpenTelemetry Protocol, on gRPC port 4317 or HTTP port 4318.
- **Resource**: attributes describing what produced the telemetry.
- **Logs bridge**: the link between an existing logging library and OpenTelemetry.
