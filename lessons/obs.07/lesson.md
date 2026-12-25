# Zero-code instrumentation: language agents and eBPF with OBI

You have forty services in five languages, and the team that owns half of them is busy for the next quarter. Waiting for everyone to add SDK code means waiting forever. Zero-code instrumentation gets you request spans and metrics today, without touching application code. There are two ways to do it: a **language agent** that runs inside the process, and **eBPF** instrumentation that watches from the kernel.

An agent is like a sound engineer inside the band. eBPF is a microphone in the room that hears every instrument without touching it.

## What zero-code means

Zero-code instrumentation produces telemetry from the libraries and frameworks your service already uses: the web framework, HTTP clients, database drivers, message clients. You configure it with the standard OpenTelemetry environment variables (`OTEL_SERVICE_NAME`, `OTEL_EXPORTER_OTLP_ENDPOINT` and so on), not with code.

## Language agents

| Language | How you start it |
|---|---|
| Java | `java -javaagent:opentelemetry-javaagent.jar -jar app.jar` |
| Python | `opentelemetry-bootstrap -a install`, then `opentelemetry-instrument python app.py` |
| Node.js | `node --require @opentelemetry/auto-instrumentations-node/register app.js` |
| .NET | The OpenTelemetry .NET automatic instrumentation, set up with its install script and environment variables |
| Go | No runtime agent: Go compiles to a single binary, so use the SDK or eBPF |

For Python, the steps are:

```bash
pip install opentelemetry-distro opentelemetry-exporter-otlp
opentelemetry-bootstrap -a install      # installs instrumentation for the libraries it finds
export OTEL_SERVICE_NAME=checkout
export OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
opentelemetry-instrument python app.py
```

`opentelemetry-bootstrap` looks at the installed packages (Flask, `requests`, a database driver) and installs the matching instrumentation packages. `opentelemetry-instrument` then loads them and the SDK before your app starts. Agents run inside the process, so they see framework details such as the route template (`/orders/{id}`), and they propagate trace context for you.

## eBPF instrumentation with OBI

**eBPF** lets small, verified programs run inside the Linux kernel. **OpenTelemetry eBPF Instrumentation (OBI)** uses it to watch network calls of other processes and create:

- spans for HTTP, gRPC and some database protocols;
- **RED metrics** (rate, errors, duration) for those calls.

It works for any language, including compiled binaries you cannot change. OBI reached 1.0 in 2026. It started from Grafana Beyla, which Grafana Labs donated to OpenTelemetry.

What it needs:

- **Linux** with a reasonably recent kernel (check the OBI documentation for the current requirements);
- **elevated privileges**: it runs as a privileged container or with specific kernel capabilities, and must see the target processes (for example a shared process namespace in Docker, or a DaemonSet on Kubernetes);
- you tell it which processes to watch, for example by port or executable name.

Because OBI needs these privileges, treat it like any other node-level security tool: run it only where you trust it, and review its permissions.

## What you get, and what you don't

| | Zero-code gives you | You still need code for |
|---|---|---|
| Spans | Server and client spans for each request and call | Business steps such as "reserve stock" |
| Attributes | Method, route, status code, peer address | Order value, customer tier, product code |
| Metrics | Request rate, errors and duration | Business counters such as orders placed |

Start with zero-code, look at your traces, and add manual spans with the SDK only where you need business detail. They join the same trace because they share context.

## Choosing

- **Agent**: you own the runtime and can change how the process starts. Richest framework detail.
- **OBI**: many services in many languages, or binaries you can't change or restart with an agent. Same view for everything, with less detail.
- **SDK code**: business detail that no tool can guess.

On Kubernetes, the **OpenTelemetry Operator** can inject agents into pods with an annotation, so teams don't need to change their images. That is a topic of its own.

## Worked example: one Flask service, three ways

A small Flask checkout service runs in three ways:

1. **Plain**, `python app.py`: no telemetry.
2. **With the agent**, `opentelemetry-instrument python app.py`: each request produces a server span named after the method and route, such as `GET /checkout`, with HTTP attributes for the method and status code, plus HTTP server duration metrics. Python's instrumentation still uses the older attribute names (such as `http.method`) unless you set `OTEL_SEMCONV_STABILITY_OPT_IN=http`.
3. **Plain, next to an OBI container** that shares its process namespace: OBI sees the HTTP traffic and produces a server span and RED metrics for the same requests, without loading anything into the Python process.

The agent's span knows the route template; OBI's span is built from what it can see on the network. Both are exported over OTLP to the same Collector.

## Try it

1. Start a Python container: `docker run --rm -it -p 5000:5000 python:3.13-slim bash`.
2. Inside it, run `pip install flask opentelemetry-distro`, then `opentelemetry-bootstrap -a install`.
3. Create `app.py` with a Flask app that returns "ok" on `/`, listening on `0.0.0.0:5000`.
4. Run `OTEL_SERVICE_NAME=demo OTEL_TRACES_EXPORTER=console OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none opentelemetry-instrument python app.py`.
5. Open `http://localhost:5000/` and read the server span printed in the terminal.
6. Clean up: press Ctrl+C and type `exit`; the container is removed.

## Common mistakes

- Forgetting `opentelemetry-bootstrap`, so no library instrumentation is installed.
- Expecting zero-code to add business attributes.
- Running OBI without the privileges or process visibility it needs, then seeing no spans.
- Instrumenting the same calls with both an agent and OBI, which produces duplicate spans.

## Key terms

- **Zero-code instrumentation**: telemetry from libraries and frameworks without code changes.
- **Language agent**: a component loaded into the process at start-up that instruments libraries.
- **eBPF**: verified programs that run in the Linux kernel.
- **OBI**: OpenTelemetry eBPF Instrumentation.
- **RED metrics**: rate, errors and duration of requests.
