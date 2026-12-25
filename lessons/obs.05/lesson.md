# Resources, semantic conventions and context propagation

A request enters your web front end, calls a checkout service, which calls a payment service. Each service sends spans, but in your trace viewer you see three separate one-span traces, and one service calls the status code `status` while another calls it `http.status`. Three ideas fix both problems: **resources** say who produced the data, **semantic conventions** agree on names, and **context propagation** stitches spans from different services into one trace.

## Resources: who produced this?

A **resource** is a set of attributes that describes the thing that produced the telemetry. It is attached to every span, metric and log record that the SDK sends.

| Attribute | Example | Notes |
|---|---|---|
| `service.name` | `checkout` | The one attribute you must set; without it you get `unknown_service` |
| `service.version` | `1.4.2` | Lets you compare releases |
| `deployment.environment.name` | `production` | Separates environments |
| `host.name`, `k8s.pod.name`, `k8s.namespace.name` | | Where it ran |

**Resource detectors** fill in many of these automatically: host and operating system details, container ids, cloud provider and region, or Kubernetes metadata. Set the service attributes yourself with `OTEL_SERVICE_NAME` and `OTEL_RESOURCE_ATTRIBUTES`.

## Semantic conventions: everyone uses the same names

**Semantic conventions** are agreed names and meanings for attributes, span names and metrics. Because every library and tool uses them, a dashboard or query written for one service works for all of them.

Common HTTP and database attributes:

- `http.request.method` (for example `GET`)
- `http.response.status_code` (for example `503`)
- `url.path` (for example `/checkout`)
- `server.address` (the host a client called)
- `db.system.name` (for example `postgresql`)

The HTTP conventions are **stable**, and older names such as `http.method` and `http.status_code` are deprecated. Some language instrumentations still send the old names by default and switch only when you opt in with `OTEL_SEMCONV_STABILITY_OPT_IN=http` (or `http/dup`, which sends both while you migrate dashboards). Check the semantic conventions site for the current list before you invent your own attribute: there is usually already a name for it.

## Anatomy of a span

A span is one operation within a trace. It has:

- a **name** that describes the operation (`GET /checkout`, `reserve stock`);
- a **kind**: `server` (handles an incoming request), `client` (makes an outgoing call), `internal`, `producer` or `consumer` (for messaging);
- a **start and end time**;
- **attributes** (key-value pairs, following the conventions);
- **events**: timestamped notes inside the span, such as an exception;
- **links** to spans in other traces, for example a batch job linking to the requests it processed;
- a **status**: `unset` (the default), `ok` or `error`.

## Context propagation

Each service creates its own spans. To join them into one trace, the caller must pass the **trace context** to the callee. On HTTP, OpenTelemetry uses the W3C **`traceparent`** header:

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
             |  |                                |                |
             |  trace id (32 hex)                parent span id   flags (01 = sampled)
             version
```

- The **trace id** stays the same across every hop.
- The **parent span id** is the id of the caller's client span, so the callee's server span becomes its child.
- The **flags** carry the sampling decision, so every service keeps or drops the same trace.

A second header, **`tracestate`**, carries vendor-specific data alongside it.

**Propagators** inject the header on outgoing calls and extract it on incoming ones. You choose them with `OTEL_PROPAGATORS`; the usual default is `tracecontext,baggage`. Instrumentation libraries for HTTP clients and servers call the propagators for you.

Think of `traceparent` as a parcel's tracking number: every depot scans it, so you can see the whole journey.

## Baggage

**Baggage** is a set of key-value pairs that travels with the request in a `baggage` header, for example `tenant.id=acme`. Any service along the way can read it. Baggage is not added to spans automatically: copy a value onto a span attribute if you want to search by it. Baggage is sent to every downstream service, including third parties, so **never put secrets or personal data in it**.

## What breaks traces

- A hop that does not forward the header: a proxy, a hand-written HTTP client or an old library.
- A message queue where the producer doesn't inject context into message headers, or the consumer doesn't extract it.
- Mixed propagators: one service sends only a vendor format while the next expects `traceparent`.

The symptom is always the same: the trace stops at that hop, and the next service starts a new trace.

## Worked example: three services, one trace

1. The front end receives `GET /checkout` and starts a trace with id `4bf9...4736`. Its server span is the root.
2. It calls checkout with `traceparent: 00-4bf9...4736-<frontend client span id>-01`.
3. Checkout extracts the header, creates its server span as a child, and calls payment with a new `traceparent`: same trace id, its own client span as the parent.
4. Payment does the same. In the trace viewer you now see one waterfall with every span under trace id `4bf9...4736`.

## Try it

1. Run `docker run --rm -p 8080:80 kennethreitz/httpbin` or any echo service you trust, then send a request with a `traceparent` header: `curl -H 'traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01' http://localhost:8080/headers`.
2. Confirm the header arrives unchanged, and pick out the trace id, parent id and flags.
3. Look up `http.request.method` and `deployment.environment.name` on the semantic conventions site.
4. Clean up: stop the container with Ctrl+C.

## Common mistakes

- Leaving `service.name` unset.
- Writing dashboards for the stable names while some services still send the deprecated ones (`http.method`). Check what your instrumentation emits, and opt in where needed.
- Assuming baggage values appear on spans automatically.
- Putting user emails or tokens in baggage.
- Forgetting to propagate context through queues.

## Key terms

- **Resource**: attributes that describe what produced the telemetry.
- **Semantic conventions**: agreed names for attributes, spans and metrics.
- **Span kind**: the role of a span (server, client, internal, producer, consumer).
- **`traceparent`**: the W3C header carrying trace id, parent span id and flags.
- **Propagator**: the code that injects and extracts context.
- **Baggage**: key-value pairs that travel with a request.
