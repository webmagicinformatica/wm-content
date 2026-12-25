# Lab: Incident game day: detect, declare, mitigate and keep a timeline

## Goal

Run a small incident from start to finish on your own lab. A script ships a bad podinfo release, your burn-rate alert detects it, and you declare the incident, post a status update, find the change and roll it back, all while keeping a timeline. You finish by writing the runbook the alert links to.

## Where and cost

- **Where:** your `platform-lab` Codespace with the kind cluster, Prometheus, the Sloth SLO rules and podinfo.
- **Time:** about 40 minutes.
- **Cost:** free within your monthly Codespaces hours. Stop the Codespace when you finish.

## Before you start

Continue in your `platform-lab` Codespace from the SLOs-as-code lab. You need the `PodinfoHighErrorRate` alert loaded. Check that everything is running:

```bash
bash scripts/cluster.sh
kubectl get pods -n demo
kubectl get prometheusrule -n monitoring podinfo-slo
```

If you reset the cluster, run `bash scripts/rebuild.sh` first. Also check the timing: if you ran a load test against the home page in the last hour, the alert's 1-hour window is full of clean requests and may not fire. The load-test lab sends its traffic to `/api/info`, which the SLI leaves out, so that one doesn't matter.

Start the Prometheus port-forward in its own terminal, and open the Prometheus UI from the **PORTS** tab (port 9090):

```bash
kubectl port-forward -n monitoring svc/kps-prometheus 9090:9090
```

In this lab, traffic comes from k6 running **inside the cluster**. A port-forward to podinfo would break when the bad release replaces the pods.

**Roles.** Alone, you play every role, which is fine. With a friend, one of you is the **incident commander** (coordinates, decides, writes nothing into the terminal) and the other is the **operations lead** (runs the commands and says what they're about to do before doing it).

## Add the break script

This script simulates a bad release. It turns on podinfo's random error mode, so about one request in three fails, with a 500, 400 or 409 in roughly equal shares, and records a change cause so the release shows in the rollout history:

```bash
cat > scripts/break.sh <<'EOT'
#!/usr/bin/env bash
# Simulates a bad podinfo release for the incident game day.
# Usage: scripts/break.sh 1
set -euo pipefail
case "${1:-}" in
  1)
    kubectl patch deployment podinfo -n demo -p '{
      "metadata": {"annotations": {"kubernetes.io/change-cause": "release 2026.12.1: new home page"}},
      "spec": {"template": {"spec": {"containers": [
        {"name": "podinfo", "env": [{"name": "PODINFO_RANDOM_ERROR", "value": "true"}]}
      ]}}}}'
    kubectl rollout status deployment podinfo -n demo
    ;;
  *)
    echo "Usage: scripts/break.sh 1"
    exit 1
    ;;
esac
EOT
chmod +x scripts/break.sh
```

Try not to read the script again until the incident is over: in a real incident you don't know the cause in advance.

## Start the timeline

Create `incidents/2026-game-day.md`:

```bash
mkdir -p incidents
cat > incidents/2026-game-day.md <<'EOT'
# Incident: podinfo game day

- **Status:** investigating
- **Severity:**
- **Incident commander:**
- **Operations lead:**
- **Communications lead:**
- **Impact:**
- **Next update by:**

## Timeline (UTC)
| Time | Who | What happened or what was done |
|---|---|---|

## Status updates
EOT
```

Get the current time in UTC whenever you add a row:

```bash
date -u +%H:%M
```

## Break it

1. Start steady traffic in the first terminal. It runs for 30 minutes, long enough for the whole incident and the recovery:

```bash
kubectl run k6 -n demo --rm -i --restart=Never --quiet --image=grafana/k6 -- \
  run --quiet -e BASE_URL=http://podinfo.demo:9898 -e DURATION=30m - < load/traffic.js
```

2. In another terminal, ship the bad release:

```bash
bash scripts/break.sh 1
```

3. Add a row: the time, `you`, `release 2026.12.1 rolled out`. In a real incident you'd only learn this later, but it helps you measure time to detect.

## Detect

Keep the Prometheus **Alerts** page open and refresh it every minute. Within a few minutes the `PodinfoHighErrorRate` alert with `severity: page` shows **Firing**. Add a timeline row: the time and `PodinfoHighErrorRate page alert fired`.

On the **Query** page, check the impact:

```promql
slo:sli_error:ratio_rate5m{sloth_service="podinfo"}
```

It shows an error ratio of about `0.11`: around 11% of requests are failing with a 5xx, against an SLO that allows 0.5%. Users actually see more: another 22% or so get a 400 or 409, which your SLI counts as good because it treats every 4xx as the user's fault. That's worth a line in the postmortem: an SLI can hide part of what users feel.

## Declare

Fill in the header of the incident file:

- **Status:** mitigating
- **Severity:** SEV2 (a key journey is failing for some users)
- **Incident commander**, **Operations lead**, **Communications lead:** your names, or yours three times
- **Impact:** About one request in three to the podinfo home page fails (about 11% with a 5xx).
- **Next update by:** 15 minutes from now

Add a timeline row: `incident declared, SEV2`. Then write the first status update under **Status updates**, in the three-part form:

```markdown
**<time> UTC.** Some users can't load the podinfo home page: about one request in three fails.
We are investigating a recent change. Next update by <time + 15 min> UTC.
```

## Mitigate

Mitigate first: stop the user impact, then find the full cause. The fastest question is "what changed?":

```bash
kubectl rollout history deployment podinfo -n demo
```

The newest revision has the change cause `release 2026.12.1: new home page`. Compare it with the one before:

```bash
kubectl rollout history deployment podinfo -n demo --revision=<newest number>
kubectl rollout history deployment podinfo -n demo --revision=<newest number minus 1>
```

The newest pod template shows the new environment variable `PODINFO_RANDOM_ERROR=true`. The errors started right after this release, so roll it back. Say it out loud (or write it in the timeline) before you do it: "Rolling back podinfo to the previous revision."

```bash
kubectl rollout undo deployment podinfo -n demo
kubectl rollout status deployment podinfo -n demo
```

Add a timeline row: `rolled back podinfo to the previous revision`.

## Confirm recovery

Re-run the SLI query every minute. The 5-minute error ratio falls to `0` within about five minutes. The page alert goes back to **Inactive** once neither pair of windows is over its threshold: for a short incident that's soon after the 5m window is clean, but if the errors lasted more than about ten minutes, the 30m window keeps the alert firing for a while longer, as you saw in the SLOs-as-code lab. Check the availability SLI too:

```promql
1 - slo:sli_error:ratio_rate5m{sloth_service="podinfo"}
```

It returns `1`, above the 0.995 target. Add timeline rows for `error ratio back to 0` and `page alert resolved`, set **Status** to resolved, and post a closing update: what happened, that it's fixed, and that a postmortem will follow.

## Write the runbook

Your alert's `runbook_url` points at `runbooks/podinfo-high-error-rate.md`. Write it from what you just learned:

```bash
mkdir -p runbooks
cat > runbooks/podinfo-high-error-rate.md <<'EOT'
# PodinfoHighErrorRate

**Meaning:** podinfo is burning its availability error budget fast. Users see 5xx errors on the home page.
**SLO:** 99.5% of user requests succeed over 28 days (`slo/podinfo.sloth.yaml`).

## Check
1. Current error ratio: `slo:sli_error:ratio_rate5m{sloth_service="podinfo"}` in Prometheus.
2. Recent changes: `kubectl rollout history deployment podinfo -n demo`
3. Pod health: `kubectl get pods -n demo` and `kubectl logs -n demo deploy/podinfo --tail=50`

## Mitigate
1. If a release went out in the last hour: `kubectl rollout undo deployment podinfo -n demo`,
   then watch the error ratio for 5 minutes.
2. If pods are crash-looping or not ready: check events with `kubectl describe pod -n demo <pod>`.

## Escalate
If the error ratio isn't falling 15 minutes after mitigation, page the platform team lead.
EOT
git add . && git commit -m "Game day timeline, break script and runbook" && git push
```

## Check your work

- After the rollback, the availability SLI is back above the 0.995 target.
- `incidents/2026-game-day.md` has times for detection, declaration, mitigation and resolution, and at least one status update.
- `runbooks/podinfo-high-error-rate.md` exists and is committed.

## Clean up

If k6 is still running, stop it with **Ctrl+C**, and run `kubectl delete pod k6 -n demo --ignore-not-found` in case the pod was left behind. Stop the port-forward. Keep the incident file: the next lab turns it into a postmortem. Stop the Codespace when you take a break. `bash scripts/reset.sh` deletes the kind cluster and everything the labs made.
