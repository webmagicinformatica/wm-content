# Lab: Define an availability SLO and a burn-rate alert

**Goal:** give `hello-devops` an availability service level objective (SLO) of 99% over a rolling 7 days, add a burn-rate alert that emails you, watch the error budget move when errors happen, and save the SLO definition beside your code.

**Where and cost:** your `devops-lab-<your initials>` project, in Cloud Shell and the Google Cloud console. About 15 minutes. SLOs and alert policies cost nothing; the few hundred Cloud Run requests you send stay well inside the free tier.

**Before you start:** you need the `hello-devops` Cloud Run service in `us-central1` from the earlier labs. It serves `v2` as `hello-runtime` with the `greeting` secret, and the canary lab left a `canary` tag on a failing `v3` revision that gets no normal traffic. Open Cloud Shell; `PROJECT_ID` and `REGION` come from your `~/.bashrc`.

## 1. Put the service in a known, healthy state

This step makes sure all normal traffic goes to the healthy latest revision. It does not create a new revision, and it keeps the `canary` tag.

1. In Cloud Shell, run:

   ```bash
   gcloud run services update-traffic hello-devops --region us-central1 --to-latest
   URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
   curl -s $URL
   ```

   The last command prints `namaste from Secret Manager from hello-devops v2`.

2. If `curl` returns `403 Forbidden`, your organization blocks public access. Use this form for every `curl` in this lab instead:

   ```bash
   curl -s -H "Authorization: Bearer $(gcloud auth print-identity-token)" $URL
   ```

Note: traffic changes made directly with gcloud would be replaced by the next Cloud Deploy release, which is fine for the lab.

## 2. Send steady traffic

The SLO needs data. Leave this loop running in a second Cloud Shell tab (click **+** on the terminal tab bar), and run the `URL=` line there first:

```bash
while true; do curl -s -o /dev/null -w "%{http_code}\n" $URL; sleep 1; done
```

You see a stream of `200`. Leave it running until the end of the lab, then press **Ctrl+C**.

## 3. Create the SLO

1. In the console, open **Monitoring > SLOs**.
2. Monitoring lists your Cloud Run service as a candidate, but it is not a service with SLOs until you choose it. Click **Define service**, open the **Service Candidates** tab, click `hello-devops` (Cloud Run, `us-central1`) and click **Submit**. If `hello-devops` already appears in the **Services** list, skip this.
3. Click the service name, then **Create SLO**.
4. On **Set your SLI**: choose **Availability** and **Request-based**. Click **Continue**.
5. On **Define SLI details**, there is nothing to set for a request-based availability SLI. The preview chart shows recent availability. Click **Continue**.
6. On **Set your SLO**:
   - Compliance period: **Rolling window**
   - Period length: **7 days**
   - Performance goal: **99%**
7. Click **Continue**, set the display name to `99% availability - 7 day rolling`, then click **Create SLO**.

The SLO now shows a **current status** and an **error budget remaining** value. With little history, the numbers can look odd for the first few minutes.

## 4. Create the burn-rate alert

1. If you don't have an email notification channel yet: open **Monitoring > Alerting**, click **Edit notification channels**, find **Email**, click **Add new**, enter your address and the display name `lab-email`, and save.
2. Back on the service page, find the SLO in the **Current status** pane and click **Create SLO alert**.
3. In **Set SLO alert conditions**, set:
   - Display name: `hello-devops fast burn`
   - Lookback duration: **60 minutes**
   - Burn rate threshold: **10**
4. Click **Next**, select the `lab-email` channel, and click **Next** again.
5. Skip the optional documentation and click **Save**.

A burn rate of 10 means the budget would run out ten times faster than an even pace. On a 7-day SLO, that is the whole budget in under 17 hours.

## 5. Spend some error budget

1. In Cloud Shell, get the URL of the failing revision that the canary lab tagged `canary`. It gets no normal traffic, and about one request in five fails with a 500:

   ```bash
   CANARY_URL=$(gcloud run services describe hello-devops --region us-central1 --format=json \
     | jq -r '.status.traffic[] | select(.tag=="canary") | .url')
   echo $CANARY_URL
   ```

   If it prints nothing, the tag is gone. Re-create the failing revision, then put the service template back to `v2` without the error rate, so normal traffic stays healthy:

   ```bash
   gcloud run deploy hello-devops --region us-central1 \
     --image us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:v3 \
     --update-env-vars ERROR_RATE=0.2 --no-traffic --tag canary
   gcloud run deploy hello-devops --region us-central1 \
     --image us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:v2 \
     --remove-env-vars ERROR_RATE
   gcloud run services update-traffic hello-devops --region us-central1 --to-latest
   ```

   Then run the `CANARY_URL=` command again.

2. Send it traffic for about two minutes:

   ```bash
   for i in $(seq 240); do curl -s -o /dev/null -w "%{http_code}\n" $CANARY_URL; sleep 0.5; done | sort | uniq -c
   ```

   You see mostly `200` and about 50 `500`.

3. Wait a few minutes, then open the SLO again. The **error budget** chart drops, because requests to the tagged revision count for the whole service. With so little traffic, a few dozen failures spend a large share of a 99% budget. The alert fires only if the burn rate over the last hour passes 10, so it may or may not email you. Either outcome is fine.

## 6. Save the SLO definition beside your code

Export the SLO with the Cloud Monitoring API:

```bash
TOKEN=$(gcloud auth print-access-token)
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://monitoring.googleapis.com/v3/projects/$PROJECT_ID/services" \
  | jq -r '.services[] | "\(.name)  \(.displayName)"'
```

Copy the `name` of the `hello-devops` service (it looks like `projects/123456789/services/...`), then:

```bash
SERVICE=projects/PASTE/services/PASTE
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://monitoring.googleapis.com/v3/$SERVICE/serviceLevelObjectives" > ~/devops-lab/app/slo.json
jq '.serviceLevelObjectives[] | {displayName, goal, rollingPeriod}' ~/devops-lab/app/slo.json
```

The output shows your display name, `"goal": 0.99` and `"rollingPeriod": "604800s"` (7 days in seconds).

## Check your work

- **Monitoring > SLOs** shows the SLO with its compliance and a remaining error budget.
- **Monitoring > Alerting** lists the `hello-devops fast burn` policy.
- `~/devops-lab/app/slo.json` contains the SLO definition.

## Clean up

1. Stop the traffic loop with **Ctrl+C**.
2. Nothing else to reset: normal traffic is still 100% on the healthy latest revision. Keep the `canary` tag, because the logging and alerting labs send errors through it.
3. Keep the SLO, the alert policy and the `lab-email` channel: they cost nothing, the alerting lab reuses the channel, and the final clean-up lab deletes them all.
