# Observing workloads: events, logs, the Metrics API and Prometheus

A user reports that the app was slow for ten minutes this morning. Now it looks fine. Was a Pod restarted? Did a node run short of memory? Did the autoscaler hit its maximum? You can only answer if the cluster recorded what happened. Kubernetes gives you three kinds of signal, and each answers a different question.

Think of a building's security office: **events** are the incident log book, **logs** are the CCTV footage, and **metrics** are the gauges on the dashboard.

| Signal | Answers | Where it comes from |
|---|---|---|
| Events | What did Kubernetes do to my objects? | Controllers, the scheduler and the kubelet, stored by the API server |
| Logs | What did my app say? | Each container's stdout and stderr |
| Metrics | How much, how often, how fast? | metrics-server, the kubelet, kube-state-metrics, your app |

## Events

Events are short records of what happened to an object: scheduled, image pulled, container killed, probe failed, scaled.

```bash
kubectl events --for pod/web-7d9c6b5f4-x2klm   # one object
kubectl events --types=Warning -A                 # warnings everywhere
kubectl events -w                                 # watch new ones
```

The Events section at the bottom of `kubectl describe` shows the same records. Events **expire**, after an hour by default, so look soon, or collect them into longer-term storage if you need history.

## Logs

Containers should write logs to **stdout and stderr**. The kubelet keeps recent log files on the node, and rotates them, so they don't last long either.

```bash
kubectl logs deploy/web                    # one Pod of the Deployment
kubectl logs -l app=web --prefix --since=10m
kubectl logs web-7d9c6b5f4-x2klm --all-containers
kubectl logs web-7d9c6b5f4-x2klm --previous   # the crashed container
kubectl logs -f deploy/web                 # follow
```

`--previous` is the one people forget: after a restart, the current container's log starts fresh, and the error is in the previous one. For history, search and logs from Pods that no longer exist, run a **node agent** (usually a DaemonSet) that ships logs to a central store such as Loki, Elasticsearch or your cloud provider's logging service.

## Resource metrics: metrics-server

**metrics-server** collects current CPU and memory use from each kubelet and serves the **Metrics API** (`metrics.k8s.io/v1`, stable since v1.37). It powers `kubectl top` and the HorizontalPodAutoscaler.

```bash
kubectl top nodes
kubectl top pods --sort-by=memory
```

It keeps only the latest values, in memory. It is not a monitoring system: it has no history and no alerts.

## The Prometheus stack

For history, dashboards and alerts, most clusters run **Prometheus**, an open source monitoring system that **scrapes** (pulls) metrics over HTTP from `/metrics` endpoints and stores them as time series.

- **Your apps** expose their own metrics: requests, errors, latency.
- **The kubelet**, with its built-in **cAdvisor**, exposes container CPU, memory, throttling and volume usage.
- **kube-state-metrics** turns the state of objects into metrics: desired and available replicas, restarts, Pod phases, HPA replica counts.
- **Grafana** draws dashboards from Prometheus data.
- **Alertmanager** groups alerts that Prometheus rules fire and sends them to chat, email or paging tools.
- The **Prometheus Operator** manages all of this with custom resources. A **ServiceMonitor** tells Prometheus which Services to scrape:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: web
spec:
  selector:
    matchLabels:
      app: web
  endpoints:
  - port: http
    interval: 30s
```

`port` is the name of a port on the Service. Check which ServiceMonitor labels your Prometheus selects; many installs expect a particular label.

Don't mix up the two similar names: **metrics-server** measures **resource use right now**; **kube-state-metrics** reports **what objects look like**.

## What to watch first

| Signal | Why it matters | Example metric |
|---|---|---|
| Container restarts | Crashes and failed liveness probes | `kube_pod_container_status_restarts_total` |
| Pending Pods | Not enough capacity, or a scheduling rule that can't be met | `kube_pod_status_phase{phase="Pending"}` |
| OOM kills | Memory limits too low | `kube_pod_container_status_last_terminated_reason{reason="OOMKilled"}` |
| CPU throttling | CPU limits too low | `container_cpu_cfs_throttled_periods_total` |
| HPA at its maximum | No room left to scale | `kube_horizontalpodautoscaler_status_current_replicas` |
| Volume usage | A disk about to fill | `kubelet_volume_stats_used_bytes` |

For each service, also watch **RED**: the **rate** of requests, the **errors**, and the **duration** (latency). Alert on what users feel, such as errors and latency, rather than on every CPU spike.

## Traces and a web UI

When one request passes through several services, **traces** show where the time went. **OpenTelemetry** is the open standard for producing and collecting traces (and metrics and logs) from your code.

For a web view of the cluster, the Kubernetes Dashboard project has been archived; **Headlamp** is the recommended Kubernetes web UI.

## Try it

You need a practice cluster with metrics-server installed (on kind, follow its documentation for the kubelet TLS flag) and kubectl.

1. Create a Deployment: `kubectl create deployment web --image=nginx:1.29 --replicas=2`.
2. Read its events: `kubectl events --for deployment/web`, then for one of its Pods.
3. Read logs from all its Pods: `kubectl logs -l app=web --prefix`.
4. Break it on purpose: `kubectl set image deployment/web nginx=nginx:does-not-exist`, then `kubectl events --types=Warning`.
5. Check resource use: `kubectl top pods`.
6. Clean up: `kubectl delete deployment web`.

## Common mistakes

- Looking for events from yesterday: they have expired.
- Forgetting `--previous` and reading the log of the fresh container instead of the crashed one.
- Writing logs to files inside the container, where `kubectl logs` and log agents don't see them.
- Treating metrics-server as monitoring: it has no history and no alerts.

## Key terms

- **Event**: a short-lived record of something that happened to an object.
- **metrics-server**: serves current CPU and memory through the Metrics API.
- **kube-state-metrics**: exposes the state of Kubernetes objects as metrics.
- **Prometheus**: scrapes and stores metrics, and evaluates alert rules.
- **ServiceMonitor**: a Prometheus Operator resource that says what to scrape.
- **OpenTelemetry**: an open standard for traces, metrics and logs.
