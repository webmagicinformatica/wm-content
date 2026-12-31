# Lab: SLOs as code with Sloth and a burn-rate alert that fires

## Goal

Define podinfo's availability SLO as code in a short Sloth spec, generate the Prometheus recording rules and multi-window burn-rate alerts from it, and load them into Prometheus. Then burn the error budget on purpose and watch the page alert `PodinfoHighErrorRate` fire, and resolve once the errors stop.

## Where and cost

- **Where:** your `platform-lab` Codespace with the kind cluster, Prometheus and podinfo from the previous lab.
- **Time:** about 35 minutes.
- **Cost:** free within your monthly Codespaces hours. Stop the Codespace when you finish.

## Before you start

Continue in your `platform-lab` Codespace from the Prometheus lab. Check that everything is running:

```bash
bash scripts/cluster.sh
kubectl get pods -n demo
kubectl get pods -n monitoring
```

Start the two port-forwards in their own terminals and leave them running:

```bash
kubectl port-forward -n monitoring svc/kps-prometheus 9090:9090
```

```bash
kubectl port-forward -n demo svc/podinfo 9898:9898
```

## Write the Sloth spec

Sloth reads a short spec and writes all the Prometheus rules for you. Create `slo/podinfo.sloth.yaml`:

```bash
cat > slo/podinfo.sloth.yaml <<'EOF'
version: "prometheus/v1"
service: "podinfo"
labels:
  owner: "platform-lab"
slos:
  - name: "requests-availability"
    objective: 99.5
    description: "Share of podinfo user requests that don't fail with a 5xx error."
    sli:
      events:
        error_query: sum(rate(http_request_duration_seconds_count{job="podinfo",path=~"root|status|delay",status=~"5.."}[{{.window}}])) or vector(0)
        total_query: sum(rate(http_request_duration_seconds_count{job="podinfo",path=~"root|status|delay"}[{{.window}}])) > 0
    alerting:
      name: PodinfoHighErrorRate
      labels:
        category: "availability"
      annotations:
        summary: "podinfo is burning its availability error budget"
        runbook_url: "https://github.com/my-org/platform-lab/blob/main/runbooks/podinfo-high-error-rate.md"
      page_alert:
        labels:
          severity: "page"
      ticket_alert:
        labels:
          severity: "ticket"
EOF
```

What each part does:

- `objective: 99.5` is the SLO target from your SLO document.
- `error_query` and `total_query` are the bad and valid events. Sloth replaces `{{.window}}` with each window it needs, such as `5m` and `1h`. `or vector(0)` counts zero errors when there is no 5xx series, for example just after new pods start, and `> 0` records nothing while there is no traffic, instead of a meaningless 0 ÷ 0 that would spoil the 28-day budget.
- `alerting` names the alert and sets labels and annotations. Sloth makes two alerts with the same name: a **page** alert for fast burns and a **ticket** alert for slow ones.
- `runbook_url` points at the runbook you'll write in the incident response lab. Replace `my-org` with your GitHub user name.

## Generate the rules

Run Sloth from its container image. It reads the spec and writes the rules to standard output:

```bash
docker run --rm -v "$PWD/slo":/slo:ro ghcr.io/slok/sloth \
  generate --default-slo-period=28d -i /slo/podinfo.sloth.yaml > slo/podinfo.rules.yaml
```

Sloth prints a few `INFO` log lines to the terminal; the rules go into the file. `--default-slo-period=28d` matches the 28-day window in your SLO document.

Open `slo/podinfo.rules.yaml` and read it. You'll find three groups:

1. **SLI recordings**: `slo:sli_error:ratio_rate5m`, `ratio_rate30m`, `ratio_rate1h`, `ratio_rate2h`, `ratio_rate6h`, `ratio_rate1d`, `ratio_rate3d` and one for the whole 28 days. Each is your error query divided by your total query over that window.
2. **Meta recordings**: the objective, the error budget, the current burn rate and the budget remaining.
3. **Alerts**: two `PodinfoHighErrorRate` alerts. The one with `severity: page` checks the 5m and 1h windows against a burn rate of 13.44, or the 30m and 6h windows against 5.6. The one with `severity: ticket` checks 2h with 1d, and 6h with 3d, at lower burn rates.

The numbers are the familiar 14.4, 6, 3 and 1 burn rates, scaled from a 30-day window to your 28-day one. You can check the rules with Prometheus's own tool:

```bash
docker run --rm -v "$PWD/slo":/slo:ro --entrypoint promtool prom/prometheus check rules /slo/podinfo.rules.yaml
```

It ends with `SUCCESS: 17 rules found`.

## Load the rules into Prometheus

The Prometheus Operator loads rules from **PrometheusRule** resources. Wrap the generated groups in one:

```bash
{
  printf 'apiVersion: monitoring.coreos.com/v1\nkind: PrometheusRule\nmetadata:\n  name: podinfo-slo\n  namespace: monitoring\nspec:\n'
  sed -n '/^groups:/,$p' slo/podinfo.rules.yaml | sed 's/^/  /'
} > slo/podinfo.prometheusrule.yaml
kubectl apply -f slo/podinfo.prometheusrule.yaml
kubectl get prometheusrule -n monitoring podinfo-slo
```

The `sed` commands copy everything from `groups:` down and indent it under `spec:`.

In the Prometheus UI:

1. Select **Status > Rule health** (called **Rules** in older versions). After up to a minute you see the three `sloth-slo-...-podinfo-requests-availability` groups.
2. On the **Query** page, run `slo:sli_error:ratio_rate5m`. With some traffic it returns a series with `sloth_service="podinfo"`. If it returns nothing, send a little traffic first: `bash scripts/k6.sh load/traffic.js -e DURATION=2m`.
3. Select **Alerts**. Both `PodinfoHighErrorRate` alerts show as **Inactive**, in green.

## Burn the budget

Send traffic where 20% of requests fail. That's a burn rate of 0.2 ÷ 0.005 = 40, far above the page threshold:

```bash
bash scripts/k6.sh load/traffic.js -e DURATION=6m -e ERRORS=0.2
```

While it runs, keep the **Alerts** page open and refresh it every minute. Write down the time of each change:

- Within two or three minutes the page alert turns red and shows **Firing**.
- There's no **Pending** step: Sloth's alerts have no `for` duration, because the long window already proves the burn has lasted. An alert with a `for` duration shows Pending first.
- The ticket alert may fire too. Your Prometheus is new, so its "1 day" and "3 day" windows only contain the last few minutes, all of them bad. On a long-running Prometheus, a short burst like this would not open a ticket.

On the **Query** page, run `slo:current_burn_rate:ratio` to see the burn rate itself, close to 40.

## Watch it resolve

When k6 finishes, send clean traffic for a while:

```bash
bash scripts/k6.sh load/traffic.js -e DURATION=10m
```

The page alert fires when **either** pair of windows is over its threshold: 5m and 1h above 13.44 × 0.005 (6.7% errors), **or** 30m and 6h above 5.6 × 0.005 (2.8% errors). It resolves only when neither pair is. Run these on the **Query** page every few minutes and compare them with the thresholds:

```promql
slo:sli_error:ratio_rate5m{sloth_service="podinfo"}
```

```promql
slo:sli_error:ratio_rate30m{sloth_service="podinfo"}
```

- The 5m ratio drops to `0` about five minutes after the errors stop. That's the job of the short window: it shows the burn is over, even though the 1h window still contains the bad minutes.
- The 30m ratio still contains your six bad minutes. With 20% errors in six of the last sixteen minutes of traffic, it's about 0.2 × 6 ÷ 16 = 7.5%, far over 2.8%. So the page alert stays **Firing** through the slower pair until enough bad minutes slide out of the 30-minute window, roughly 25 to 30 minutes after the burst ended.
- The ticket alert checks even longer windows, so it stays firing longer still.

You don't need to wait: carry on, and check the **Alerts** page again later. A burst of a minute or two can trip at most the 5m and 1h pair, so a page from it clears within minutes. A longer burn spends more budget, so the alert stays on for longer.

## Save a rebuild script

If you ever reset the cluster, you'll want everything from the last three labs back in one step. Every file it needs is already in your repository:

```bash
cat > scripts/rebuild.sh <<'EOT'
#!/usr/bin/env bash
# Rebuilds the lab cluster from the files in this repository, for example after scripts/reset.sh.
set -euo pipefail
bash scripts/cluster.sh
kubectl apply -f apps/podinfo/podinfo.yaml
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts >/dev/null 2>&1 || true
helm repo update >/dev/null
helm upgrade --install kps prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace -f monitoring/values.yaml --wait --timeout 10m
kubectl apply -f apps/podinfo/servicemonitor.yaml
kubectl apply -f slo/podinfo.prometheusrule.yaml
EOT
chmod +x scripts/rebuild.sh
```

Later labs add their own lines to it.

Write down how long each step took in `slo/alert-notes.md`, then commit:

```bash
git add slo && git commit -m "podinfo SLO as code with Sloth" && git push
```

## Check your work

- `kubectl get prometheusrule -n monitoring` lists `podinfo-slo`.
- The Prometheus **Query** page shows `slo:sli_error:ratio_rate5m` for `sloth_service="podinfo"`.
- The `PodinfoHighErrorRate` alert with `severity: page` reached the **Firing** state during the error burst, and you can explain which pair of windows keeps it firing afterwards.

## Clean up

Keep Prometheus, the SLO rules and podinfo: the incident response and chaos labs use the alert. Stop the port-forwards with **Ctrl+C** and stop the Codespace when you take a break. `bash scripts/reset.sh` deletes the kind cluster and everything the labs made.
