# Lab: Build a dashboard and an alert with a notification channel

**Goal:** build a `hello-devops` dashboard with a playbook, and an alert on `hello_errors` that emails you, then trigger it and handle the incident.

**Where and cost:** your Google Cloud DevOps lab project, in Cloud Shell and the console. About 12 minutes. Dashboards, email channels and alert policies on this metric cost nothing at this volume; check the current Cloud Monitoring pricing page. Delete the alert policy at the end of the course.

**Before you start:** continue from the previous lab. You need the `hello_errors` log-based metric and the `canary` tag on `hello-devops` in `us-central1`. In a new Cloud Shell session, set the addresses again:

```bash
URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
CANARY_URL=$(gcloud run services describe hello-devops --region us-central1 --format=json \
  | jq -r '.status.traffic[] | select(.tag=="canary") | .url')
```

If your organization blocks public access, add `-H "Authorization: Bearer $(gcloud auth print-identity-token)"` to each `curl`.

## Part 1: Create the dashboard

1. Open **Monitoring > Dashboards** and click **Create dashboard** (it may read **Create custom dashboard**). Name it `hello-devops`.
2. Click **Add widget > Line chart**. In **Select a metric** choose **Cloud Run Revision > Request_count** (`run.googleapis.com/request_count`) and click **Apply**. Add a **Filter**: `service_name = hello-devops`. Under **Aggregation** choose `Sum` grouped by `revision_name`. **Widget title:** `Request count`. Click **Apply**.
3. Add another **Line chart** with **Cloud Run Revision > Request_latencies**, the same filter, and **Aggregation** `95th percentile` grouped by `revision_name`. **Widget title:** `Latency p95`.
4. Add a third **Line chart** with **Cloud Run Revision > Logs-based metrics > logging/user/hello_errors**, **Aggregation** `Sum` grouped by `revision`. **Widget title:** `hello_errors`.

You now have three charts. Arrange them by dragging if you like.

## Part 2: Add a filter and a playbook

5. In the dashboard toolbar, click **Filter** (or **Add filter**) and choose the label `revision_name`. Leave its value as all for now. Pick one revision from the list to see all three charts narrow to it, then clear it.
6. Click **Add widget > Text**. **Title:** `Playbook`. Paste:

```markdown
**hello-devops errors**
1. Check `hello_errors` by revision: is one revision failing?
2. If it is a new revision, send 100% traffic to the last good one:
   `gcloud run services update-traffic hello-devops --region us-central1 --to-revisions=GOOD_REVISION=100`
3. Check Logs Explorer for `httpRequest.status>=500` on that revision.
```

7. Click **Apply**. Copy the dashboard's address from the browser's address bar; you will link it from the alert.

## Part 3: Create the channel and the alert

8. You created the `lab-email` channel in the SLO lab; check that it is there in **Monitoring > Alerting > Edit notification channels**, under **Email**. If it is missing, click **Add new** next to **Email**, enter your own address with the **Display name** `lab-email`, and click **Save**.
9. Back in **Alerting**, click **Create policy**.
10. **Select a metric:** **Cloud Run Revision > Logs-based metrics > logging/user/hello_errors**, then **Apply**.
11. Under **Transform data**: **Rolling window:** `5 min`; **Rolling window function:** `sum` (choose `delta` if `sum` is not listed); **Across time series > Time series aggregation:** `sum`. Click **Next**.
12. **Condition type:** `Threshold`; **Alert trigger:** `Any time series violates`; **Threshold position:** `Above threshold`; **Threshold value:** `5`. Leave **Retest window** at `No retest`. Click **Next**.
13. **Notification channels:** select `lab-email`.
14. **Name the alert policy:** `hello_errors above 5`. **Severity:** `Error`. In **Documentation**, write:

```markdown
More than 5 server errors from hello-devops in 5 minutes.
Playbook and charts: PASTE_THE_DASHBOARD_ADDRESS_HERE
```

15. Click **Next**, review the summary, then **Create policy**.

## Part 4: Trigger it and handle the incident

16. Send 200 requests to the failing canary:

```bash
for i in $(seq 200); do curl -s -o /dev/null -w '%{http_code}\n' "$CANARY_URL"; done | sort | uniq -c
```

Expect roughly 160 `200` and 40 `500`.

17. Wait about five minutes. Log-based metrics arrive with a short delay. You receive an email from Google Cloud Monitoring that names the policy and includes your documentation.
18. Open **Monitoring > Alerting**. Under **Incidents**, click the open incident for `hello_errors above 5`. Look at the chart and documentation, then click **Acknowledge incident**. The state changes to **Acknowledged**. It closes on its own once errors stop.

## Part 5: Export the dashboard as JSON

19. In Cloud Shell:

```bash
DASH=$(gcloud monitoring dashboards list --filter='displayName="hello-devops"' --format='value(name)')
gcloud monitoring dashboards describe "$DASH" --format=json > ~/devops-lab/hello-devops-dashboard.json
head -n 20 ~/devops-lab/hello-devops-dashboard.json
```

You see the dashboard's `displayName`, its layout and the widgets' queries. Keep this file with your code so the dashboard can be reviewed and recreated with `gcloud monitoring dashboards create --config-from-file`.

## Check your work

- The `hello-devops` dashboard shows three charts, a revision filter and a playbook.
- The alert fired, you received the email, and the incident shows as acknowledged in Monitoring.
- `~/devops-lab/hello-devops-dashboard.json` exists.

## Clean up

Make the service clean for later labs: make sure all traffic is on the latest revision and drop the `canary` tag. The failing `v3` revision stays in the revision list, but nothing can reach it any more:

```bash
gcloud run services update-traffic hello-devops --region us-central1 --to-latest
gcloud run services update-traffic hello-devops --region us-central1 --remove-tags canary
```

`curl -s "$URL"` should still return `namaste from Secret Manager from hello-devops v2`. Keep the dashboard (it costs nothing), the `hello_errors` metric and the uptime check. Delete the alert policy at the end of the course in **Monitoring > Alerting** (select `hello_errors above 5` and click **Delete**), and the `lab-email` channel under **Edit notification channels**.
