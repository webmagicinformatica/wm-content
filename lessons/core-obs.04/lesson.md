# Distributed tracing and OpenTelemetry in one picture

A checkout request touches five services before the customer sees "Order placed". Today it takes two seconds instead of a fraction of one. Each service's own metrics look normal. Which one is slow? A distributed trace answers that by following one request through every service it touches.

## Traces and spans

A **trace** is the whole journey of one request through your system. A **span** is one unit of work inside it: handling an HTTP request, calling another service, running a database query.

Every span records:

- a **name**, such as `POST /checkout` or `SELECT orders`;
- a **start time** and a **duration**;
- **attributes**: key-value details such as `http.response.status_code = 200` or the database name;
- a **span id**, the **trace id** it belongs to, and the id of its **parent** span.

The first span of a request has no parent and is called the **root span**. Each service adds child spans under the span that called it. The parent links are what turn separate spans into one tree, and the shared trace id is what groups them into one trace.

## Context propagation

For services to add spans to the same trace, the trace id must travel with the request. This is **context propagation**. Over HTTP, the standard way is the W3C Trace Context `traceparent` header:

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
```

It has four parts separated by hyphens: the version (`00`), the 16-byte trace id written as 32 hex characters, the 8-byte id of the calling (parent) span written as 16 hex characters, and the trace flags, where `01` means the trace is sampled. Each service reads the header, creates its own span as a child of that parent, and sends an updated header, with its own span id, on every call it makes. A companion header, `tracestate`, can carry vendor-specific data.

## Reading a trace waterfall

Trace tools draw a trace as a **waterfall**: one bar per span, indented under its parent, placed on a shared time axis.

```text
POST /checkout         |=====================================|  1900 ms
  GET /cart            |=|                                        40 ms
  POST /payment          |================================|    1750 ms
  INSERT orders                                          |=|      60 ms
```

Read it in two steps:

1. Find the **longest span**. Here the payment call takes 1,750 of the 1,900 milliseconds.
2. Follow the **critical path**: the chain of spans that sets the total duration. Spans that run in parallel with a longer one are not on it, so making them faster would not help. Here the three child spans run one after another, so all three are on the critical path, and payment is the one worth fixing.

## Sampling

A busy system handles millions of requests, and most of their traces look the same. Keeping every one costs a lot to send and store, so tracing systems **sample**:

| | Head-based sampling | Tail-based sampling |
|---|---|---|
| When it decides | At the start of the trace, in the first service | After the trace is complete |
| How | Keep a fixed share, such as 10%; the decision travels in the sampled flag | Look at the whole trace, then keep errors and slow ones |
| Cost | Cheap and simple | Needs a component that buffers whole traces |
| Weakness | May drop the rare slow or failed trace | More moving parts to run |

## OpenTelemetry

**OpenTelemetry** (OTel) is a vendor-neutral CNCF project that gives you one standard way to produce telemetry. It covers traces, metrics and logs, and has:

- **APIs and SDKs** for many languages, plus instrumentation libraries that create spans for common frameworks automatically;
- **OTLP**, its protocol for sending telemetry;
- the **OpenTelemetry Collector**, a separate service that receives, processes (for example, tail sampling) and exports telemetry to one or more backends.

OpenTelemetry does not store traces. Backends such as **Jaeger** or **Grafana Tempo** do that. Because the instrumentation is standard, you can change the backend without changing your code.

## Linking traces to metrics

A Prometheus histogram can carry **exemplars**: a bucket sample annotated with the trace id of one request that fell into it. In the OpenMetrics text format it looks like this:

```text
http_request_duration_seconds_bucket{le="2.5"} 4210 # {trace_id="4bf92f3577b34da6a3ce929d0e0e4736"} 1.9
```

On a latency chart, a slow point then links straight to a real slow trace. Prometheus stores exemplars only when its exemplar storage feature is turned on; check the current documentation.

## Try it

1. Draw the services one request passes through in a system you know.
2. Under each, write the span names it would create and which span is its parent.
3. Mark where the `traceparent` header has to be passed on.
4. Decide whether head-based or tail-based sampling fits, and why.

## Exam tips

- A trace is one request's journey; a span is one timed unit of work with a parent, attributes and a duration.
- Spans join into a trace through the shared trace id and their parent span ids, carried between services by context propagation (the W3C `traceparent` header).
- Traces answer "which service or step made this request slow"; metrics show that it is slow, not where.
- Prometheus does not store traces; exemplars link its histogram samples to trace ids.

## Key terms

- **Trace**, **span**, **root span**: the journey, a step in it, and its first step.
- **Context propagation**: passing the trace id and parent span id between services.
- **Critical path**: the chain of spans that sets the total duration.
- **Head-based / tail-based sampling**: deciding to keep a trace at its start or after it ends.
- **OpenTelemetry Collector**: a service that receives, processes and exports telemetry.
- **Exemplar**: a trace id attached to a metric sample.
