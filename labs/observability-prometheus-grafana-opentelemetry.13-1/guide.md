# Lab: Monitor a kind cluster with kube-prometheus-stack

**Goal**: create a local Kubernetes cluster with kind, install kube-prometheus-stack with Helm, browse the built-in Kubernetes dashboards, then deploy the shop to the cluster and monitor it the Kubernetes way: a ServiceMonitor for scraping and a PrometheusRule for its error ratio.

**Where and cost**: a GitHub Codespace (choose a 4-core machine) or your own computer with Docker, kind, kubectl and Helm. About 45 minutes. A 4-core Codespace uses your free hours twice as fast as a 2-core one; there is no other cost.

**Before you start**

- Continue in your `obs-lab` folder. The cluster needs memory, so stop the Compose stack first: `docker compose stop`. You will start it again after the Kubernetes labs.
- If your Codespace has 2 cores, change the machine type: on GitHub, open the Codespace's **...** menu > **Change machine type** > **4-core**.

## Step 1: Install kind, kubectl and Helm

In a Codespace (or on Linux), install the three tools into `/usr/local/bin`:

```bash
curl -sSfLo kind https://github.com/kubernetes-sigs/kind/releases/download/v0.33.0/kind-linux-amd64
curl -sSfLo kubectl https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/kubectl
curl -sSfL https://get.helm.sh/helm-v4.3.3-linux-amd64.tar.gz | tar xz --strip-components=1 linux-amd64/helm
chmod +x kind kubectl helm
sudo mv kind kubectl helm /usr/local/bin/
kind version && kubectl version --client && helm version --short
```

On macOS use `brew install kind kubectl helm`; on Windows, `winget install Kubernetes.kind Kubernetes.kubectl Helm.Helm`.

## Step 2: Create the cluster

```bash
kind create cluster --name obs
kubectl get nodes
```

kind runs a whole Kubernetes node inside one Docker container. After a minute or two, `kubectl get nodes` shows `obs-control-plane` with the status `Ready`.

## Step 3: Install kube-prometheus-stack

The chart installs the Prometheus Operator, a Prometheus and an Alertmanager managed by it, Grafana with dashboards, node exporter, kube-state-metrics and a large set of recording and alerting rules.

```bash
mkdir -p k8s
```

Create `k8s/kps-values.yaml`:

```yaml
grafana:
  adminPassword: admin
prometheus:
  prometheusSpec:
    retention: 1d
    resources:
      requests:
        memory: 400Mi
kubeEtcd:
  enabled: false
kubeControllerManager:
  enabled: false
kubeScheduler:
  enabled: false
kubeProxy:
  enabled: false
```

- `grafana.adminPassword` sets a known password for this lab. In a real cluster, use a Kubernetes Secret instead.
- `retention: 1d` and the memory request keep Prometheus small.
- The four `enabled: false` lines turn off monitoring of etcd, the controller manager, the scheduler and kube-proxy. On kind they listen only inside the node, so their targets would show as down; on managed clusters such as EKS, GKE or AKS the provider hides them. Turning them off avoids alerts you can't act on.

Install it:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install kps prometheus-community/kube-prometheus-stack --version 96.9.5 \
  --namespace monitoring --create-namespace -f k8s/kps-values.yaml --wait --timeout 10m
kubectl get pods -n monitoring
```

`kps` is the release name: you will need it in a moment. After a few minutes every pod in `monitoring` is `Running`.

## Step 4: Open Prometheus and Grafana

Forward two ports in the background:

```bash
kubectl port-forward -n monitoring svc/kps-kube-prometheus-stack-prometheus 9090:9090 >/dev/null 2>&1 &
kubectl port-forward -n monitoring svc/kps-grafana 3000:80 >/dev/null 2>&1 &
```

1. Open port **9090** and go to **Status** > **Target health**. The targets come from ServiceMonitor objects the chart created: the API server, kubelet, node exporter, kube-state-metrics, CoreDNS and the stack's own components.
2. Open port **3000** and log in as `admin` with the password `admin`. Under **Dashboards** you find more than a dozen `Kubernetes / ...` dashboards. Open **Kubernetes / Compute Resources / Namespace (Pods)** and choose the `monitoring` namespace: CPU and memory per pod, from cAdvisor metrics in the kubelet and kube-state-metrics.

## Step 5: Deploy the shop to the cluster

Build the shop image and copy it into the kind node, so the cluster doesn't need a registry:

```bash
docker build -t obs-lab-shop:1 ./app
kind load docker-image obs-lab-shop:1 --name obs
```

Create `k8s/shop.yaml`:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: shop
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: inventory
  namespace: shop
spec:
  replicas: 1
  selector:
    matchLabels:
      app: inventory
  template:
    metadata:
      labels:
        app: inventory
    spec:
      containers:
        - name: app
          image: obs-lab-shop:1
          command: ["python", "app.py"]
          env:
            - name: ROLE
              value: inventory
          ports:
            - name: http
              containerPort: 8080
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop
  namespace: shop
spec:
  replicas: 1
  selector:
    matchLabels:
      app: shop
  template:
    metadata:
      labels:
        app: shop
    spec:
      containers:
        - name: app
          image: obs-lab-shop:1
          command: ["python", "app.py"]
          env:
            - name: ROLE
              value: shop
          ports:
            - name: http
              containerPort: 8080
---
apiVersion: v1
kind: Service
metadata:
  name: inventory
  namespace: shop
  labels:
    app: inventory
    app.kubernetes.io/part-of: shop
spec:
  selector:
    app: inventory
  ports:
    - name: http
      port: 8080
---
apiVersion: v1
kind: Service
metadata:
  name: shop
  namespace: shop
  labels:
    app: shop
    app.kubernetes.io/part-of: shop
spec:
  selector:
    app: shop
  ports:
    - name: http
      port: 8080
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: loadgen
  namespace: shop
spec:
  replicas: 1
  selector:
    matchLabels:
      app: loadgen
  template:
    metadata:
      labels:
        app: loadgen
    spec:
      containers:
        - name: curl
          image: curlimages/curl:8.17.0
          command: ["sh", "-c", "while true; do curl -s -o /dev/null http://shop:8080/checkout; sleep 0.5; done"]
```

- Both Deployments run the same image as in Compose, with `ROLE` choosing the service.
- `command: ["python", "app.py"]` starts the app without the `opentelemetry-instrument` wrapper: the cluster has no Collector yet, and in the next lab the OpenTelemetry Operator adds instrumentation for you.
- The Services carry the label `app.kubernetes.io/part-of: shop` and name their port `http`. The ServiceMonitor will select on both.

Apply it and wait for the pods:

```bash
kubectl apply -f k8s/shop.yaml
kubectl rollout status deployment/shop deployment/inventory -n shop
kubectl get pods -n shop
```

## Step 6: Scrape the shop with a ServiceMonitor

With the Operator you don't edit `prometheus.yml`. You create a ServiceMonitor, and the Operator turns it into scrape configuration.

Create `k8s/servicemonitor.yaml`:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: shop
  namespace: shop
  labels:
    release: kps
spec:
  selector:
    matchLabels:
      app.kubernetes.io/part-of: shop
  endpoints:
    - port: http
      path: /metrics
      interval: 15s
```

- `selector` picks Services by label; `endpoints.port` names the Service port to scrape.
- `release: kps` matters. By default the chart's Prometheus only picks up ServiceMonitors that carry the label `release` with the release name (the setting `serviceMonitorSelectorNilUsesHelmValues` is `true`). Without the label, Prometheus silently ignores the object, the most common reason a new ServiceMonitor "does nothing".

Apply it:

```bash
kubectl apply -f k8s/servicemonitor.yaml
```

After about a minute, **Target health** in Prometheus shows the pool `serviceMonitor/shop/shop/0` with two targets, `shop` and `inventory`, both **UP**. The Operator adds Kubernetes labels to every series: run `shop_requests_total` in **Query** and look at `namespace`, `pod`, `service` and `job`. The app's own `service` label clashes with the Operator's, so Prometheus keeps the app's value as `exported_service`. Both hold the same name here, so queries that group by `service` still work.

## Step 7: Add a rule with a PrometheusRule

Rules work the same way: a PrometheusRule object, selected by the same `release` label.

Create `k8s/shop-rules.yaml`:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: shop-rules
  namespace: shop
  labels:
    release: kps
spec:
  groups:
    - name: shop
      rules:
        - record: service:shop_errors:ratio_rate5m
          expr: |
            sum by (service) (rate(shop_requests_total{namespace="shop", code=~"5.."}[5m]))
              /
            sum by (service) (rate(shop_requests_total{namespace="shop"}[5m]))
        - alert: ShopHighErrorRatio
          expr: service:shop_errors:ratio_rate5m > 0.1
          for: 2m
          labels:
            severity: page
          annotations:
            summary: "{{ $labels.service }} fails {{ $value | humanizePercentage }} of requests"
```

Apply it and check that the Operator accepted it:

```bash
kubectl apply -f k8s/shop-rules.yaml
kubectl get prometheusrule -n shop
```

After a minute, open **Status** > **Rule health** in Prometheus: the group `shop` is there with both rules healthy. Query the recorded series:

```promql
service:shop_errors:ratio_rate5m
```

You get one value per service: about 0.02 for inventory, its built-in error rate, and about 0.04 for the shop. Here the load generator calls only `/checkout`, and a checkout fails when the shop's own check fails or when its inventory call fails.

## Check your work

- `kubectl get pods -n monitoring` shows every pod `Running`, and Grafana lists the Kubernetes dashboards.
- **Target health** shows `serviceMonitor/shop/shop/0` with the shop and inventory **UP**.
- **Rule health** shows the `shop` group, and `service:shop_errors:ratio_rate5m` returns a value per service.

## Clean up

Keep the cluster if you are going straight on to the OpenTelemetry Operator lab, which uses it. Otherwise stop the port forwards with `pkill -f "kubectl port-forward"` (they hold ports 9090 and 3000), delete the cluster with `kind delete cluster --name obs`, start the Compose stack again with `docker compose start`, and stop the Codespace when you finish for the day.
