# Lab: Zero-code OpenTelemetry for the shop with opentelemetry-instrument

**Goal**: add OpenTelemetry to both shop services without changing a line of `app.py`, read the spans they produce, find the trace id that ties a checkout in the shop to its call into the inventory service, and send the spans over OTLP to an OpenTelemetry Collector.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 30 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running.

## Step 1: Add the OpenTelemetry packages to the image

Replace the whole of `app/requirements.txt` with:

```text
flask==3.1.3
requests==2.34.2
prometheus-client==0.27.0
opentelemetry-distro==0.67b2
opentelemetry-exporter-otlp==1.46.2
```

- `opentelemetry-distro` brings the SDK, the `opentelemetry-instrument` launcher and `opentelemetry-bootstrap`.
- `opentelemetry-exporter-otlp` sends telemetry over OTLP (HTTP and gRPC).

Replace the whole of `app/Dockerfile` with:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && opentelemetry-bootstrap -a install
COPY app.py .
EXPOSE 8080
CMD ["opentelemetry-instrument", "python", "app.py"]
```

- `opentelemetry-bootstrap -a install` looks at the installed packages (Flask, requests, urllib3 and so on) and installs the matching instrumentation libraries.
- `opentelemetry-instrument python app.py` starts the app with those instrumentations switched on. `app.py` itself is unchanged.

## Step 2: Print spans to the console first

Before adding a Collector, print spans in each container's log, which is the quickest way to see what zero-code instrumentation produces. In `compose.yaml`, give the `shop` service this `environment` (the inventory service gets the same with `ROLE: inventory` and `OTEL_SERVICE_NAME: inventory`):

```yaml
    environment:
      ROLE: shop
      OTEL_SERVICE_NAME: shop
      OTEL_TRACES_EXPORTER: console
      OTEL_METRICS_EXPORTER: none
      OTEL_LOGS_EXPORTER: none
      OTEL_SEMCONV_STABILITY_OPT_IN: http
```

- `OTEL_SERVICE_NAME` sets the `service.name` resource attribute, the one attribute every service must have.
- `console` prints each finished span as JSON. Metrics and logs are off for now (the app's Prometheus metrics keep working as before).
- `OTEL_SEMCONV_STABILITY_OPT_IN=http` makes the Python HTTP instrumentations use the stable HTTP semantic conventions (`http.request.method`, `http.response.status_code`, `url.full`). Without it they still use the older names (`http.method`, `http.status_code`).

Rebuild and restart both services:

```bash
docker compose up -d --build shop inventory
```

## Step 3: Read the spans and find the shared trace id

Wait 10 seconds, then read the inventory's recent spans:

```bash
docker compose logs inventory --no-log-prefix --since 10s | grep -E '"name"|"trace_id"|"parent_id"|"kind"|http.route' | head -n 10
```

Each span has a `name` (`GET /reserve`), a `kind` (`SpanKind.SERVER`: it handled an incoming request), a `trace_id`, its own `span_id` and a `parent_id`.

Now look at the shop:

```bash
docker compose logs shop --no-log-prefix --since 10s | grep -E '"name"|"trace_id"|"parent_id"|"kind"' | head -n 12
```

A checkout produces two spans in the shop: a `SERVER` span `GET /checkout` with `parent_id: null` (it is the root of the trace) and a `CLIENT` span `GET` for the call to the inventory. Pick one inventory span and search for its trace id in the shop's log (copy the hex value without the `0x`):

```bash
docker compose logs shop --no-log-prefix | grep -c '<paste-trace-id-here>'
```

It finds the same trace id in the shop. The inventory span's `parent_id` is the `span_id` of the shop's `CLIENT` span. The requests instrumentation put a `traceparent` header on the outgoing call, and the Flask instrumentation in the inventory read it: that is context propagation, done for you.

Look at one `CLIENT` span's attributes: `http.request.method`, `url.full`, `server.address`, `server.port` and `http.response.status_code`. These are semantic convention names, so any tool knows what they mean. The resource shows `service.name`, `telemetry.sdk.language: python` and `telemetry.sdk.version`.

## Step 4: Add an OpenTelemetry Collector

Printing to the console doesn't scale. Make a folder for the Collector's configuration:

```bash
mkdir -p otel
```

Create `otel/collector.yaml`:

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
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

- The `otlp` receiver accepts OTLP over gRPC (4317) and HTTP (4318). `0.0.0.0` makes it listen on every interface of the container, so other containers can reach it.
- The `debug` exporter prints what the Collector receives; `verbosity: detailed` prints every attribute.
- A component only runs when a pipeline uses it: here one `traces` pipeline from `otlp` to `debug`.

## Step 5: Send the spans over OTLP

Replace the whole of `compose.yaml` with this version. It adds the `otel-collector` service and switches both apps from `console` to `otlp`, sending to the Collector over HTTP:

```yaml
services:
  prometheus:
    image: prom/prometheus:v3.17.0
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --web.enable-lifecycle
    volumes:
      - ./prometheus:/etc/prometheus:ro
    ports:
      - "9090:9090"
  node-exporter:
    image: prom/node-exporter:v1.13.1
    ports:
      - "9100:9100"
  alertmanager:
    image: prom/alertmanager:v0.35.1
    volumes:
      - ./alertmanager:/etc/alertmanager:ro
    ports:
      - "9093:9093"
  webhook:
    image: python:3.13-slim
    command: ["python", "-u", "/receiver.py"]
    volumes:
      - ./webhook/receiver.py:/receiver.py:ro
  blackbox-exporter:
    image: prom/blackbox-exporter:v0.30.0
    ports:
      - "9115:9115"
  grafana:
    image: grafana/grafana:13.4.1
    volumes:
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - ./grafana/dashboards:/var/lib/grafana/dashboards:ro
    ports:
      - "3000:3000"
  otel-collector:
    image: otel/opentelemetry-collector-contrib:0.167.0
    command: ["--config=/etc/otelcol-contrib/config.yaml"]
    volumes:
      - ./otel/collector.yaml:/etc/otelcol-contrib/config.yaml:ro
    ports:
      - "4317:4317"
      - "4318:4318"
  shop:
    build: ./app
    environment:
      ROLE: shop
      OTEL_SERVICE_NAME: shop
      OTEL_TRACES_EXPORTER: otlp
      OTEL_EXPORTER_OTLP_ENDPOINT: http://otel-collector:4318
      OTEL_EXPORTER_OTLP_PROTOCOL: http/protobuf
      OTEL_METRICS_EXPORTER: none
      OTEL_LOGS_EXPORTER: none
      OTEL_SEMCONV_STABILITY_OPT_IN: http
    ports:
      - "8080:8080"
  inventory:
    build: ./app
    environment:
      ROLE: inventory
      OTEL_SERVICE_NAME: inventory
      OTEL_TRACES_EXPORTER: otlp
      OTEL_EXPORTER_OTLP_ENDPOINT: http://otel-collector:4318
      OTEL_EXPORTER_OTLP_PROTOCOL: http/protobuf
      OTEL_METRICS_EXPORTER: none
      OTEL_LOGS_EXPORTER: none
      OTEL_SEMCONV_STABILITY_OPT_IN: http
  loadgen:
    image: curlimages/curl:8.17.0
    entrypoint: ["sh", "-c", "while true; do curl -s -o /dev/null http://shop:8080/checkout; curl -s -o /dev/null http://shop:8080/; sleep 0.5; done"]
```

Check the Collector configuration, then start everything:

```bash
docker compose run --rm otel-collector validate --config=/etc/otelcol-contrib/config.yaml
docker compose up -d
```

`validate` prints nothing when the file is valid (it prints the error otherwise). After 20 seconds, count what the Collector received:

```bash
docker compose logs otel-collector --no-log-prefix --since 30s | grep -E -- '-> service.name|^ +Name +:|^ +Kind' | sort | uniq -c
```

You see `service.name: Str(shop)` and `Str(inventory)`, span names `GET /`, `GET /checkout`, `GET /reserve` and `GET`, and the kinds `Server` and `Client`. Now find the trace ids that appear most often:

```bash
docker compose logs otel-collector --no-log-prefix --since 30s | grep 'Trace ID' | awk '{print $NF}' | sort | uniq -c | sort -rn | head -n 3
```

Each of the top ids appears 3 times: the shop's `SERVER` span, its `CLIENT` span and the inventory's `SERVER` span are one trace.

## Check your work

- A shop span and an inventory span share one trace id, and you can explain how the id got from one service to the other.
- The Collector's log shows spans received over OTLP from both `shop` and `inventory`.

## Clean up

Keep everything: the next lab adds your own spans and metrics to this setup, and later labs send these traces to a trace backend. When you stop for the day, run `docker compose down` and stop the Codespace.
