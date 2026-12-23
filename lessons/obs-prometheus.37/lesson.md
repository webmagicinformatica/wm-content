# Prometheus on Kubernetes: the Operator, ServiceMonitor and kube-state-metrics

A pod restarts five times in an hour, a deployment runs with one replica instead of three, and a node is short of memory. On a Kubernetes cluster these problems come and go in minutes, and the pods involved may not exist by the time you look. Prometheus is the most common way to watch a cluster, but it needs several sources of metrics and a way to keep up with targets that change all the time.

## What to monitor in a cluster

| Layer | Source of metrics | Example metric |
|---|---|---|
| Nodes | Node exporter, run as a **DaemonSet** (one pod per node) | `node_memory_MemAvailable_bytes` |
| Containers | **cAdvisor**, built into the kubelet on every node | `container_cpu_usage_seconds_total` |
| Object state | **kube-state-metrics**, which reads the Kubernetes API server | `kube_deployment_status_replicas_available` |
| Control plane | The API server, scheduler, controller manager and etcd expose their own `/metrics` | `apiserver_request_total` |

The difference between the last three matters:

- **cAdvisor** measures what containers *use*: CPU, memory, network and filesystem. It is part of the kubelet, so there is nothing extra to install.
- **kube-state-metrics** reports what the API server *says*: desired and available replicas, pod phases, container restarts, job completions. It runs as its own deployment in the cluster, and it does not measure resource usage.
- The **node exporter** reports on the machine itself: CPU, memory, disks and network of each node.

## Finding targets: kubernetes_sd_configs

Prometheus discovers targets with `kubernetes_sd_configs`. The `role` decides what becomes a target: `node`, `service`, `pod`, `endpoints`, `endpointslice` or `ingress`. Each target comes with `__meta_kubernetes_*` labels, such as the namespace, pod name and annotations, which relabeling can keep, drop or copy into normal labels.

Many setups use the pod annotation `prometheus.io/scrape: "true"` to mark pods that should be scraped. This is a **convention**, not a built-in feature. It only works because the scrape configuration contains a relabel rule like this one:

```yaml
scrape_configs:
  - job_name: kubernetes-pods
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: "true"
```

Without such a rule, the annotation does nothing.

## The Prometheus Operator

Writing and reloading `prometheus.yml` by hand for a whole cluster is hard work. The Prometheus Operator runs inside the cluster and manages Prometheus for you through Kubernetes custom resources:

- **Prometheus**: describes a Prometheus server (replicas, retention, which monitors and rules it should pick up). The Operator runs it as a StatefulSet.
- **Alertmanager**: describes an Alertmanager cluster.
- **ServiceMonitor**: tells Prometheus to scrape the endpoints behind Services that match a label selector.
- **PodMonitor**: the same, but selects pods directly, for workloads without a Service.
- **PrometheusRule**: holds recording and alerting rules as a Kubernetes object.

The Operator watches these objects, turns them into Prometheus configuration and triggers a reload. Teams then add monitoring by applying a small YAML file next to their app, instead of editing a central config.

## A worked example: a ServiceMonitor

Say the app `octo-app` has a Service labelled `app: octo-app` with a port named `http-metrics`. This ServiceMonitor asks Prometheus to scrape it every 30 seconds:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: octo-app
  labels:
    release: monitoring
spec:
  selector:
    matchLabels:
      app: octo-app
  endpoints:
    - port: http-metrics
      interval: 30s
```

Two selections happen here:

1. `spec.selector` picks the **Services** by label, and `endpoints.port` names the Service **port** to scrape.
2. The Prometheus resource has its own `serviceMonitorSelector`, which decides which ServiceMonitors it reads. With the Helm chart below, that is often a `release` label; check your chart's values.

If a ServiceMonitor seems to be ignored, check both selectors, and look on the Prometheus **Service discovery** page.

## kube-prometheus-stack

The `kube-prometheus-stack` Helm chart from the prometheus-community repository installs the whole set in one step: the Operator, Prometheus, Alertmanager, Grafana, the node exporter, kube-state-metrics, and default dashboards and alerting rules.

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace
```

## Useful queries

```promql
# containers that restarted more than 3 times in the last hour
increase(kube_pod_container_status_restarts_total[1h]) > 3

# deployments with fewer available replicas than desired
kube_deployment_status_replicas_available < kube_deployment_spec_replicas

# CPU used per pod, in cores
sum by (namespace, pod) (rate(container_cpu_usage_seconds_total{container!=""}[5m]))
```

`kube_pod_container_status_restarts_total` and `container_cpu_usage_seconds_total` are counters, so they go through `increase()` or `rate()`. `kube_deployment_status_replicas_available` is a gauge, used as it is.

## Try it

1. On a test cluster (for example kind or minikube on your computer), install `kube-prometheus-stack` with the commands above.
2. Run `kubectl get servicemonitors -n monitoring` to see the monitors the chart created.
3. Port-forward Prometheus with `kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090` and open **Status > Target health**. Service names depend on the release name; `kubectl get svc -n monitoring` lists them.
4. Run the restart query above.
5. Clean up with `helm uninstall monitoring -n monitoring` and delete the test cluster.

## Exam tips

- Resource usage of containers comes from **cAdvisor** in the kubelet; object state such as replicas and restarts comes from **kube-state-metrics**.
- The node exporter runs as a **DaemonSet** so that every node has one.
- `prometheus.io/scrape` is a convention that works only with matching relabel rules.
- A **ServiceMonitor** selects Services by label and names the port; a **PodMonitor** selects pods; a **PrometheusRule** holds rules.

## Key terms

- **DaemonSet**: a Kubernetes workload that runs one pod on every node.
- **cAdvisor**: the container resource monitor built into the kubelet.
- **kube-state-metrics**: an exporter that turns Kubernetes object state into metrics.
- **Operator**: a controller that manages an application through custom resources.
- **ServiceMonitor**: an Operator resource that tells Prometheus which Services to scrape.
