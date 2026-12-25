# Monitoring Argo CD: metrics, dashboards and alerts

For three days, every sync to production quietly failed because a Git token had expired. The Argo CD UI showed the errors, `argocd app list` showed them too, and nobody ran either. Argo CD's own screens are for looking; monitoring is what tells people when to look. Argo CD exposes Prometheus metrics for exactly this.

Metrics are Argo CD's vital signs. An alert is the nurse who pages you when they leave the normal range.

## What each component exposes

Each Argo CD component serves Prometheus metrics on its own port, through its own Service:

| Component | Metrics port | What it tells you |
|---|---|---|
| Application controller | 8082 (`argocd-metrics`) | Application state, syncs, reconciliation, the work queue |
| API server | 8083 (`argocd-server-metrics`) | API requests and their results |
| Repo server | 8084 (`argocd-repo-server`) | Git requests, renders, pending requests |
| ApplicationSet controller | its own metrics Service | ApplicationSet reconciliation (and progressive sync metrics since 3.6) |
| Notifications controller | its own metrics Service | Notifications sent and failed |

Check the metrics page of the Argo CD documentation for the exact Service names and ports of the last two in your version.

## Key metrics

- **`argocd_app_info`**: one series per application, with labels such as `name`, `project`, `dest_server`, `sync_status` and `health_status`. Since 3.0 this is where sync and health status live; the separate `argocd_app_sync_status` and `argocd_app_health_status` metrics were removed.
- **`argocd_app_sync_total`**: a counter of sync operations, with a `phase` label (`Succeeded`, `Failed`, `Error`).
- **`argocd_app_reconcile`**: a histogram of how long reconciliation takes.
- **`argocd_kubectl_exec_pending`**: kubectl operations waiting to run against clusters.
- **`argocd_git_request_total`**: Git requests made by the repo server and controller, by repository and type.
- **`argocd_repo_pending_request_total`**: requests waiting for a repository lock on the repo server.
- **`workqueue_depth`**: items waiting in the controller's queues.

## Scraping with the Prometheus Operator

If you run the Prometheus Operator, for example through the kube-prometheus-stack chart, create a **ServiceMonitor** per component:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: argocd-metrics
  namespace: argocd
  labels:
    release: prometheus
spec:
  selector:
    matchLabels:
      app.kubernetes.io/name: argocd-metrics
  endpoints:
    - port: metrics
```

Repeat for `argocd-server-metrics` and `argocd-repo-server`. The `release` label must match what your Prometheus selects. If you install Argo CD with the community Helm chart, it can create these ServiceMonitors for you.

## Dashboards

The Argo CD project publishes a **Grafana dashboard** (in the `examples` folder of the repository) that shows applications by health and sync status, sync activity, reconciliation times, repo server activity and controller resources. Import it as a starting point and add panels for your own teams and projects.

## Alerts that matter

The goal is alerts that point to a real problem, not every short blip during a sync. Use a `for:` duration so transient states don't page anyone.

```yaml
groups:
  - name: argocd
    rules:
      - alert: ArgoCDAppDegraded
        expr: argocd_app_info{health_status="Degraded"} == 1
        for: 15m
        labels:
          severity: warning
        annotations:
          summary: "{{ $labels.name }} has been Degraded for 15 minutes"
      - alert: ArgoCDAppOutOfSync
        expr: argocd_app_info{sync_status="OutOfSync", project="prod"} == 1
        for: 30m
      - alert: ArgoCDSyncFailed
        expr: increase(argocd_app_sync_total{phase=~"Error|Failed"}[10m]) > 0
```

Other useful alerts:

- **Git fetch errors**: the repo server can't reach a repository. Check the metrics list for the error counter in your version, and watch repo server logs.
- **A growing work queue**: `workqueue_depth` for the application controller rising for many minutes means it can't keep up.
- **Components down**: the standard `up == 0` for each scrape target.

Send alerts through Alertmanager to the people who own the app, and to the platform team for Argo CD itself.

## Tracing

For deeper performance work, the API server and repo server can send **OpenTelemetry** traces to an OTLP endpoint. The OTLP settings changed in 3.6, so read the 3.6 upgrading notes before you configure or upgrade them.

## Not monitoring: looking

The Argo CD UI and `argocd app list` are good for investigating, but they are not monitoring. Monitoring means someone is told without having to look. Notifications cover individual events; metrics and alerts cover trends and the health of Argo CD itself.

## Worked example

A platform team installs kube-prometheus-stack, adds three ServiceMonitors and imports the Argo CD Grafana dashboard. They add three alerts: any production app Degraded for 15 minutes, any sync failure, and the controller's work queue growing for 20 minutes. A week later, a Git token expires; the failed-sync alert fires within minutes, and the repo server panel shows the errors.

## Try it

1. Port-forward the controller metrics: `kubectl port-forward -n argocd svc/argocd-metrics 8082:8082`.
2. Run `curl -s localhost:8082/metrics | grep argocd_app_info` and find your apps' `health_status` labels.
3. Write a PromQL query that counts apps by health: `count by (health_status) (argocd_app_info)`.
4. If you have Prometheus, add the ServiceMonitor above and check the target is up.
5. Clean up: stop the port-forward and remove any test ServiceMonitor.

## Common mistakes

- Treating the UI as monitoring.
- Alerting on OutOfSync with no `for:` duration, so every normal sync pages someone.
- Using the metrics removed in 3.0 in old dashboards and alerts.
- Scraping only the controller and missing repo server problems.

## Key terms

- **ServiceMonitor:** a Prometheus Operator resource that tells Prometheus what to scrape.
- **argocd_app_info:** the metric with each application's sync and health status as labels.
- **Alert rule:** a PromQL condition that fires after it has been true for a set time.
- **OTLP:** the OpenTelemetry protocol for sending traces.
