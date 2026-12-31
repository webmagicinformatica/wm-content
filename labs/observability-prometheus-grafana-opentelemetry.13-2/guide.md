# Lab: Auto-instrument the shop on Kubernetes with the OpenTelemetry Operator

**Goal**: install cert-manager and the OpenTelemetry Operator in your kind cluster, run a Collector from an `OpenTelemetryCollector` resource, describe Python instrumentation in an `Instrumentation` resource, and add tracing to the shop with one annotation, without changing its image.

**Where and cost**: the kind cluster from the kube-prometheus-stack lab, in a 4-core GitHub Codespace or on your own computer. About 45 minutes. No cost beyond your Codespaces hours.

**Before you start**

You need the `obs` cluster with the shop deployed in the `shop` namespace, from the previous lab. If you deleted it, repeat Steps 1, 2 and 5 of that lab (create the cluster, build and load the image, apply `k8s/shop.yaml`); kube-prometheus-stack isn't needed here.

## Step 1: Install cert-manager

The Operator changes pods as they are created through an admission webhook, and Kubernetes only calls webhooks over TLS. cert-manager issues the webhook's certificate.

```bash
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.22.0/cert-manager.yaml
kubectl wait --for=condition=Available deployment --all -n cert-manager --timeout=300s
```

## Step 2: Install the OpenTelemetry Operator

```bash
kubectl apply -f https://github.com/open-telemetry/opentelemetry-operator/releases/download/v0.165.0/opentelemetry-operator.yaml
kubectl wait --for=condition=Available deployment --all -n opentelemetry-operator-system --timeout=300s
kubectl get crd | grep opentelemetry
```

The last command lists the Operator's custom resources, including `opentelemetrycollectors.opentelemetry.io` and `instrumentations.opentelemetry.io`. There is also a Helm chart (`open-telemetry/opentelemetry-operator`) if you prefer Helm.

## Step 3: Run a Collector from a custom resource

Create `k8s/collector.yaml`:

```yaml
apiVersion: opentelemetry.io/v1beta1
kind: OpenTelemetryCollector
metadata:
  name: otel
  namespace: shop
spec:
  mode: deployment
  image: otel/opentelemetry-collector-contrib:0.167.0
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
        verbosity: detailed
    service:
      pipelines:
        traces:
          receivers: [otlp]
          processors: [memory_limiter]
          exporters: [debug]
```

- `mode: deployment` runs the Collector as a Deployment with a Service in front. The other modes are `daemonset` (one per node, for node-level data such as logs), `statefulset` (for the target allocator) and `sidecar` (injected next to an app container).
- `image` pins the contrib distribution you have used all along. Without it, the Operator uses its own default image, which has fewer components.
- `config` is an ordinary Collector configuration. The Operator writes it to a ConfigMap and creates Services for the receiver ports.

Apply it. The Operator's webhook may need a few seconds after installation; if `kubectl apply` reports a webhook error, run it again.

```bash
kubectl apply -f k8s/collector.yaml
kubectl rollout status deployment/otel-collector -n shop
kubectl get svc -n shop
```

The Operator created a Deployment `otel-collector` and Services including `otel-collector` (ports 4317 and 4318) and `otel-collector-monitoring` (port 8888, the Collector's own metrics).

## Step 4: Describe the instrumentation

Create `k8s/instrumentation.yaml`:

```yaml
apiVersion: opentelemetry.io/v1alpha1
kind: Instrumentation
metadata:
  name: python
  namespace: shop
spec:
  exporter:
    endpoint: http://otel-collector:4318
  propagators:
    - tracecontext
    - baggage
  sampler:
    type: parentbased_traceidratio
    argument: "1"
  python:
    env:
      - name: OTEL_METRICS_EXPORTER
        value: none
      - name: OTEL_LOGS_EXPORTER
        value: none
```

- `exporter.endpoint` points at the Collector's Service. Python sends OTLP over HTTP, so it uses port 4318.
- `propagators` and `sampler` become the standard `OTEL_PROPAGATORS` and `OTEL_TRACES_SAMPLER` variables; here every trace is sampled.
- `python.env` adds variables for Python apps only. This lab sends traces only, so metrics and logs export is off.

Apply it:

```bash
kubectl apply -f k8s/instrumentation.yaml
kubectl get instrumentation -n shop
```

Nothing changes yet: an Instrumentation resource only describes what to inject.

## Step 5: Annotate the Deployments

The annotation goes on the **pod template**, not on running pods. Changing the template makes Kubernetes roll out new pods, and the webhook changes those as they are created:

```bash
kubectl patch deployment shop inventory -n shop --type merge \
  -p '{"spec":{"template":{"metadata":{"annotations":{"instrumentation.opentelemetry.io/inject-python":"true"}}}}}'
kubectl rollout status deployment/shop deployment/inventory -n shop
```

Annotating a pod that is already running would do nothing: the webhook only acts when a pod is created. If you add the annotation to a namespace instead, pods pick it up only when they are next recreated, for example with `kubectl rollout restart`.

Look at what the Operator added to a new shop pod:

```bash
POD=$(kubectl get pod -n shop -l app=shop -o jsonpath='{.items[-1:].metadata.name}')
kubectl get pod -n shop $POD -o jsonpath='{.spec.initContainers[*].name}{"\n"}'
kubectl get pod -n shop $POD -o jsonpath='{range .spec.containers[0].env[*]}{.name}{"\n"}{end}'
```

- An init container, `opentelemetry-auto-instrumentation-python`, copies the OpenTelemetry Python packages into a shared volume before the app starts.
- The app container gets `PYTHONPATH` pointing at those packages, so Python loads the instrumentation at start-up, plus `OTEL_SERVICE_NAME`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_TRACES_SAMPLER` and `OTEL_RESOURCE_ATTRIBUTES`.

The image is unchanged: the same `obs-lab-shop:1` you loaded in the previous lab, started with plain `python app.py`.

## Step 6: Read the spans in the Collector's logs

The load generator keeps calling the shop. After half a minute, read the Collector's output:

```bash
kubectl logs -n shop deploy/otel-collector --since=30s | grep -E "Name +:|k8s\.(deployment|pod|namespace)\.name|-> service\.name" | sort | uniq -c
```

The last part of the command counts identical lines. You see span names `GET /checkout`, `GET` (the call to inventory), `GET /reserve` and `reserve_stock` (the app's manual span, now recorded because the SDK is loaded), with resource attributes such as:

```text
-> k8s.deployment.name: Str(shop)
-> k8s.namespace.name: Str(shop)
-> k8s.pod.name: Str(shop-...)
-> service.name: Str(shop)
```

The Operator put the Kubernetes names into `OTEL_RESOURCE_ATTRIBUTES` when it created the pod, so every span says where it came from. For workloads that aren't injected, the Collector's `k8s_attributes` processor (formerly `k8sattributes`) adds the same names by looking up the sender's IP address in the Kubernetes API; it needs a ClusterRole that allows reading pods and namespaces.

In a real cluster, the Collector would export to Tempo or another backend instead of `debug`, typically with a DaemonSet Collector on each node forwarding to a central Deployment.

## Check your work

- The shop pods have the init container `opentelemetry-auto-instrumentation-python`.
- The Collector's logs show spans from both `shop` and `inventory`, with `k8s.deployment.name`, `k8s.namespace.name` and `k8s.pod.name`.

## Clean up

Stop the port forwards with `pkill -f "kubectl port-forward"` (they hold ports 9090 and 3000), then delete the cluster with `kind delete cluster --name obs`. Start the Compose stack again with `docker compose start` for the next labs, and stop the Codespace when you finish for the day.
