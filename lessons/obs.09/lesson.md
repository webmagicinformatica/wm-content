# Collector processors in practice: memory_limiter, filter, transform with OTTL, and batching

Your Collector crashes every evening when traffic peaks. Half of the spans it does keep are health checks from the load balancer, and a security review just found customer email addresses in span attributes. All three problems are solved by **processors**, the middle stage of a Collector pipeline. This page shows which processors to use and in what order.

Processors are the security check and packing table: first make sure the hall isn't overfull, then remove what shouldn't travel, then pack the boxes tightly at the loading bay.

## The recommended order

```yaml
processors: [memory_limiter, resource, filter/health, transform/redact]
```

1. **`memory_limiter` first**, so the Collector refuses new data before it runs out of memory.
2. **Processors that drop or change data** next (`resource`, `attributes`, `filter`, `transform`, `k8s_attributes`), so you don't spend effort on data you are about to drop.
3. **Sampling** last among the processors, if you use it (`tail_sampling`).
4. **Batching after the processors**, in each exporter's sending queue, so the final data leaves in fewer, larger exports.

## memory_limiter: protect the process

```yaml
memory_limiter:
  check_interval: 1s
  limit_percentage: 80
  spike_limit_percentage: 20
```

The processor checks memory use every `check_interval`. When use passes the soft limit (the limit minus the spike allowance), it starts refusing data, and receivers return an error so senders can retry later. If use passes the hard limit, it also forces garbage collection. Without it, a traffic spike can make the Collector run out of memory and be killed, losing everything it held. Percentages are of the memory available to the process, which suits containers with memory limits.

## Batching, queues and retries in the exporter

Fewer, bigger exports are far more efficient for networks and backends. The Collector now does this batching in each exporter's **sending queue**, one of the **exporter helper** settings that most exporters share:

```yaml
exporters:
  otlp_grpc/tempo:
    endpoint: tempo:4317
    tls:
      insecure: true
    sending_queue:
      batch:
        flush_timeout: 5s
    retry_on_failure:
      enabled: true
```

- `sending_queue`: a buffer of requests waiting to be sent, so short backend outages don't lose data. Its `batch` block groups them: `flush_timeout` sends whatever has collected after that long, `min_size` and `max_size` bound a batch, and `sizer` says whether sizes count `items`, `bytes` or `requests`.
- `retry_on_failure`: retries with back-off when the backend fails.
- `timeout`: how long one send may take.

Batching moved into the exporter because the queue does more than the old processor could. The processor counted items only, so it couldn't limit a batch by bytes, and its in-memory queue had no back-pressure, error propagation or persistence. The exporter queue has all of these.

After the switch, the queue holds smaller, unbatched requests, so you may need to raise its `queue_size`. Watch `otelcol_exporter_queue_size` against `otelcol_exporter_queue_capacity` in the Collector's own metrics. The `prometheus` exporter is scraped rather than pushing, so it needs no batching.

Older configurations use the **`batch` processor** instead. It is deprecated, logs a warning at start-up, and is planned for removal in v0.177.0; most exporters are planned to batch by default from v0.171.0. A `queue_batch` processor remains for the few cases where batching in a processor still makes sense, such as before an aggregating processor or when several exporters should share one batch.

## resource and attributes: add, change, delete

```yaml
resource:
  attributes:
    - key: deployment.environment.name
      value: production
      action: upsert
attributes/strip-auth:
  actions:
    - key: http.request.header.authorization
      action: delete
```

- **`resource`** changes resource attributes, which describe the source (set the environment for everything passing through).
- **`attributes`** changes span, log or metric attributes (delete a header that carries a token).
- Actions include `insert`, `update`, `upsert`, `delete` and `hash`. `hash` replaces a value with its hash, so you can still group by it without storing the value itself.

## filter: drop what you don't need

The `filter` processor drops telemetry that matches **OTTL** conditions:

```yaml
filter/health:
  error_mode: ignore
  traces:
    span:
      - 'attributes["url.path"] == "/healthz"'
  logs:
    log_record:
      - 'severity_number < SEVERITY_NUMBER_INFO'
```

Anything matching a condition is dropped: here, health-check spans and debug-level logs. `error_mode: ignore` logs a condition error and carries on instead of failing the pipeline.

## transform with OTTL: fix and redact

The **OpenTelemetry Transformation Language (OTTL)** is a small language of functions and conditions that runs on a **context**: `resource`, `span`, `spanevent`, `metric`, `datapoint` or `log`.

```yaml
transform/redact:
  error_mode: ignore
  trace_statements:
    - context: span
      statements:
        - replace_pattern(attributes["user.email"], "^.*$", "redacted")
        - delete_key(attributes, "user.password")
        - set(attributes["app.region"], "eu") where resource.attributes["cloud.region"] == "eu-west-1"
```

Useful functions:

- `set(target, value)` sets an attribute or field;
- `delete_key(map, key)` removes one key;
- `replace_pattern(target, regex, replacement)` rewrites part of a value, such as masking card numbers;
- conditions with `where` apply a statement only to matching items.

Redacting in the Collector means personal data never reaches your backend. It does not replace fixing the code that added it.

## Where did it come from? k8s_attributes and resourcedetection

- **`resourcedetection`** adds attributes about the host or cloud the Collector runs on (host name, cloud provider, region).
- **`k8s_attributes`** (formerly `k8sattributes`) looks up the pod that sent the data and adds pod, namespace, deployment and node names, so every signal can be filtered by workload.

## Worked example: two spans through the pipeline

A checkout service sends two spans to a Collector with `[memory_limiter, filter/health, transform/redact]` and an exporter that batches in its sending queue:

1. `GET /healthz` from the load balancer: memory is fine, so it passes the limiter; `filter/health` matches `url.path == "/healthz"` and drops it.
2. `POST /checkout` with `user.email=asha@example.com`: it passes the filter; `transform/redact` replaces the email with `redacted`.
3. The exporter's sending queue packs the surviving span with others into a batch and sends it.

In the trace backend, there are no health checks and no email addresses.

## Try it

1. Write a Collector configuration with an `otlp` receiver, a traces pipeline with `memory_limiter` and a `filter` for `/healthz`, and the `debug` exporter batching in its queue:
   ```yaml
   exporters:
     debug:
       verbosity: detailed
       sending_queue:
         batch:
           flush_timeout: 5s
   ```
2. Validate it: `docker run --rm -v "$(pwd)/config.yaml:/etc/otelcol-contrib/config.yaml" otel/opentelemetry-collector-contrib:0.167.0 validate --config=/etc/otelcol-contrib/config.yaml`.
3. Move `memory_limiter` to the end of the processor list and read the configuration again: think about what goes wrong under load. Then move it back.
4. Clean up: delete `config.yaml`.

## Common mistakes

- No `memory_limiter`, or placing it after other processors.
- Filtering after `tail_sampling`, which wastes memory and work on data you then drop.
- Keeping the deprecated `batch` processor alongside exporter batching, instead of moving batching to the exporter.
- Moving batching to the exporter without checking the queue: compare `otelcol_exporter_queue_size` with `otelcol_exporter_queue_capacity`.
- Writing OTTL against the wrong context, so the attribute is never found.
- Trusting the Collector to fix personal data forever instead of fixing the source.
- Not choosing `error_mode` deliberately: the default, `propagate`, returns an error when a statement fails, while `ignore` logs it and carries on.

## Key terms

- **memory_limiter**: a processor that refuses data before the Collector runs out of memory.
- **Exporter batching**: grouping items into fewer, larger exports in the exporter's sending queue; it replaces the deprecated `batch` processor.
- **OTTL**: the OpenTelemetry Transformation Language.
- **Context**: the kind of item an OTTL statement runs on.
- **Sending queue**: an exporter's buffer for requests waiting to be sent, where batching also happens.
