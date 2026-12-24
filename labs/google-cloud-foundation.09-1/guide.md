# Lab: Add an uptime check, an alert and a log sink for your Cloud Run service

**Goal**: watch your `hello` Cloud Run service from outside with an uptime check, get an email when it fails, count its errors with a log-based metric, and copy its request logs to BigQuery. Then break it on purpose and watch the alert open and close.

**Where and cost**: your lab project, in Cloud Shell and the Google Cloud console. About 30 minutes. At this scale, uptime checks, one alerting policy, a log-based metric and a few megabytes of logs in BigQuery cost little or nothing; check the current Cloud Monitoring and Cloud Logging pricing pages for the free allowances.

**Before you start**

- Continue in Cloud Shell with your lab project. You need the `hello` service, the `apps` repository and the `~/hello` folder from the Cloud Run lab.
- Load the service URL and host name:

  ```bash
  URL=$(gcloud run services describe hello --region=$REGION --format='value(status.url)')
  HOST=${URL#https://}
  echo $URL $HOST
  ```

  You see the `https://hello-...run.app` URL and the same address without `https://`.

## 1. Add a failure path and deploy version 3

The app needs a way to fail. This version returns HTTP 500 on `/fail`, and on every path if the variable `BROKEN` is `true`:

```bash
cd ~/hello
cat > app.py <<'PY'
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MESSAGE = "Hello from Cloud Run, version 3"
BROKEN = os.environ.get("BROKEN") == "true"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if BROKEN or self.path == "/fail":
            status, text = 500, "Something went wrong"
        else:
            status, text = 200, MESSAGE
        body = (text + "\n").encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


port = int(os.environ.get("PORT", "8080"))
ThreadingHTTPServer(("", port), Handler).serve_forever()
PY
IMAGE=us-central1-docker.pkg.dev/$PROJECT_ID/apps/hello
gcloud builds submit --tag $IMAGE:v3 .
gcloud run deploy hello --image=$IMAGE:v3 --region=$REGION
gcloud run services update-traffic hello --region=$REGION --to-latest
curl $URL
```

The rollback in the Cloud Run lab pinned traffic to the first revision, so `--to-latest` sends traffic to new revisions again. `curl` prints `Hello from Cloud Run, version 3`.

## 2. Create an email notification channel

1. In the console, open **Monitoring > Alerting** and choose **Edit notification channels**.
2. Next to **Email**, choose **Add new**. **Email address**: your own address. **Display name**: `Lab email`. Choose **Save**.

## 3. Create an uptime check with an alert

1. Open **Monitoring > Uptime checks** and choose **Create uptime check**.
2. **Protocol**: HTTPS. **Resource type**: URL. **Hostname**: the value of `$HOST`. **Path**: `/`. **Check frequency**: 1 minute. Choose **Continue**.
3. Keep the default response validation (any 2xx status passes). Choose **Continue**.
4. Under **Alert & notification**, keep **Create an alert** on, and in **Notification channels** select `Lab email`. Choose **Continue**.
5. **Title**: `hello-uptime`. Choose **Test** to check it can reach the service (you see a 200 response), then **Create**.

The console creates the uptime check and an alerting policy that fires when the check fails. You can see the policy under **Monitoring > Alerting > Policies**. After a few minutes, the uptime check shows green ticks from several checker regions.

To create only the uptime check from Cloud Shell instead:

```bash
gcloud monitoring uptime create hello-uptime --resource-type=uptime-url \
  --resource-labels=host=$HOST,project_id=$PROJECT_ID \
  --protocol=https --path=/ --period=1
```

You would then add the alerting policy in the console from the check's page.

## 4. Count 500 errors with a log-based metric

1. Create a counter metric for `hello` requests that returned 500:

   ```bash
   gcloud logging metrics create hello-500s \
     --description="hello requests with status 500" \
     --log-filter='resource.type="cloud_run_revision" AND resource.labels.service_name="hello" AND httpRequest.status=500'
   ```

   It prints `Created [hello-500s]`. In the console, it appears in **Logging > Log-based metrics** under **User-defined metrics**.
2. Make some errors:

   ```bash
   for i in $(seq 1 20); do curl -s -o /dev/null -w "%{http_code}\n" $URL/fail; done
   ```

   Each line prints `500`. A log-based metric counts only entries that arrive after you create it.
3. Open **Monitoring > Metrics Explorer**. In **Select a metric**, choose **Cloud Run Revision > Logs-based metrics > logging/user/hello-500s** and choose **Apply**. After a minute or two the chart shows the 20 errors.

## 5. Route request logs to BigQuery

1. Create the dataset and a sink. A **sink** copies matching log entries to a destination:

   ```bash
   bq --location=US mk --dataset $PROJECT_ID:run_logs
   gcloud logging sinks create hello-to-bq \
     bigquery.googleapis.com/projects/$PROJECT_ID/datasets/run_logs \
     --log-filter='resource.type="cloud_run_revision" AND resource.labels.service_name="hello" AND log_id("run.googleapis.com/requests")' \
     --use-partitioned-tables
   ```

   The sink command prints `Created [...]` and reminds you to grant the sink's service account permission to write to the dataset.
2. Grant the sink's **writer identity** the BigQuery Data Editor role:

   ```bash
   WRITER=$(gcloud logging sinks describe hello-to-bq --format='value(writerIdentity)')
   echo $WRITER
   gcloud projects add-iam-policy-binding $PROJECT_ID --member="$WRITER" \
     --role=roles/bigquery.dataEditor
   ```

   `echo` prints `serviceAccount:` followed by a Google-managed address. In production you'd grant this on the dataset only, from **BigQuery > run_logs > Share**.
3. Send a few requests (`for i in $(seq 1 5); do curl -s $URL; done`), wait a few minutes, then list the tables:

   ```bash
   bq ls run_logs
   ```

   You see the table `run_googleapis_com_requests`. In the console, the sink is listed under **Logging > Log Router**.

## 6. Break the service and watch the alert

1. Note the healthy revision, then deploy a broken one:

   ```bash
   GOOD=$(gcloud run services describe hello --region=$REGION --format='value(status.latestReadyRevisionName)')
   echo $GOOD
   gcloud run services update hello --region=$REGION --update-env-vars=BROKEN=true
   curl -s -o /dev/null -w "%{http_code}\n" $URL
   ```

   The new revision gets all traffic, and `curl` prints `500`.
2. Within a few minutes, **Monitoring > Uptime checks** shows the check failing, **Monitoring > Alerting** lists an open **incident**, and an email arrives at your address.
3. Roll back to the healthy revision:

   ```bash
   gcloud run services update-traffic hello --region=$REGION --to-revisions=$GOOD=100
   curl $URL
   ```

   `curl` prints version 3 again. After the checks pass for a few minutes, the incident closes and you may get a second email saying it was resolved.

## Check your work

- **Monitoring > Alerting** shows an incident for `hello-uptime` that opened and then closed.
- Metrics Explorer shows `logging/user/hello-500s` counting the 500 responses.
- `bq ls run_logs` lists a table of request logs.

## Clean up

1. In the console, delete the alerting policy (**Monitoring > Alerting > Policies**, select it, **Delete**), then the uptime check (**Monitoring > Uptime checks**, its menu, **Delete**), then the `Lab email` channel (**Monitoring > Alerting > Edit notification channels**, the bin icon). The uptime check can't be deleted while a policy uses it, so keep this order.
2. In Cloud Shell, delete the rest, including the `hello` service and the `apps` repository with its images:

   ```bash
   WRITER=$(gcloud logging sinks describe hello-to-bq --format='value(writerIdentity)')
   gcloud projects remove-iam-policy-binding $PROJECT_ID --member="$WRITER" \
     --role=roles/bigquery.dataEditor --quiet > /dev/null
   gcloud logging metrics delete hello-500s --quiet
   gcloud logging sinks delete hello-to-bq --quiet
   bq rm -r -f run_logs
   gcloud run services delete hello --region=$REGION --quiet
   gcloud artifacts repositories delete apps --location=us-central1 --quiet
   rm -rf ~/hello
   ```

   The first commands remove the sink's access to BigQuery. The delete commands each print a `Deleted` line, except `bq rm` and `rm`, which print nothing. Keep `app-sa` and the lab project for the next lab; the last lab deletes the project.
