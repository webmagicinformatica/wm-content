# Lab: Measure podinfo's SLIs with Prometheus

## Goal

Install Prometheus on your kind cluster, have it scrape podinfo, and write the two SLIs from your SLO document as PromQL: availability (requests that aren't 5xx over all requests) and latency (requests under 250 ms over all requests). Then send errors and slow requests on purpose and watch both SLIs fall.

## Where and cost

- **Where:** your `platform-lab` Codespace with the kind cluster.
- **Time:** about 35 minutes.
- **Cost:** free within your monthly Codespaces hours. Stop the Codespace when you finish.

## Before you start

Continue in your `platform-lab` Codespace. Make sure the cluster and podinfo are running:

```bash
bash scripts/cluster.sh
kubectl get pods -n demo
```

You should see two `podinfo` pods `Running`. If you reset the cluster, run `kubectl apply -f apps/podinfo/podinfo.yaml` first.

## Install kube-prometheus-stack

kube-prometheus-stack is a Helm chart that installs Prometheus, Alertmanager, Grafana and the Prometheus Operator, which lets you configure scraping and rules with Kubernetes resources.

1. Create `monitoring/values.yaml` with small settings that suit a Codespace:

```bash
mkdir -p monitoring
cat > monitoring/values.yaml <<'EOF'
# Small kube-prometheus-stack settings for a kind cluster in a Codespace
fullnameOverride: kps
prometheus:
  prometheusSpec:
    scrapeInterval: 15s
    evaluationInterval: 15s
    retention: 2d
    # Pick up ServiceMonitors and PrometheusRules from every namespace, whatever their labels
    serviceMonitorSelectorNilUsesHelmValues: false
    ruleSelectorNilUsesHelmValues: false
    resources:
      requests:
        cpu: 100m
        memory: 400Mi
alertmanager:
  alertmanagerSpec:
    resources:
      requests:
        cpu: 20m
        memory: 64Mi
grafana:
  adminPassword: platform-lab
# kind doesn't expose these control plane components, so their targets would show as down
kubeEtcd:
  enabled: false
kubeControllerManager:
  enabled: false
kubeScheduler:
  enabled: false
kubeProxy:
  enabled: false
EOF
```

The two `...NilUsesHelmValues: false` settings tell Prometheus to pick up every ServiceMonitor and PrometheusRule in the cluster, not only ones labelled for this Helm release. `fullnameOverride` keeps the resource names short (`kps-prometheus`, `kps-grafana`). The Grafana password is only for this private lab cluster.

2. Add the chart repository and install it into a `monitoring` namespace:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install kps prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace \
  -f monitoring/values.yaml --wait --timeout 10m
```

This takes a few minutes. It ends with `STATUS: deployed`.

3. Check the pods:

```bash
kubectl get pods -n monitoring
```

All pods should be `Running`, including `prometheus-kps-prometheus-0` and `alertmanager-kps-alertmanager-0`.

## Scrape podinfo

A **ServiceMonitor** tells the Prometheus Operator which Services to scrape.

```bash
cat > apps/podinfo/servicemonitor.yaml <<'EOF'
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: podinfo
  namespace: demo
spec:
  selector:
    matchLabels:
      app.kubernetes.io/name: podinfo
  endpoints:
    - port: http
      path: /metrics
      interval: 15s
EOF
kubectl apply -f apps/podinfo/servicemonitor.yaml
```

Open the Prometheus UI. In a second terminal, run and leave running:

```bash
kubectl port-forward -n monitoring svc/kps-prometheus 9090:9090
```

1. Open the **PORTS** tab in the bottom panel. Find port **9090** and select the globe icon (**Open in Browser**).
2. In Prometheus, select **Status > Target health** (called **Targets** in older versions).
3. Find `serviceMonitor/demo/podinfo/0`. After up to a minute it shows **2/2 up**, one per pod.

## Generate steady traffic

Write the traffic script. It sends a steady 20 requests per second and can mix in errors and slow requests:

```bash
mkdir -p load
cat > load/traffic.js <<'EOF'
// Steady traffic for podinfo, with an optional share of errors and slow requests.
// Options (pass with -e): RATE requests per second (20), DURATION (5m),
// ERRORS share sent to /status/500 (0), SLOW share sent to /delay/1 (0),
// TARGET path for normal requests (/).
import http from 'k6/http';

const BASE = __ENV.BASE_URL || 'http://localhost:9898';
const ERRORS = parseFloat(__ENV.ERRORS || '0');
const SLOW = parseFloat(__ENV.SLOW || '0');
const TARGET = __ENV.TARGET || '/';

export const options = {
  scenarios: {
    steady: {
      executor: 'constant-arrival-rate',
      rate: parseInt(__ENV.RATE || '20', 10),
      timeUnit: '1s',
      duration: __ENV.DURATION || '5m',
      preAllocatedVUs: 20,
      maxVUs: 100,
    },
  },
};

export default function () {
  const r = Math.random();
  if (r < ERRORS) {
    http.get(`${BASE}/status/500`);
  } else if (r < ERRORS + SLOW) {
    http.get(`${BASE}/delay/1`);
  } else {
    http.get(`${BASE}${TARGET}`);
  }
}
EOF
```

In a third terminal, forward podinfo's port, and leave it running:

```bash
kubectl port-forward -n demo svc/podinfo 9898:9898
```

Back in the first terminal, run five minutes of clean traffic with the k6 helper from the setup lab:

```bash
bash scripts/k6.sh load/traffic.js -e DURATION=5m
```

k6 runs in a container and prints a summary at the end, with `http_req_failed` at `0.00%`. You can carry on while it runs.

## Write the SLIs in PromQL

Open the Prometheus UI's **Query** page. Paste each query, then select **Execute** and the **Graph** tab.

Valid requests are user requests: the home page `root`, plus the `status` and `delay` test endpoints you'll use to simulate failures. Probes and the metrics scrape are left out.

**Availability SLI**: share of valid requests that are not 5xx.

```promql
1 - (
  sum(rate(http_request_duration_seconds_count{job="podinfo", path=~"root|status|delay", status=~"5.."}[1m]))
  or vector(0)
)
/ sum(rate(http_request_duration_seconds_count{job="podinfo", path=~"root|status|delay"}[1m]))
```

`or vector(0)` returns zero errors when no 5xx series exists yet, so the query still returns a value on a healthy service. With clean traffic it returns `1`.

**Latency SLI**: share of valid requests served in under 250 ms. podinfo's histogram has a bucket at `le="0.25"`, which counts requests of 0.25 seconds or less.

```promql
sum(rate(http_request_duration_seconds_bucket{job="podinfo", path=~"root|status|delay", le="0.25"}[1m]))
/ sum(rate(http_request_duration_seconds_count{job="podinfo", path=~"root|status|delay"}[1m]))
```

With clean traffic it returns `1` or very close to it.

These queries use a 1-minute window so you see changes quickly. Real SLO rules use several windows, which the next lab generates for you.

## Make the SLIs fall

When the clean run ends, send traffic where 20% of requests fail and 10% are slow:

```bash
bash scripts/k6.sh load/traffic.js -e DURATION=3m -e ERRORS=0.2 -e SLOW=0.1
```

Watch the two graphs, re-running each query every 30 seconds or so. Within a minute or two:

- the availability SLI falls to about `0.8`, because about one request in five returns 500;
- the latency SLI falls to about `0.9`, because about one request in ten takes a second.

k6's summary shows `http_req_failed` at about 20%.

Write both queries into a new file `slo/sli-queries.promql` and commit your work:

```bash
git add . && git commit -m "Prometheus, ServiceMonitor and SLI queries" && git push
```

## Check your work

- In **Status > Target health**, the `serviceMonitor/demo/podinfo/0` target is up.
- Under normal traffic, both SLI queries return a value near `1`.
- During the error and slow run, both fall: availability to about `0.8`, latency to about `0.9`.

## Clean up

Keep Prometheus, the ServiceMonitor and the traffic script: the next lab adds SLO rules and alerts on top of them. Stop the port-forwards with **Ctrl+C** when you finish, and stop the Codespace when you take a break. `bash scripts/reset.sh` deletes the kind cluster and everything the labs made, if you ever need a fresh start.
