# The OpenTelemetry Operator: Collectors and auto-instrumentation on Kubernetes

Thirty teams deploy to your Kubernetes cluster. You want every service to send traces, but asking each team to add an agent to its image, set environment variables and point at the right Collector means thirty tickets and thirty slightly different setups. The **OpenTelemetry Operator** lets you do it once: it runs Collectors from a custom resource and injects zero-code instrumentation into pods with one annotation. The Operator is a building manager who fits a smoke detector in every new flat as soon as it is let.

## Two custom resources

| Resource | What it does |
|---|---|
| **OpenTelemetryCollector** | Describes a Collector: its configuration and how to run it |
| **Instrumentation** | Describes how to instrument pods: exporter endpoint, propagators, sampler, per-language agent images |

An OpenTelemetryCollector runs in one of four **modes**:

- **deployment**: a scalable gateway pool;
- **daemonset**: one Collector per node, an agent;
- **statefulset**: stable identities, used with the target allocator for Prometheus scraping;
- **sidecar**: injected into application pods that ask for it with an annotation.

## Installing

The Operator's admission webhook needs TLS certificates, which are usually provided by **cert-manager**. Install cert-manager first, then the Operator, either with its Helm chart (`open-telemetry/opentelemetry-operator` from the OpenTelemetry Helm charts repository) or with the release manifest:

```bash
kubectl apply -f https://github.com/open-telemetry/opentelemetry-operator/releases/latest/download/opentelemetry-operator.yaml
```

For production, pin a specific release instead of `latest`, just as you would pin a Collector image.

## A Collector from a custom resource

```yaml
apiVersion: opentelemetry.io/v1beta1
kind: OpenTelemetryCollector
metadata:
  name: gateway
  namespace: observability
spec:
  mode: deployment
  config:
    receivers:
      otlp:
        protocols:
          grpc:
            endpoint: 0.0.0.0:4317
          http:
            endpoint: 0.0.0.0:4318
    processors:
      memory_limiter:
        check_interval: 1s
        limit_percentage: 80
        spike_limit_percentage: 20
    exporters:
      debug:
        sending_queue:
          batch:
            flush_timeout: 5s
    service:
      pipelines:
        traces:
          receivers: [otlp]
          processors: [memory_limiter]
          exporters: [debug]
```

The Operator creates the Deployment and a Service named `gateway-collector` with the OTLP ports.

## The Instrumentation resource

```yaml
apiVersion: opentelemetry.io/v1alpha1
kind: Instrumentation
metadata:
  name: default
  namespace: apps
spec:
  exporter:
    endpoint: http://gateway-collector.observability:4318
  propagators:
    - tracecontext
    - baggage
  sampler:
    type: parentbased_traceidratio
    argument: "0.25"
```

- **exporter.endpoint**: where instrumented pods send OTLP. Python and Node.js instrumentation use OTLP over HTTP, so point them at port 4318; check the Operator documentation for each language's default protocol.
- **propagators** and **sampler**: the same settings as the standard environment variables.
- Per-language sections (`python`, `java`, `nodejs`, `dotnet`, `go`) can set the agent image and extra environment variables.

## Injecting agents with an annotation

Add an annotation to the **pod template** of a Deployment:

```yaml
spec:
  template:
    metadata:
      annotations:
        instrumentation.opentelemetry.io/inject-python: "true"
```

Other languages use `inject-java`, `inject-nodejs` and `inject-dotnet`. Go uses `inject-go` with eBPF-based instrumentation, which also needs the target executable named in an annotation and elevated privileges.

When a pod is **created**, the Operator's mutating webhook:

1. adds an **init container** that copies the agent into a shared volume;
2. sets environment variables in the app container so the agent loads at start-up, with `OTEL_SERVICE_NAME`, the exporter endpoint and resource attributes such as pod and namespace names.

The webhook only acts on new pods, so existing pods must **restart** to pick it up: `kubectl rollout restart deployment/checkout -n apps`.

## The target allocator

A Collector can scrape Prometheus targets, but several replicas scraping the same targets would duplicate data. The **target allocator** shares scrape targets among Collector replicas, so each target is scraped once. With its Prometheus custom resource support turned on, it also reads **ServiceMonitor** and **PodMonitor** objects, so you can keep the monitors you already have.

## Adding Kubernetes context

The **k8s_attributes** processor (formerly `k8sattributes`) in the Collector looks up the pod that sent each item and adds pod, namespace, deployment and node names, so every signal can be filtered by workload. It needs RBAC permission to read pods and related objects.

## Alternatives

- The **OpenTelemetry Helm charts** for the Collector alone, without the Operator.
- The **opentelemetry-kube-stack** chart, which packages the Operator, Collectors and common settings for cluster-wide telemetry.

## Worked example: instrumenting a Python Deployment

1. Install cert-manager and the Operator.
2. Apply the `gateway` OpenTelemetryCollector in `observability` and the `default` Instrumentation in `apps`.
3. Add `instrumentation.opentelemetry.io/inject-python: "true"` to the checkout Deployment's pod template and apply it; the Deployment rolls out new pods.
4. `kubectl describe pod` on a new pod shows the extra init container and the `OTEL_` environment variables.
5. The gateway's debug output shows server spans from `checkout`, with `k8s.pod.name` and `k8s.namespace.name` resource attributes. Nobody changed the image: the platform team owns the Collector and the Instrumentation resource, and the application team added one annotation.

## Try it

1. Read the OpenTelemetry Operator page on opentelemetry.io and find the list of supported `inject-` annotations.
2. On a local kind cluster, install cert-manager and the Operator, then apply the two resources above.
3. Deploy any Python web app with the annotation and run `kubectl describe pod` on it.
4. Clean up: `kind delete cluster` (or delete the resources you created).

## Common mistakes

- Installing the Operator without cert-manager, so the webhook fails.
- Annotating the Deployment's own metadata instead of the pod template.
- Expecting running pods to be instrumented without a restart, for example when the Instrumentation resource is created after the pods started.
- Pointing HTTP-based agents at port 4317.
- Several Collector replicas scraping the same Prometheus targets without the target allocator.

## Key terms

- **OpenTelemetry Operator**: a Kubernetes operator that manages Collectors and instrumentation.
- **OpenTelemetryCollector**: the custom resource describing a Collector and its mode.
- **Instrumentation**: the custom resource describing how pods are instrumented.
- **Mutating webhook**: the Operator component that changes pods as they are created.
- **Target allocator**: shares Prometheus scrape targets among Collector replicas.
