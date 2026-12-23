# Lab: Define an availability SLO and a burn-rate alert

**Goal:** give `hello-devops` an availability service level objective (SLO) of 99% over a rolling 7 days, add a burn-rate alert that emails you, watch the error budget move when errors happen, and save the SLO definition beside your code.

**Where and cost:** your `devops-lab-<your initials>` project, in Cloud Shell and the Google Cloud console. About 15 minutes. SLOs and alert policies cost nothing; the few hundred Cloud Run requests you send stay well inside the free tier.

**Before you start:** you need the `hello-devops` Cloud Run service in `us-central1` from the continuous delivery labs, with images `v2` and `v3` in `devops-repo`. Open Cloud Shell; `PROJECT_ID` and `REGION` come from your `~/.bashrc`.

## 1. Put the service in a known, healthy state

Earlier labs may have left a canary revision or pinned traffic. This step makes sure all traffic goes to a healthy latest revision.

1. In Cloud Shell, run:

   ```bash
   gcloud run services update hello-devops --region us-central1 --update-env-vars ERROR_RATE=0
   gcloud run services update-traffic hello-devops --region us-central1 --to-latest
   URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
   curl -s $URL
   ```

   The last command prints a line such as `hello from Secret Manager from hello-devops v3`. The version you see depends on what you deployed last; any healthy answer is fine.

2. If `curl` returns `403 Forbidden`, your organization blocks public access. Use this form for every `curl` in this lab instead:

   ```bash
   curl -s -H "Authorization: Bearer $(gcloud auth print-identity-token)" $URL
   ```

Note: these changes are made directly with gcloud. The next Cloud Deploy release would replace them, which is fine for the lab.

## 2. Send steady traffic

The SLO needs data. Leave this loop running in a second Cloud Shell tab (click **+** on the terminal tab bar), and run the `URL=` line there first:

```bash
while true; do curl -s -o /dev/null -w "%{http_code}\n" $URL; sleep 1; done
```

You see a stream of `200`. Leave it running until the end of the lab, then press **Ctrl+C**.

## 3. Create the SLO

1. In the console, open **Monitoring > SLOs**.
2. Find `hello-devops` in the list of services. Cloud Run services are usually detected automatically. If it is not listed, click **Define service** (the wording may differ slightly), choose **Cloud Run**, select `hello-devops` in `us-central1` and save.
3. Click the service name, then **Create SLO**.
4. On **Set your service-level indicator**: choose **Availability** and **Request-based**. Click **Continue**.
5. On the SLI details step, keep the suggested request metric. The preview chart shows recent availability. Click **Continue**.
6. On **Set your service-level objective (SLO)**:
   - Compliance period type: **Rolling**
   - Period length: **7 days**
   - Performance goal: **99%**
7. Click **Continue**, give it the display name `99% availability - 7 day rolling`, then **Create SLO**.

The SLO now shows a **current status** and an **error budget remaining** value. With little history, the numbers can look odd for the first few minutes.

## 4. Create the burn-rate alert

1. If you don't have an email notification channel yet: open **Monitoring > Alerting**, click **Edit notification channels**, find **Email**, click **Add new**, enter your address and the display name `lab-email`, and save.
2. Back on the SLO, click **Create SLO alert** (on the SLO's row or its alerts section).
3. Set:
   - Lookback duration: **60 minutes**
   - Burn rate threshold: **10**
4. Click **Next**, select the `lab-email` channel, and click **Next** again.
5. Name the alert `hello-devops fast burn` and click **Save**.

A burn rate of 10 means the budget would run out ten times faster than an even pace. On a 7-day SLO, that is the whole budget in under 17 hours.

## 5. Spend some error budget

1. In Cloud Shell, deploy a failing revision that gets no normal traffic, only a tagged URL:

   ```bash
   gcloud run deploy hello-devops --region us-central1 \
     --image us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:v3 \
     --update-env-vars ERROR_RATE=0.5 --no-traffic --tag canary
   CANARY_URL=$(gcloud run services describe hello-devops --region us-central1 --format=json \
     | jq -r '.status.traffic[] | select(.tag=="canary") | .url')
   echo $CANARY_URL
   ```

   About half the requests to this revision fail with a 500.

2. Send it traffic for about a minute:

   ```bash
   for i in $(seq 120); do curl -s -o /dev/null -w "%{http_code}\n" $CANARY_URL; sleep 0.5; done | sort | uniq -c
   ```

   You see a mix of `200` and `500`.

3. Wait a few minutes, then open the SLO again. The **error budget** chart drops, because requests to the tagged revision count for the whole service. With so little traffic, a minute of failures can spend a large share of a 99% budget, and the alert may fire and email you. Either outcome is fine.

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
2. Put the service back in a healthy state for the next lab:

   ```bash
   gcloud run services update hello-devops --region us-central1 --update-env-vars ERROR_RATE=0 --remove-tags canary
   gcloud run services update-traffic hello-devops --region us-central1 --to-latest
   ```

3. Keep the SLO and the alert policy if you like: they cost nothing. Delete them at the end of the course (on the SLO, use the delete option; in **Monitoring > Alerting**, delete `hello-devops fast burn`), or in the final clean-up lab.
