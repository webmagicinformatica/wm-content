# Telemetry on Kubernetes: Prometheus, OpenTelemetry, Fluent Bit and where signals go

A Pod in your cluster gets slow, then restarts. You want three things: a graph of what changed, the error message, and the path of the request that failed. Each comes from a different signal, and each signal leaves the cluster by a different route. Knowing those routes tells you which tool to install and where to look.

## Metrics: two different jobs

Kubernetes has two separate metrics paths, and they are easy to confuse.

**metrics-server** collects current CPU and memory use from each kubelet and serves it through the **Metrics API**. `kubectl top` and the Horizontal Pod Autoscaler (HPA) read it. It keeps **no history**, so it is not a monitoring system.

**Prometheus** is the monitoring path. It **scrapes** (pulls) metrics over HTTP from `/metrics` endpoints and stores them as time series. Typical targets:

- **Your applications**, instrumented with a Prometheus client library or OpenTelemetry.
- **kube-state-metrics**, which turns the state of Kubernetes objects into metrics: desired and available replicas of a Deployment, Pod phases, restarts.
- **node exporter**, which reports node health: CPU, memory, disk and network.

**Grafana** draws dashboards from Prometheus data. With the **Prometheus Operator** you don't edit scrape configuration by hand: a **ServiceMonitor** (for Services) or **PodMonitor** (for Pods) resource tells Prometheus what to scrape.

| | metrics-server | Prometheus |
|---|---|---|
| Data | Current CPU and memory | Any metric you expose |
| History | None | Stored time series |
| Used by | `kubectl top`, HPA | Dashboards, alerts, queries |

Most clusters run both.

## Logs: from standard output to a store

1. A container writes logs to **stdout** and **stderr**. It doesn't manage log files itself.
2. The container runtime stores that output in **files on the node**. `kubectl logs` reads them from there (`--previous` shows the last run of a restarted container).
3. Those files live and die with the node. To keep logs, run a **node-level agent** as a **DaemonSet** (one Pod per node). **Fluent Bit** and **Fluentd** are the common choices.
4. The agent reads the files, adds Kubernetes metadata such as namespace, Pod and labels, and ships the logs to a backend such as **Loki** or **Elasticsearch**, where you can search them.

Fluentd is a CNCF graduated project, and Fluent Bit is a lightweight sub-project of Fluentd. Loki comes from Grafana Labs and is not a CNCF project.

## Traces: through the OpenTelemetry Collector

Traces need the application's help. You instrument the code with **OpenTelemetry** (a CNCF incubating project) and it sends spans over **OTLP** to an **OpenTelemetry Collector**. The Collector exports them to a trace store: **Jaeger** (CNCF graduated), **Grafana Tempo**, or a vendor's service.

The Collector is not only for traces. Each pipeline has **receivers** (how data comes in), **processors** (batching, filtering, adding attributes) and **exporters** (where it goes), and it can carry metrics and logs as well. A common layout is a Collector **DaemonSet** as an agent on every node plus a central **gateway** Deployment that batches and routes data for the whole cluster.

## Events: the short-lived fourth source

Kubernetes **events** are the messages you see at the bottom of `kubectl describe`: scheduling failures, image pulls, probe failures. The API server keeps them for about **one hour** by default. If you need them later, export them to your log or monitoring system.

## Worked example: a ServiceMonitor

Your app `octo-app` exposes metrics on a Service port named `metrics`. With the Prometheus Operator installed, this resource asks Prometheus to scrape it every 30 seconds:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: octo-app
  namespace: octo
spec:
  selector:
    matchLabels:
      app: octo-app
  endpoints:
  - port: metrics
    path: /metrics
    interval: 30s
```

- `selector` picks every Service in the namespace with the label `app: octo-app`.
- `endpoints` names the Service port, the path and the scrape interval.
- The Operator turns this into Prometheus scrape configuration. Which ServiceMonitors a Prometheus instance picks up is set on its own Prometheus resource, so check the selector your installation uses.

## Try it

You need a running cluster (a local kind cluster is fine) and kubectl.

1. Create a Pod that logs: `kubectl run logger --image=busybox --restart=Never -- sh -c 'for i in 1 2 3; do echo hello $i; sleep 1; done'`.
2. Read its output from the node: `kubectl logs logger`.
3. List recent events, newest last: `kubectl get events --sort-by=.metadata.creationTimestamp`.
4. Try `kubectl top pods`. If it says the Metrics API is not available, metrics-server isn't installed; that is the separate metrics path described above.
5. Clean up: `kubectl delete pod logger`.

## Exam tips

- metrics-server feeds the Metrics API for `kubectl top` and the HPA and keeps no history; Prometheus is for monitoring. Exam questions often contrast the two.
- Container logs go to stdout and stderr and are stored on the node; a DaemonSet agent such as Fluent Bit ships them before the node disappears.
- kube-state-metrics reports object state; node exporter reports node health.
- The OpenTelemetry Collector receives, processes and exports all three signals; Jaeger stores traces.
- Know the CNCF status: Prometheus, Fluentd and Jaeger graduated; OpenTelemetry incubating.

## Key terms

- **Scrape**: Prometheus pulling metrics from an HTTP endpoint.
- **Metrics API**: the API served by metrics-server for current resource use.
- **ServiceMonitor**: a Prometheus Operator resource that defines scrape targets.
- **DaemonSet**: a workload that runs one Pod on every node.
- **OTLP**: the OpenTelemetry Protocol.
- **Collector**: the OpenTelemetry component with receivers, processors and exporters.
