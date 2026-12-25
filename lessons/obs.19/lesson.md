# kube-prometheus-stack: monitoring a Kubernetes cluster with Helm

You have a new Kubernetes cluster and someone asks, "Can we see node CPU, pod restarts and our own service's metrics by Friday?" Building Prometheus, Alertmanager, Grafana, exporters, rules and dashboards by hand would take weeks. The **kube-prometheus-stack** Helm chart installs all of it in one release. The chart is a fully furnished flat: move in today, then rearrange the furniture you don't like.

## What the chart installs

- the **Prometheus Operator**, which manages Prometheus and Alertmanager through custom resources;
- a **Prometheus** server and an **Alertmanager**;
- **Grafana**, with Prometheus already added as a data source;
- **node exporter** (a DaemonSet for host metrics) and **kube-state-metrics** (the state of Kubernetes objects);
- a large set of default **recording and alerting rules** and **dashboards** for the cluster, nodes and workloads.

## Installing with Helm

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install kps prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace \
  -f values.yaml
```

- `kps` is the **release name**. It matters later, because the chart uses it in labels.
- Keep your changes in a **values file** in Git, and pin the chart with `--version` so upgrades are deliberate.
- Upgrade with `helm upgrade kps prometheus-community/kube-prometheus-stack -n monitoring -f values.yaml`.
- **CRDs are not upgraded by Helm.** When a new chart version brings new custom resource definitions, apply them first, as the chart's upgrade notes describe (usually `kubectl apply --server-side` on the CRD manifests). Read those notes before every major version.

## How Prometheus finds your services

The Operator turns custom resources into Prometheus configuration:

- a **ServiceMonitor** selects Kubernetes Services by label and says which port and path to scrape;
- a **PodMonitor** does the same for pods without a Service.

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: checkout
  namespace: apps
  labels:
    release: kps
spec:
  selector:
    matchLabels:
      app: checkout
  endpoints:
    - port: http
      path: /metrics
      interval: 30s
```

By default, the chart's Prometheus only picks up ServiceMonitors and PodMonitors that carry the label **`release: <release name>`**, here `release: kps`. This comes from `serviceMonitorSelectorNilUsesHelmValues` (and the PodMonitor and rule equivalents), which default to `true`. You have two choices:

- add `release: kps` to every monitor; or
- set these values to `false`, so Prometheus selects monitors in all namespaces regardless of labels. Monitors can then live next to the applications they watch, managed by the teams who own them:

```yaml
prometheus:
  prometheusSpec:
    serviceMonitorSelectorNilUsesHelmValues: false
    podMonitorSelectorNilUsesHelmValues: false
    ruleSelectorNilUsesHelmValues: false
```

## Your own rules and dashboards

- **Rules**: create **PrometheusRule** objects with your recording and alerting rules. The same selector logic applies (`release` label, or `ruleSelectorNilUsesHelmValues: false`).
- **Dashboards**: put the dashboard JSON in a **ConfigMap** with the label **`grafana_dashboard: "1"`**. A sidecar in the Grafana pod watches for these ConfigMaps and loads them. Check `grafana.sidecar.dashboards` in the values for which namespaces it watches.

## Tuning

```yaml
prometheus:
  prometheusSpec:
    retention: 15d
    storageSpec:
      volumeClaimTemplate:
        spec:
          resources:
            requests:
              storage: 50Gi
    resources:
      requests:
        memory: 2Gi
kubeEtcd:
  enabled: false
kubeScheduler:
  enabled: false
kubeControllerManager:
  enabled: false
```

- **Retention and storage**: without a volume, data is lost when the pod restarts. Size storage for your retention and series count.
- **Resources**: Prometheus memory grows with active series; set requests from what you observe.
- **Managed clusters**: services such as Amazon EKS, Google Kubernetes Engine and Azure Kubernetes Service hide the control plane, so the etcd, scheduler and controller manager targets are always down. Disable them, and their rules, to avoid alerts that can never clear.
- Never put the Grafana admin password in a values file in Git; use a Kubernetes Secret.

## Alternatives

- The **Grafana k8s-monitoring** Helm chart, based on Grafana Alloy, collects metrics, logs and traces and sends them to backends you choose, such as Grafana Cloud or your own Mimir, Loki and Tempo.
- **Managed Prometheus** on each cloud: Amazon Managed Service for Prometheus, Google Cloud Managed Service for Prometheus and Azure Monitor managed Prometheus, which still use the same ServiceMonitor ideas or their own equivalents.

## Worked example: monitoring the checkout service

1. Install the chart as `kps` in the `monitoring` namespace.
2. The checkout Service in namespace `apps` has label `app: checkout` and a port named `http` exposing `/metrics`.
3. Apply the ServiceMonitor above, with `release: kps`.
4. The Operator adds a scrape job; within a minute, Prometheus' **Status > Target health** page shows the checkout endpoints as UP.
5. Add a PrometheusRule for its error ratio and a dashboard ConfigMap, and both appear without restarting anything.

## Try it

1. Create a local cluster with kind: `kind create cluster --name kps-test`.
2. Install the chart as above with an empty `values.yaml`, and wait until `kubectl get pods -n monitoring` shows every pod running.
3. Find the Prometheus service with `kubectl get svc -n monitoring` (its name ends in `-prometheus`), run `kubectl port-forward -n monitoring svc/<that name> 9090`, and open `http://localhost:9090`, then Status > Target health.
4. Clean up: `kind delete cluster --name kps-test`.

## Common mistakes

- ServiceMonitors without the `release` label, so nothing is scraped.
- Upgrading the chart without applying the new CRDs.
- No persistent storage, so metrics vanish on every restart.
- Leaving control-plane targets enabled on a managed cluster.
- Selecting the Service port by number when the ServiceMonitor expects the port **name**.

## Key terms

- **kube-prometheus-stack**: a Helm chart that installs the Prometheus Operator, Prometheus, Alertmanager, Grafana, exporters, rules and dashboards.
- **ServiceMonitor / PodMonitor**: custom resources that tell Prometheus what to scrape.
- **PrometheusRule**: a custom resource holding recording and alerting rules.
- **Release label**: the `release` label the chart's selectors look for by default.
- **kube-state-metrics**: an exporter for the state of Kubernetes objects.
