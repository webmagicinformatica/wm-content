# Lab: Create a log-based metric and an uptime check

**Goal:** count the `hello-devops` server errors per revision with a log-based metric, and probe the service from three regions with an uptime check.

**Where and cost:** your Google Cloud DevOps lab project, in Cloud Shell and the console. About 12 minutes. The log-based metric costs nothing at this volume. The uptime check runs every 5 minutes and stays within the small free monthly allotment for uptime checks; check the current Cloud Monitoring pricing page. Delete it at the end of the course.

**Before you start:** continue in Cloud Shell in your `devops-lab-<your initials>` project, with `PROJECT_ID` and `REGION=us-central1` set by `~/.bashrc`, and the `hello-devops` Cloud Run service in `us-central1` from the earlier labs.

## Part 1: Find the failing canary

You need some 500 responses to count. The canary lab left a `v3` revision that fails 20% of requests, reachable only through its `canary` tag, so normal traffic stays healthy.

1. In Cloud Shell, run:

```bash
URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
CANARY_URL=$(gcloud run services describe hello-devops --region us-central1 --format=json \
  | jq -r '.status.traffic[] | select(.tag=="canary") | .url')
echo "$URL"; echo "$CANARY_URL"
```

It prints two addresses. The canary address starts with `https://canary---`. If the second line is empty, the tag is gone. Re-create the failing revision, put the template back to `v2` without the error rate, and run the commands above again:

```bash
IMG=us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops
gcloud run deploy hello-devops --region us-central1 --image $IMG:v3 \
  --update-env-vars ERROR_RATE=0.2 --no-traffic --tag canary
gcloud run deploy hello-devops --region us-central1 --image $IMG:v2 --remove-env-vars ERROR_RATE
gcloud run services update-traffic hello-devops --region us-central1 --to-latest
```

2. Check both answer. Each prints a greeting (the canary may sometimes print `simulated failure`):

```bash
curl -s "$URL"; curl -s "$CANARY_URL"
```

If you get `403 Forbidden`, your organization blocks public access: add `-H "Authorization: Bearer $(gcloud auth print-identity-token)"` to every `curl` in this lab.

## Part 2: Create the log-based metric

3. In the console, open **Logging > Log-based Metrics** and click **Create metric**.
4. Fill in:
   - **Metric type:** `Counter`
   - **Log-based metric name:** `hello_errors`
   - **Description:** `5xx responses from hello-devops`
   - **Units:** leave `1`
5. Under **Filter selection > Build filter**, paste:

```
resource.type="cloud_run_revision"
resource.labels.service_name="hello-devops"
httpRequest.status>=500
```

   Click **Preview logs** to see matching entries (there may be none yet).
6. Under **Labels**, click **Add label** and enter:
   - **Label name:** `revision`
   - **Label type:** `String`
   - **Field name:** `resource.labels.revision_name`
   - **Regular expression:** leave empty

   Click **Done**, then **Create metric**.

CLI fallback: save this as `hello_errors.yaml` and run `gcloud logging metrics create hello_errors --config-from-file=hello_errors.yaml`.

```yaml
description: 5xx responses from hello-devops
filter: resource.type="cloud_run_revision" AND resource.labels.service_name="hello-devops" AND httpRequest.status>=500
metricDescriptor:
  metricKind: DELTA
  valueType: INT64
  labels:
  - key: revision
    valueType: STRING
    description: Cloud Run revision
labelExtractors:
  revision: EXTRACT(resource.labels.revision_name)
```

The metric counts only entries written after it exists, which is why you send traffic next.

## Part 3: Create the uptime check

7. Open **Monitoring > Uptime checks** and click **Create uptime check**.
8. Under **Target**:
   - **Protocol:** `HTTPS`
   - **Resource type:** `URL`
   - **Hostname:** your service host, the value of `echo ${URL#https://}` (no `https://`)
   - **Path:** `/`
   - **Check frequency:** `5 minutes`
9. Expand **More target options** and, under **Regions**, select three regions, for example **USA**, **Europe** and **Asia Pacific** (the console may list individual locations instead; pick three). Click **Continue**.
10. Under **Response validation**, keep the defaults (any 2xx status passes). Click **Continue**.
11. Under **Alert & notification**, turn off **Create an alert** for now; you will build alerts in the next lab. Click **Continue**.
12. **Title:** `hello-devops-uptime`. Click **Test**: you should see a success response. Then click **Create**.

CLI fallback:

```bash
gcloud monitoring uptime create hello-devops-uptime \
  --resource-type=uptime-url \
  --resource-labels=host=${URL#https://},project_id=$PROJECT_ID \
  --protocol=https --path=/ --period=5 \
  --regions=usa-iowa,europe,asia-pacific
```

If your service is not public, the check fails with 403; see the Cloud Monitoring documentation on authenticated uptime checks for Cloud Run.

## Part 4: Send traffic and chart the errors

13. Send 50 normal requests and 100 canary requests, printing only the status codes:

```bash
for i in $(seq 50); do curl -s -o /dev/null -w '%{http_code}\n' "$URL"; done | sort | uniq -c
for i in $(seq 100); do curl -s -o /dev/null -w '%{http_code}\n' "$CANARY_URL"; done | sort | uniq -c
```

Expect all `200` for the first loop, and roughly 80 `200` and 20 `500` for the second.

14. Wait two or three minutes. Open **Monitoring > Metrics explorer**.
15. In **Select a metric**, search for `hello_errors` and choose **Cloud Run Revision > Logs-based metrics > logging/user/hello_errors**. Click **Apply**.
16. Under **Aggregation**, choose `Sum` and group by `revision`. Set the time range to **Last 30 minutes**.

You should see one line, for the canary revision, with about 20 errors in total. Run the canary loop again and watch a second rise appear.

## Part 5: Look at the uptime results

17. Open **Monitoring > Uptime checks** and click `hello-devops-uptime`.
18. Look at **Uptime** and **Latency** and the per-region table. After a few minutes each of the three regions shows a passed result and its own latency, usually lowest from the region closest to `us-central1`.

## Check your work

- `hello_errors` shows a count by revision in Metrics Explorer, with the errors on the canary revision.
- The uptime check passes from three regions.

## Clean up

Keep everything for the next lab: the `hello_errors` metric, the uptime check and the `canary` tag. The metric costs nothing. Delete the uptime check at the end of the course, because it runs every 5 minutes:

```bash
gcloud monitoring uptime list-configs --format='value(name,displayName)'
gcloud monitoring uptime delete CHECK_ID
```

Or open **Monitoring > Uptime checks**, select `hello-devops-uptime` and click **Delete**.
