# Lab: Capstone: review your service and publish the platform-lab report

## Goal

Run a full reliability and platform review of your own lab, the way you would for a real team's service. A script gathers the facts; you score each area as **healthy**, **watch** or **act** with evidence, write a short prioritised plan, then reset the cluster and keep the repository as a portfolio piece.

## Where and cost

- **Where:** your `platform-lab` Codespace with everything the earlier labs built.
- **Time:** about 45 minutes.
- **Cost:** free within your monthly Codespaces hours. At the end you delete the cluster and stop or delete the Codespace.

## Before you start

Continue in your `platform-lab` Codespace. Start the cluster and send a little traffic so the SLO data is fresh:

```bash
bash scripts/cluster.sh
kubectl get pods -A | grep -v Running
```

The second command lists anything that isn't `Running` (completed jobs are fine). If you reset the cluster at some point, run `bash scripts/rebuild.sh` to bring back podinfo, Prometheus, the SLO rules and the autoscaler; tools from later labs that you don't reinstall show as not installed in the review, which is fine. Then forward podinfo's port in a separate terminal, and send five minutes of traffic from another:

```bash
kubectl port-forward -n demo svc/podinfo 9898:9898
```

```bash
bash scripts/k6.sh load/traffic.js -e DURATION=5m
```

This runs k6 in the Codespace rather than as a pod: the guardrails you enforced in the Kyverno lab require CPU and memory requests on every pod in `demo`, and a quick `kubectl run` pod has none. That's the guardrail doing its job.

If you skipped a lab, that's fine: the script says when a tool isn't installed, and you score that area as **act**.

## Add the review script

The script only reads. It starts a temporary port-forward to Prometheus, queries the SLO recording rules, and lists alerts, policies, Argo CD applications and your files:

```bash
cat > scripts/review.sh <<'EOT'
#!/usr/bin/env bash
# Gathers facts about the platform lab for the capstone review.
# It only reads: nothing in the cluster or the repository is changed.
set -uo pipefail
PROM=http://localhost:9090

section() { printf '\n== %s\n' "$1"; }
have_crd() { kubectl get crd "$1" >/dev/null 2>&1; }

# Print each series of a PromQL query as "labels: value"
promq() {
  curl -fsS "$PROM/api/v1/query" --data-urlencode "query=$1" 2>/dev/null | python3 -c '
import json, sys
try:
    result = json.load(sys.stdin)["data"]["result"]
except Exception:
    print("  (Prometheus not reachable)"); sys.exit()
if not result:
    print("  (no data)")
for series in result:
    m = series["metric"]
    name = m.get("alertname") or m.get("sloth_slo") or "value"
    extra = m.get("severity", "")
    value = float(series["value"][1])
    print(f"  {name} {extra}: {value:.4f}")
'
}

# Reach Prometheus through a temporary port-forward
kubectl port-forward -n monitoring svc/kps-prometheus 9090:9090 >/dev/null 2>&1 &
PF=$!
trap 'kill $PF 2>/dev/null' EXIT
sleep 3

echo "Platform lab review, $(date -u '+%Y-%m-%d %H:%M UTC')"

section "Cluster and service"
kubectl get nodes
kubectl get deployment,hpa -n demo

section "SLOs and error budget (podinfo)"
echo "Availability SLI, last 5 minutes:"
promq '1 - slo:sli_error:ratio_rate5m{sloth_service="podinfo"}'
echo "Error budget remaining in the SLO period (1 = all of it):"
promq 'slo:period_error_budget_remaining:ratio{sloth_service="podinfo"}'
echo "Current burn rate:"
promq 'slo:current_burn_rate:ratio{sloth_service="podinfo"}'

section "Alerts firing now"
promq 'ALERTS{alertstate="firing", alertname=~"Podinfo.*"}'

section "Runbooks, incidents and postmortems"
ls runbooks incidents postmortems 2>/dev/null
echo "Action items in postmortems: $(grep -hE '^\| .* \| (prevent|detect|mitigate|process) \|' postmortems/*.md 2>/dev/null | wc -l)"

section "Capacity and resilience"
ls capacity chaos 2>/dev/null

section "Guardrails (Kyverno)"
if have_crd validatingpolicies.policies.kyverno.io; then
  kubectl get validatingpolicy,generatingpolicy
  kubectl get policyreport -A
else
  echo "  Kyverno is not installed"
fi

section "GitOps (Argo CD)"
if have_crd applications.argoproj.io; then
  kubectl get applications -n argocd
else
  echo "  Argo CD is not installed"
fi

section "Golden path and catalog"
ls templates 2>/dev/null || echo "  no templates folder"
echo "Catalog descriptor files: $(find catalog -name '*.yaml' 2>/dev/null | wc -l)"

section "Delivery (DORA)"
if [ -f metrics/dora.py ] && [ -f data/deployments.csv ]; then
  python3 metrics/dora.py data/deployments.csv data/incidents.csv
else
  echo "  metrics/dora.py or its data not found"
fi
EOT
chmod +x scripts/review.sh
```

## Gather the facts

```bash
bash scripts/review.sh | tee review-facts.txt
```

Read the output section by section:

- **SLOs and error budget:** the availability SLI should be `1.0000` with clean traffic. **Error budget remaining** is the share of the period's budget left: `1` means none used, `0` means all of it, and a negative number means you overspent it. Your game day and burn tests spent real budget, and your Prometheus is young, so it may well be negative.
- **Alerts firing now:** ideally `(no data)`, meaning nothing is firing.
- **Guardrails:** your Kyverno policies, and policy reports with PASS and FAIL counts per namespace.
- **GitOps:** your tenant applications, ideally `Synced` and `Healthy`.
- **Delivery:** the DORA metrics from your sample data.

## Write the review

Create `REVIEW.md` from this template. For each area, write a score and the evidence, quoting numbers and file names from `review-facts.txt`:

```bash
cat > REVIEW.md <<'EOT'
# Platform lab review: podinfo

- **Date:**
- **Reviewer:**
- **Service:** podinfo (namespace `demo`), on the `platform-lab` kind cluster

Scores: **healthy** (keep doing it), **watch** (fine now, at risk), **act** (fix this quarter).

| Area | Score | Evidence |
|---|---|---|
| SLOs and error budget | | |
| Alerts and runbooks | | |
| Incidents and postmortem actions | | |
| Capacity and resilience | | |
| Guardrails | | |
| Golden path and catalog | | |
| Delivery (DORA metrics) | | |
| Cost | | |

## What users experience

## What slows the team down

## Plan for next quarter
| # | Action | Type | Owner role | Due | Measure of success |
|---|---|---|---|---|---|
| 1 | | Reliability | | | |
| 2 | | Toil removal | | | |
| 3 | | Platform | | | |
EOT
```

Hints for each area:

1. **SLOs and error budget:** is there an SLO document, a Sloth spec, and an error budget policy? Is the budget overspent, and would the policy say "freeze"?
2. **Alerts and runbooks:** does every alert in `slo/podinfo.rules.yaml` have a `runbook_url`, and does `runbooks/podinfo-high-error-rate.md` exist and match what you did in the game day?
3. **Incidents and postmortem actions:** the script counts action items in `postmortems/`. Are any of them done? Be honest: in the lab, probably not, so this is **watch** or **act**.
4. **Capacity and resilience:** is there a capacity plan in `capacity/` with headroom, an autoscaler, and an experiment card in `chaos/`? Did the chaos experiments find something you haven't fixed yet?
5. **Guardrails:** do the policies enforce (`validationActions: [Deny]` in `policies/guardrails.yaml`), and do the policy reports show failures?
6. **Golden path and catalog:** is podinfo in the catalog with an owner, and does a template exist that would create a service like it with SLOs built in?
7. **Delivery:** from `metrics/dora.py`, which service and quarter look worst, and is rework rate rising?
8. **Cost:** the lab costs nothing in money, but a real service would. Write what you'd measure: CPU requests versus use (`kubectl top pods -n demo` against the requests in `apps/podinfo/podinfo.yaml`), and who would own the bill.

Under **What users experience** and **What slows the team down**, write two or three sentences each. Start with users: the numbers start the conversation, they don't replace it.

## Write the plan

Pick exactly **three** actions: one reliability improvement, one toil removal and one platform improvement. Each needs an owner role, a due date and a measure of success, for example:

```markdown
| 1 | Add a latency SLO with a burn-rate alert, measured from a synthetic probe | Reliability | SRE on-call lead | 2027-03-31 | Latency page alert fires in a NetworkChaos test |
| 2 | Run the capacity test from CI every week instead of by hand | Toil removal | Platform team | 2027-02-28 | No manual load tests in the next quarter |
| 3 | Add the Sloth spec and runbook to the service template's skeleton | Platform | Platform team | 2027-03-31 | New services ship with an SLO on day one |
```

## Reset and publish

Delete the cluster, which removes everything the labs ran:

```bash
bash scripts/reset.sh
kind get clusters
```

`kind get clusters` prints `No kind clusters found.` Your files are all still in the repository. Commit the review:

```bash
git add . && git commit -m "Capstone review" && git push
```

On github.com, open your `platform-lab` repository and check the files are there. If you want to share it as a portfolio piece, go to **Settings** > **General** > **Danger Zone** > **Change repository visibility** and make it public, after checking that nothing in it is private (there should be no tokens or passwords; the Argo CD lab kept its token out of Git).

## Check your work

- `REVIEW.md` scores every area with evidence from the lab, and ends with a three-item plan.
- `kind get clusters` no longer lists `platform-lab`.

## Clean up

You've already deleted the cluster. Now stop or delete the Codespace: on github.com, go to **Code** > **Codespaces**, select **...** next to your codespace, and choose **Stop codespace**, or **Delete** if you're finished with it. If you made the `argocd-platform-lab` token in the Argo CD lab, delete it too: avatar > **Settings** > **Developer settings** > **Personal access tokens** > **Fine-grained tokens**. Keep the repository: it is your portfolio.
