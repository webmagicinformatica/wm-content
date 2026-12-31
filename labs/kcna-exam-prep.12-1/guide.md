# Lab: Monitor the cluster with Prometheus, an alert rule and Grafana

**Goal:** install the kube-prometheus-stack (Prometheus Operator, Prometheus, Alertmanager, Grafana, node-exporter and kube-state-metrics), see what Prometheus scrapes, run PromQL queries about your `kcna` workloads, add an alert rule and watch it fire, and open a ready-made Grafana dashboard.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`, with the `web` Deployment. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running, Helm is installed (from the Gateway API or Helm lab) and Knative was removed. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lessons "Metrics: counters, gauges, histograms and the RED and USE methods" and "Prometheus architecture" first.

## 1. Install the stack

1. Add the Prometheus community chart repository and install the stack as release `kps`, pinned to a chart version:

   ```bash
   helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
   helm repo update
   helm install kps prometheus-community/kube-prometheus-stack --version 96.9.5 \
     -n monitoring --create-namespace
   sleep 30
   kubectl wait --for=condition=Ready pods --all -n monitoring --timeout=300s
   kubectl get pods -n monitoring
   ```

   Helm prints `STATUS: deployed`. After a few minutes the `monitoring` namespace has the operator, `prometheus-kps-...-0`, `alertmanager-kps-...-0`, Grafana, kube-state-metrics and one node-exporter per node, all `Running`.
2. Forward ports to Prometheus and Grafana in the background. `prometheus-operated` is the Service the operator creates for Prometheus:

   ```bash
   kubectl -n monitoring port-forward svc/prometheus-operated 9090:9090 > /tmp/pf-prom.log 2>&1 &
   kubectl -n monitoring port-forward svc/kps-grafana 3000:80 > /tmp/pf-grafana.log 2>&1 &
   ```

   In the Codespace's **Ports** tab, open port 9090 in the browser.

## 2. Targets and PromQL

3. In Prometheus, open **Status > Target health**. You see the scrape targets the operator configured from `ServiceMonitor` objects: the API server, kubelets, node-exporters, kube-state-metrics, CoreDNS and more. On kind, a few control-plane targets (such as `kube-controller-manager`, `kube-scheduler`, `kube-etcd` and `kube-proxy`) are **down**, because those components listen only on the node's localhost. Prometheus **pulls** metrics over HTTP from each target's `/metrics`.
4. Open **Query** and run these one at a time (paste into the expression box and select **Execute**):

   ```promql
   up
   ```

   One series per target: `1` up, `0` down.

   ```promql
   kube_deployment_status_replicas_available{namespace="kcna"}
   ```

   A gauge from kube-state-metrics: `web` shows `3`.

   ```promql
   sum by (pod) (rate(container_cpu_usage_seconds_total{namespace="kcna", container!=""}[5m]))
   ```

   CPU seconds per second (cores) for each `kcna` Pod. `container_cpu_usage_seconds_total` is a counter, which only goes up; `rate()` turns it into a per-second speed over the last five minutes. Select the **Graph** tab to see it over time.

## 3. An alert rule

5. Add a rule that fires when `web` has fewer than three available replicas for a minute. The label `release: kps` is how this stack's Prometheus finds rules:

   ```bash
   cat > web-alert.yaml <<'YAML'
   apiVersion: monitoring.coreos.com/v1
   kind: PrometheusRule
   metadata:
     name: web-alerts
     labels:
       release: kps
   spec:
     groups:
       - name: kcna
         rules:
           - alert: WebReplicasLow
             expr: kube_deployment_status_replicas_available{namespace="kcna", deployment="web"} < 3
             for: 1m
             labels:
               severity: warning
             annotations:
               summary: "web has fewer than 3 available replicas"
   YAML
   kubectl apply -f web-alert.yaml
   ```

   After about a minute, Prometheus's **Alerts** page lists `WebReplicasLow` as inactive. It also shows `Watchdog` firing: a test alert that always fires, so you know the alert path works.
6. Make it fire:

   ```bash
   kubectl scale deployment web --replicas=1
   ```

   Refresh the **Alerts** page: `WebReplicasLow` turns **pending** within a minute or so, then **firing** after its `for: 1m`. Prometheus evaluates rules and sends firing alerts to Alertmanager, which groups them, silences them and routes them to email, chat or paging tools. Scale back:

   ```bash
   kubectl scale deployment web --replicas=3
   ```

   The alert resolves within a couple of minutes.

## 4. Grafana

7. Read Grafana's admin password from its Secret:

   ```bash
   kubectl -n monitoring get secret kps-grafana -o jsonpath='{.data.admin-password}' | base64 -d; echo
   ```

   Open port 3000 from the **Ports** tab and sign in as `admin` with that password. Go to **Dashboards**, open the folder of included dashboards and choose **Kubernetes / Compute Resources / Namespace (Pods)**. Pick the namespace `kcna`: you see CPU and memory per Pod, drawn from the same Prometheus queries.

## Check your work

- `up` returned one series per target, with a few kind control-plane targets at `0`.
- `kube_deployment_status_replicas_available` showed `web` at `3`.
- `WebReplicasLow` went from pending to firing when `web` had one replica.
- Grafana showed the `kcna` namespace dashboard.

## Clean up

```bash
kill %1 %2 2>/dev/null
kubectl delete -f web-alert.yaml
kubectl -n monitoring delete prometheuses,alertmanagers --all
helm uninstall kps -n monitoring
kubectl delete namespace monitoring
```

Delete the `Prometheus` and `Alertmanager` objects before the uninstall, while the operator is still running: otherwise their finalizers can stay behind and the namespace hangs in `Terminating`. Helm leaves the Prometheus Operator CRDs in place; they go when you delete the cluster at the end of the next lab. Check `kubectl get deploy web` shows `3/3`. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **Some Pods stay `Pending`.** The Codespace is short of CPU or memory. Check `kubectl get pods -A` for leftovers from earlier labs (Argo CD, Knative) and remove them.
- **`WebReplicasLow` never appears.** The rule needs the `release: kps` label. Check `kubectl get prometheusrule web-alerts --show-labels`, and wait a minute for Prometheus to reload.
- **Grafana's login fails with `origin not allowed`.** The Codespaces proxy changes the request origin. Use the Ports tab's link for port 3000 in a new tab, or run `kubectl -n monitoring port-forward svc/kps-grafana 3000:80` again and sign in from the VS Code **Simple Browser** (**Ctrl+Shift+P**, **Simple Browser: Show**, `http://localhost:3000`).
- **`kps-grafana` not found.** Your release has another name. Run `kubectl -n monitoring get svc,secret | grep grafana` and use the names shown.
- **The query shows no data.** Check the time range at the top of the Graph tab, and that the `kcna` Pods are running.
