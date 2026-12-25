# Instrumenting a service with the OpenTelemetry SDK: spans, attributes and metrics

Automatic instrumentation shows you that `POST /reserve` took 900 milliseconds. It cannot tell you that 850 of them were spent checking stock for one product, or that the request failed because the warehouse was out. For that you add your own spans, attributes and metrics with the OpenTelemetry SDK. Automatic instrumentation draws the map's roads; manual spans add the landmarks that matter to your business. The examples here use Python, but every language has the same pieces.

## Install

```bash
pip install opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
```

## Set up tracing once, at start-up

```python
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

resource = Resource.create({"service.name": "inventory", "service.version": "1.4.2"})
provider = TracerProvider(resource=resource)
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
trace.set_tracer_provider(provider)
```

- The **Resource** names the service on every span.
- The **BatchSpanProcessor** collects finished spans and exports them in batches, off the request path.
- **OTLPSpanExporter()** with no arguments reads `OTEL_EXPORTER_OTLP_ENDPOINT` and otherwise sends to `http://localhost:4318/v1/traces`.
- For a quick local test, use `ConsoleSpanExporter` from `opentelemetry.sdk.trace.export` instead, which prints spans to the terminal.

## Create spans

Get a **tracer** once per module, then wrap each step you care about:

```python
from opentelemetry.trace import Status, StatusCode

tracer = trace.get_tracer("inventory")

def reserve(sku: str, qty: int) -> None:
    with tracer.start_as_current_span("reserve stock") as span:
        span.set_attribute("app.sku", sku)
        span.set_attribute("app.quantity", qty)
        available = check_stock(sku)
        span.add_event("stock checked", {"app.available": available})
        if available < qty:
            err = ValueError("out of stock")
            span.record_exception(err)
            span.set_status(Status(StatusCode.ERROR, "out of stock"))
            raise err
```

What each call does:

- `start_as_current_span` starts a span and makes it the **current** span. Any span started inside the `with` block, including spans from instrumented libraries, becomes its **child** automatically through context.
- `set_attribute` adds a key-value pair. Use semantic convention names where one exists, and a prefix such as `app.` for your own.
- `add_event` records a timestamped note inside the span.
- `record_exception` adds an exception event with its type, message and stack trace.
- `set_status(StatusCode.ERROR)` marks the span as failed, so error queries find it.

**Name spans by operation, not by id**: `reserve stock`, not `reserve SKU-1234`. Put the id in an attribute. Names with ids create endless unique span names that are hard to group.

## Metrics

Metrics use a **MeterProvider** with a **PeriodicExportingMetricReader**, which exports on a timer:

```python
from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter

reader = PeriodicExportingMetricReader(OTLPMetricExporter())
metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=[reader]))

meter = metrics.get_meter("inventory")
reservations = meter.create_counter("inventory.reservations", unit="{reservation}")
reserve_time = meter.create_histogram("inventory.reserve.duration", unit="s")

reservations.add(1, {"app.result": "ok"})
reserve_time.record(0.042, {"app.result": "ok"})
```

| Instrument | Use for | Example |
|---|---|---|
| Counter | Values that only go up | Reservations made |
| UpDownCounter | Values that go up and down, changed by your code | Items in a queue |
| Histogram | Distributions | Request duration |
| Observable gauge | A value read by a callback at export time | Memory in use |

The attributes you pass become **dimensions**, like Prometheus labels. The same cardinality rules apply: `result` with three values is fine, a user id or order id is not.

## The metric model: temporality and histograms

- **Temporality** says whether each export carries the running total since start (**cumulative**) or only the change since the last export (**delta**). Prometheus expects cumulative, which is the default for the OTLP exporter in most SDKs. Some backends prefer delta; the `OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE` variable changes it.
- **Exponential histograms** choose their bucket boundaries automatically and keep good resolution at any scale. They map to Prometheus native histograms. You turn them on with `OTEL_EXPORTER_OTLP_METRICS_DEFAULT_HISTOGRAM_AGGREGATION=base2_exponential_bucket_histogram` or with a view.

## Manual and automatic together

Install instrumentation packages (for example for Flask and `requests`) to get server and client spans for free, and add manual spans only for business steps. Because both use the same context, your `reserve stock` span appears as a child of the automatic `POST /reserve` server span.

## Worked example: reading the result

After a call to `POST /reserve` for an item that is out of stock, the trace view shows:

1. `POST /reserve` (server span from the Flask instrumentation), status error;
2. below it, `reserve stock` with `app.sku` and `app.quantity`, a `stock checked` event and an exception event;
3. the counter `inventory.reservations` with `app.result="out_of_stock"` going up in your metrics backend.

## Try it

1. Create a virtual environment and install the two packages above.
2. Write a script that sets up a `TracerProvider` with `ConsoleSpanExporter`, starts a parent span and a child span, adds an attribute and an event, and run it.
3. Read the printed spans: check that the child's `parent_id` is the parent's `span_id`.
4. Clean up: delete the virtual environment folder.

## Common mistakes

- Using `SimpleSpanProcessor` in production, which exports each span on the request path.
- Putting ids in span names instead of attributes.
- Forgetting `set_status(ERROR)`, so failed operations look fine.
- High-cardinality metric attributes.
- Setting up the provider after libraries have already created tracers.

## Key terms

- **TracerProvider / MeterProvider**: SDK objects that create tracers and meters and hold processors, readers and exporters.
- **Current span**: the active span; new spans become its children.
- **Span event**: a timestamped note inside a span.
- **Temporality**: cumulative or delta reporting of metric values.
- **Exponential histogram**: a histogram with automatic, scale-based buckets.
