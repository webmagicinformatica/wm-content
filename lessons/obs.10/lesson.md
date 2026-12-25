# Collector deployment and sampling: agent and gateway, head and tail sampling

One Collector in a lab is easy. In production you have hundreds of pods, a trace backend that bills by the gigabyte, and a manager asking why you keep every successful health check but lost the one trace that showed a failed payment. Two decisions shape the answer: **where** Collectors run, and **which traces** you keep.

## Agent pattern

An **agent** Collector runs close to the application:

- as a **sidecar** container next to each app, or
- as a **DaemonSet** (one per node) on Kubernetes, or one per virtual machine.

Applications send OTLP to `localhost` or the node address, so the hop is short and cheap. Agents are good at local jobs: adding host and Kubernetes attributes (`k8s_attributes`, `resourcedetection`), collecting host metrics and reading log files from the node.

## Gateway pattern

A **gateway** is a central pool of Collectors behind a load balancer, scaled horizontally. It is the place for:

- heavier processing, such as tail sampling and redaction rules owned by one team;
- **credentials** for backends, so API keys are not spread across every node;
- one controlled exit point to each backend.

The common production setup combines both: **agents on every node forward to a gateway pool**, which exports to the backends.

## Head sampling

**Head sampling** decides whether to keep a trace when it **starts**, before anyone knows how it will end.

- In the SDK, the **TraceIdRatioBased** sampler keeps a fixed fraction of traces based on the trace id. Wrapped in **ParentBased**, a service follows the decision its caller already made (carried in the `traceparent` flags), so a trace is never half-kept.

```bash
export OTEL_TRACES_SAMPLER=parentbased_traceidratio
export OTEL_TRACES_SAMPLER_ARG=0.1     # keep 10% of new traces
```

- In the Collector, the **`probabilistic_sampler`** processor does a similar job on data it receives.

Head sampling is cheap: unsampled spans are never exported. Its weakness is that it is blind: a 10% sampler drops 90% of the failed and slow requests too.

## Tail sampling

**Tail sampling** decides **after** a trace is complete, so it can keep the interesting ones. The **`tail_sampling`** processor waits a short time for all spans of a trace, then applies **policies**:

```yaml
tail_sampling:
  decision_wait: 10s
  policies:
    - name: errors
      type: status_code
      status_code: {status_codes: [ERROR]}
    - name: slow
      type: latency
      latency: {threshold_ms: 1000}
    - name: baseline
      type: probabilistic
      probabilistic: {sampling_percentage: 5}
```

This keeps every trace with an error, every trace slower than one second, and 5% of the rest. Other policy types match attributes, limit the rate, or combine policies.

Head sampling is deciding at the door which guests to film. Tail sampling is filming everyone and keeping only the clips where something happened.

### The catch: all spans on one Collector

A trace's spans come from many services and can arrive at different gateway replicas. Tail sampling only works if **every span of a trace reaches the same Collector**. The standard answer is two layers:

1. A first layer with the **`loadbalancing` exporter**, using `routing_key: traceID`, which sends all spans of a trace to the same back-end replica (found by DNS or a Kubernetes service).
2. A second layer of Collectors running `tail_sampling`.

```yaml
exporters:
  loadbalancing:
    routing_key: traceID
    protocol:
      otlp:
        tls:
          insecure: true
    resolver:
      dns:
        hostname: otel-sampling
```

Tail sampling also holds traces in memory for `decision_wait`, so size those Collectors for your traffic.

## What sampling changes

If you compute request metrics from spans **after** sampling, they undercount: you only see the traces you kept. Compute span metrics **before** sampling, for example with the **`spanmetrics`** connector in the agent layer or before the tail-sampling step, and send those metrics on unsampled. Metrics stay accurate while traces are cut.

## Running Collectors well

- **Scale** gateways horizontally; watch CPU, memory and queue size.
- **Health checks**: enable the `health_check` extension and point your orchestrator's probes at it.
- **The Collector's own telemetry**: scrape its metrics (refused, dropped and failed items, queue size) and alert on export failures.
- **Fleets**: **OpAMP** (Open Agent Management Protocol) lets a central server see and update the configuration of many Collectors.

## Worked example: a three-tier trace setup

1. Each Kubernetes node runs an agent Collector as a DaemonSet. It adds pod attributes, runs `spanmetrics`, and forwards traces with the `loadbalancing` exporter.
2. A sampling layer of three Collectors receives whole traces and runs `tail_sampling` with the policies above.
3. Kept traces go to the trace backend; span metrics go to Prometheus.

A payment that failed is always kept. A thousand fast, successful checkouts become about fifty traces, and the request-rate chart still shows all thousand.

## Try it

1. Write a Collector configuration with an `otlp` receiver, the `tail_sampling` processor with the three policies above, and the `debug` exporter.
2. Validate it with `docker run --rm -v "$(pwd)/config.yaml:/etc/otelcol-contrib/config.yaml" otel/opentelemetry-collector-contrib:0.167.0 validate --config=/etc/otelcol-contrib/config.yaml`.
3. Change the latency threshold and think about how many traces you would keep from your own service.
4. Clean up: delete `config.yaml`.

## Common mistakes

- Tail sampling behind a plain round-robin load balancer, so spans of one trace are split and decisions are wrong.
- Computing span metrics after sampling.
- Head sampling without `ParentBased`, giving broken, half-kept traces.
- Putting backend credentials on every node instead of in a gateway.

## Key terms

- **Agent**: a Collector next to the app or on each node.
- **Gateway**: a central, scaled pool of Collectors.
- **Head sampling**: deciding at the start of a trace.
- **Tail sampling**: deciding after the trace is complete.
- **loadbalancing exporter**: routes all spans of a trace to the same Collector.
- **OpAMP**: a protocol for managing fleets of agents.
