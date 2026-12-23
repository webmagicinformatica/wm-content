# Cloud Trace and OpenTelemetry: spans, waterfalls and correlating logs

A checkout request takes three seconds, but every service involved says it answered quickly. The front end calls an API, the API calls a pricing service and a database, and each team looks only at its own metrics. A **distributed trace** shows the whole request as one timeline, so you can see where the three seconds went.

## Traces and spans

- A **trace** is the record of one request as it moves through your system. It has a **trace ID**, a 32-character hexadecimal value.
- A **span** is one timed operation inside the trace: an incoming HTTP request, a database query, a call to another service. Each span has a name, a start time, a duration and a **span ID**.
- Spans form a tree. The first span is the **root span**; a span started inside another is its **child**, and the outer one is its **parent**.
- **Attributes** are key-value details on a span, such as `http.route`, `db.system` or an order ID. They let you filter and group spans.

## Context propagation

When one service calls another, the trace must continue. The caller sends the trace ID and its span ID in a request header; the receiver reads them and makes its spans children of the caller's span. This is **context propagation**. The standard header is the W3C `traceparent`:

```
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
```

The parts are the version, the trace ID, the parent span ID and flags (`01` means sampled). If one service in the chain drops the header, the trace breaks into separate pieces. Cloud Run and Google Cloud load balancers pass trace context along, and some also start a trace for you.

## OpenTelemetry: instrumenting a service

**OpenTelemetry** is the open, vendor-neutral standard for traces, metrics and logs. You add an OpenTelemetry **SDK** for your language, and an **exporter** sends spans to a backend. For Cloud Trace you can use Google's Cloud Trace exporter in the app, or send OTLP (the OpenTelemetry protocol) through an OpenTelemetry Collector. Check the current documentation for the recommended path for your language.

There are two ways to create spans:

- **Automatic instrumentation**: libraries for frameworks such as Flask, Express or gRPC create spans for every incoming and outgoing request, with no code in your handlers.
- **Manual instrumentation**: you wrap an important piece of work in your own span.

```python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

def get_price(sku):
    with tracer.start_as_current_span("pricing-lookup") as span:
        span.set_attribute("app.sku", sku)
        return pricing_client.lookup(sku)
```

## Sampling

Recording every request is costly at high volume. **Sampling** decides which traces are kept.

- **Head-based sampling** decides at the start of a trace, for example 10% of traces with a ratio sampler.
- **Parent-based sampling** follows the caller's decision (the sampled flag), so a trace is either complete or absent, never half recorded.
- Low-traffic services and labs often sample everything; busy services sample a fraction.

A trace you need may simply not have been sampled. When you investigate a rare failure, look for correlated logs too.

## Reading the waterfall in Trace Explorer

Open **Trace > Trace Explorer** in the console. A chart plots requests by time and latency; you filter by service, span name, attribute or minimum duration, then open one trace. Its **waterfall** shows each span as a bar on a shared timeline, indented under its parent.

To find the slow span:

1. Look for the **longest bar** that has no long children: that is where the time was spent.
2. Look for **gaps** between bars: time spent in code with no span, or waiting in a queue.
3. Look for **many short spans in a row**: a loop of calls that could be one batch call.
4. Open the span's **attributes** for the query, URL or status.

## Correlating logs with traces

When a log entry carries the trace ID, Cloud Logging links it to the trace, and you can open the logs for a span straight from the waterfall. In a structured JSON log, add these fields:

```json
{"severity": "ERROR", "message": "price lookup failed",
 "logging.googleapis.com/trace": "projects/my-project/traces/4bf92f3577b34da6a3ce929d0e0e4736",
 "logging.googleapis.com/spanId": "00f067aa0ba902b7"}
```

In the Logs Explorer you can then filter with `trace="projects/my-project/traces/4bf92f3577b34da6a3ce929d0e0e4736"` to see every log line from one request, across all services.

## AI-assisted trace analysis

With Gemini Cloud Assist turned on, you can ask it to summarise a trace, point out the spans that add the most latency and suggest causes. As with any AI help, check its explanation against the waterfall and the logs before you act. Check the current documentation for where these options appear.

## Worked example

A checkout trace has five spans: the front end (3.0 s), the API (2.9 s), an authentication call (0.1 s), a pricing call (0.2 s) and a database query (2.4 s). The database span is about 80% of the request. Its attributes show a query without an index filter. The linked log lines show the same trace ID and a "slow query" warning. Adding an index brings the request under 600 ms.

## Try it

1. Open **Trace > Trace Explorer** in a project with a Cloud Run service that has had traffic.
2. Set a minimum latency filter, open a slow trace and find the longest span.
3. Open the logs for that trace and confirm the trace ID matches.
4. Clean up: nothing was created.

## Exam tips

- Spans in different services join one trace only through context propagation; a missing header breaks the trace.
- To find where latency comes from across services, use Cloud Trace, not more metrics.
- Logs link to traces through `logging.googleapis.com/trace` in structured logs.
- Missing traces for some requests are often just sampling.

## Key terms

- **Trace**: one request's journey, identified by a trace ID.
- **Span**: one timed operation in a trace, with a parent and attributes.
- **Context propagation**: passing trace context between services in headers.
- **Sampling**: choosing which traces to record.
- **Waterfall**: the timeline view of a trace's spans.
