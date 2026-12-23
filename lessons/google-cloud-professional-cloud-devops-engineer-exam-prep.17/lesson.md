# Canary, blue/green and traffic splitting on Cloud Run and GKE, with success metrics

A new version passed every test on staging. You still don't know how it behaves with real users, real data and real load. A canary lets you find out with a small slice of traffic, and a clear success metric tells you whether to continue or go back. Here is how to do that on Cloud Run, on Google Kubernetes Engine (GKE) and with Cloud Deploy.

## Cloud Run: revisions, tags and traffic splits

Every deployment to a Cloud Run service creates a new, immutable **revision**. The service decides how traffic is shared between revisions, which makes canaries and rollbacks simple:

```bash
# deploy the new revision with no traffic and its own URL
gcloud run deploy web --region us-central1 --image IMAGE --no-traffic --tag canary

# send 10% of traffic to it
gcloud run services update-traffic web --region us-central1 --to-tags canary=10

# all good: send everything to the latest revision
gcloud run services update-traffic web --region us-central1 --to-latest

# not good: back to the old revision
gcloud run services update-traffic web --region us-central1 --to-revisions web-00007-abc=100
```

A **tag** gives a revision its own URL (`https://canary---web-...run.app`), so you can test it before any user reaches it. Rollback is instant because the old revision is still running; nothing is rebuilt. Blue/green on Cloud Run is the same tool with only two settings: 0% then 100%.

## GKE: canaries and blue/green

On GKE you split traffic with networking, not with revisions:

- **Gateway API**: an `HTTPRoute` sends weighted traffic to two Services, for example 90 to the stable Service and 10 to the canary Service. Changing the weights moves traffic precisely.
- **Service networking**: one Service selects pods from both Deployments, so the split follows the pod count. It is simpler, but coarser.
- **Blue/green**: two complete Deployments, `blue` and `green`. You switch the Service selector or the route from one to the other in one step, and switch back to roll back. It needs double capacity during the change.

## Cloud Deploy canary strategy

Cloud Deploy can run the canary for you. In the pipeline stage you give the percentages, and Cloud Deploy creates one **phase** for each, plus a final `stable` phase:

```yaml
serialPipeline:
  stages:
  - targetId: prod
    strategy:
      canary:
        runtimeConfig:
          cloudRun:
            automaticTrafficControl: true
        canaryDeployment:
          percentages: [10, 50]
          verify: true
```

The rollout runs `canary-10`, waits, and moves on when you **advance** it (in the console or with `gcloud deploy rollouts advance`). For GKE targets, `runtimeConfig` uses `kubernetes` with either `gatewayServiceMesh` (an HTTPRoute) or `serviceNetworking`. The first rollout to a target has nothing to compare against, so Cloud Deploy skips the canary phases and deploys to stable. `verify: true` runs a **verify job** after each phase: a container you define in `skaffold.yaml` that runs checks, for example smoke tests or a query of your metrics. If it fails, the rollout fails.

## Success metrics

A canary is only useful if you decide in advance what "good" means. Compare the canary to the stable version over the same period, with enough requests to be meaningful:

| Signal | Example rule |
|---|---|
| Error rate | canary 5xx ratio no higher than stable plus a small margin |
| Latency | 95th-percentile latency within your SLO |
| Saturation | CPU, memory and instance counts in normal range |
| ML quality | prediction quality, drift or business outcomes no worse than the current model |

For a model release, the success metric often comes from the ML pipeline's telemetry: for example the rate of low-confidence predictions or a quality score from evaluation, alongside latency.

## Automating the decision

- **Verify jobs** turn your rule into a pass or fail result.
- **Cloud Deploy automation** rules can advance a rollout to the next phase after a wait, and repair rules can retry or roll back a failed rollout. The next topics cover these rules.
- **Feature flags** roll out at code level: the new code ships switched off, and you turn it on for a percentage of users, independently of the deployment. Turning a flag off is often the fastest rollback of all.

## Worked example

You deploy `web` revision 8 with `--no-traffic --tag canary`, test the tag URL, then send 10%. After 30 minutes, the stable revision shows 0.1% errors and the canary shows 4%. The rule says the canary may be at most 0.5% above stable, so you send 100% back to revision 7, keep revision 8 for investigation, and open a bug.

## Try it

1. Deploy a public sample to Cloud Run: `gcloud run deploy demo --image us-docker.pkg.dev/cloudrun/container/hello --region us-central1 --allow-unauthenticated`.
2. Deploy it again with `--no-traffic --tag canary --update-env-vars COLOR=blue`, and open the tag URL.
3. Run `gcloud run services update-traffic demo --region us-central1 --to-tags canary=10`, then look at the **Revisions** tab.
4. Clean up: `gcloud run services delete demo --region us-central1`.

## Exam tips

- Cloud Run: `--no-traffic` plus `--tag` to test safely, `update-traffic` to split, and roll back by sending 100% to the previous revision.
- Precise percentages on GKE come from Gateway API weights; service networking splits by pod count.
- Blue/green needs double capacity but gives the fastest full switch and rollback.
- Define the success metric before the rollout, and compare canary against stable.
- Verify jobs and automation rules make the go or no-go decision repeatable.

## Key terms

- **Revision**: an immutable version of a Cloud Run service.
- **Traffic tag**: a name that gives a revision its own URL.
- **Canary phase**: one step of a Cloud Deploy canary, with a traffic percentage.
- **Verify job**: a container Cloud Deploy runs to check a deployment.
- **Success metric**: the measurable rule that decides whether a rollout continues.
