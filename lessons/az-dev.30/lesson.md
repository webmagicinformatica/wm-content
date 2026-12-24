# Tracing Python apps with OpenTelemetry and the Azure Monitor OpenTelemetry Distro

A user says search is slow. The request passes through a front-end container, a function that embeds the question, and a Cosmos DB query. Each service has its own logs, and none of them shows the whole request. With **OpenTelemetry** in each service and the **Azure Monitor OpenTelemetry Distro** sending the data to **Application Insights**, the whole request appears as one trace, and the slow step stands out.

## Traces and spans

- A **trace** is one end-to-end operation, identified by a **trace ID**.
- A **span** is one step in it: an incoming request, an outgoing HTTP call, a database query, a piece of your own code. Spans have a parent, a start and end time, **attributes** (key-values such as `search.top_k`) and a **status** (unset, ok or error).
- The **span kind** says what the step is: `SERVER` (handling a request), `CLIENT` (calling something), `PRODUCER` and `CONSUMER` (sending and receiving messages) or `INTERNAL`. Application Insights shows server and consumer spans as **requests**, and client, producer and internal spans as **dependencies**.

## Setting up the Distro

```bash
pip install azure-monitor-opentelemetry
export APPLICATIONINSIGHTS_CONNECTION_STRING="<from the Application Insights resource>"
export OTEL_SERVICE_NAME="search-api"
```

```python
from azure.monitor.opentelemetry import configure_azure_monitor
configure_azure_monitor()          # reads the connection string from the environment

from flask import Flask            # import and create the app after configuring
app = Flask(__name__)
```

One call configures traces, metrics and logs, and turns on the bundled **instrumentations**: incoming requests in Django, Flask and FastAPI, outgoing calls with `requests`, `httpx`, `urllib` and `urllib3`, PostgreSQL with `psycopg2`, and the **Azure SDK** clients (Cosmos DB, Service Bus, Storage and others). Call it as early as possible, before the web framework is imported, so its instrumentation can hook in.

> **Newer option (late 2026):** Microsoft Learn now also offers the **Microsoft OpenTelemetry Distro** (`pip install microsoft-opentelemetry`, then `use_microsoft_opentelemetry()`) for new apps. The Azure Monitor OpenTelemetry Distro shown here is still supported, and it is the one the AI-200 study guide names. Both follow the same rule: initialise early, then use standard OpenTelemetry APIs.

## Context propagation

When an instrumented service makes an HTTP call, it adds a W3C **`traceparent`** header that carries the trace ID and the parent span ID. The next service reads it and creates its spans in the same trace. The Azure SDK does the same for messages: the trace context travels in the message's properties, so a Service Bus consumer continues the producer's trace. That is how the **end-to-end transaction** view and the **application map** are built.

## Custom spans

Instrumentation covers framework and SDK calls. Wrap your own important steps in spans:

```python
from opentelemetry import trace
tracer = trace.get_tracer(__name__)

def search(question: str):
    with tracer.start_as_current_span("embed-and-search") as span:
        span.set_attribute("search.top_k", 5)
        vector = embed(question)                  # child spans from the SDK call
        results = run_vector_query(vector)
        span.set_attribute("search.results", len(results))
        return results
```

`start_as_current_span` makes the span current, so calls inside it become its children. An exception raised inside the `with` block is recorded on the span and sets its status to error.

## Metrics and logs

```python
import logging
from opentelemetry import metrics

meter = metrics.get_meter(__name__)
searches = meter.create_counter("searches")
latency = meter.create_histogram("search_ms")

searches.add(1, {"tenant": "t1"})
latency.record(182.5)

logger = logging.getLogger(__name__)
logger.warning("Search returned no results")
```

Custom metrics appear in the `customMetrics` table. Records from Python's `logging` module are exported as traces (log entries) in Application Insights and are linked to the active span, so you can see the logs of one request. Use `configure_azure_monitor(logger_name="...")` and logger levels to choose which logs are collected.

## Role name, sampling and authentication

- **Cloud role name**: set `OTEL_SERVICE_NAME` (the `service.name` resource attribute). Each service becomes its own node on the **application map**. Without it, services can't be told apart easily.
- **Sampling**: the Distro samples traces to control cost. Recent versions use a rate-limited sampler by default (`traces_per_second`); `sampling_ratio=0.1` keeps a fixed share instead. Sampling keeps or drops whole traces, so the ones you keep stay complete. Check the current documentation for the defaults in your package version.
- **Microsoft Entra authentication** for ingestion: pass `credential=DefaultAzureCredential()`, give the identity the **Monitoring Metrics Publisher** role on the resource, and you can then turn off local (key-based) authentication.

The classic Application Insights SDKs are legacy. New Python code uses OpenTelemetry with the Distro.

## Try it

1. Create a workspace-based Application Insights resource and copy its connection string.
2. Run a small Flask app with `configure_azure_monitor()` and `OTEL_SERVICE_NAME` set, and call one route that makes an outgoing HTTP request.
3. In Application Insights, open **Transaction search**, select the request and view the end-to-end transaction.
4. Clean up: delete the resource group.

## Exam tips

- One call, `configure_azure_monitor()`, with `APPLICATIONINSIGHTS_CONNECTION_STRING`, sets up traces, metrics and logs.
- Custom work: `tracer.start_as_current_span(...)` and `set_attribute`.
- Separate nodes on the application map: set the cloud role name with `OTEL_SERVICE_NAME`.
- Traces connect across services through the W3C `traceparent` context.

## Key terms

- **Span**: one timed step within a trace.
- **Trace context**: the trace and parent span IDs passed between services.
- **Cloud role name**: the service name shown on the application map.
