# Lab: Turn logs into a metric, a dashboard and an alert people can act on

**Goal:** close the gap between what an application logs and what operations watch. You create a log-based metric that counts failed lookups in a Cloud Run service, build a dashboard as code with that metric next to the service's latency, and add an alerting policy with documentation that tells the on-call person what to do.

**Where and cost:** your `pca-lab` project, in Cloud Shell and the console under **Monitoring** and **Logging**. About 30 minutes. User-defined log-based metrics, a dashboard and one alerting policy at this volume fall within Cloud Monitoring's free allowance, and the requests stay in Cloud Run's free tier. Delete everything at the end.

**Before you start:** watch the lesson "Alerting policies people act on, and third-party notification channels". Continue in the project from the first lab. This lab reuses the email notification channel idea from the uptime and SLO lab; you create a new channel here in case you deleted it.

## Step 1: Deploy a service and generate traffic

1. Deploy the sample container:

   ```bash
   export REGION=us-central1
   gcloud run deploy shop-front \
     --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=$REGION --allow-unauthenticated
   export URL=$(gcloud run services describe shop-front --region=$REGION --format="value(status.url)")
   ```

2. Send normal requests and some for a page that doesn't exist. The sample answers every path, so you'll count requests for a "missing product" path instead of real errors:

   ```bash
   for i in $(seq 1 20); do curl -s -o /dev/null "$URL/"; done
   for i in $(seq 1 10); do curl -s -o /dev/null "$URL/product/does-not-exist"; done
   ```

## Step 2: Create a log-based metric

Cloud Run writes a request log entry for each request. A counter log-based metric counts the entries that match a filter.

```bash
gcloud logging metrics create missing-product-requests \
  --description="Requests for products that do not exist" \
  --log-filter='resource.type="cloud_run_revision" AND resource.labels.service_name="shop-front" AND httpRequest.requestUrl:"/product/does-not-exist"'
gcloud logging metrics describe missing-product-requests --format="yaml(name,filter)"
```

The output shows the metric name and its filter. Its full metric type in Monitoring is `logging.googleapis.com/user/missing-product-requests`.

A log-based metric only counts entries written after it exists. Send more traffic now:

```bash
for i in $(seq 1 15); do curl -s -o /dev/null "$URL/product/does-not-exist"; sleep 2; done
```

**UI alternative:** **Logging > Log-based Metrics > Create metric**, type **Counter**, with the same filter.

## Step 3: Create a dashboard as code

Dashboards defined in JSON can live in version control and be reviewed like code.

```bash
cat > dashboard.json <<'EOF'
{
  "displayName": "shop-front operations",
  "gridLayout": {
    "columns": "2",
    "widgets": [
      {
        "title": "Missing product requests per minute",
        "xyChart": {
          "dataSets": [{
            "timeSeriesQuery": {
              "timeSeriesFilter": {
                "filter": "metric.type=\"logging.googleapis.com/user/missing-product-requests\" resource.type=\"cloud_run_revision\"",
                "aggregation": {
                  "alignmentPeriod": "60s",
                  "perSeriesAligner": "ALIGN_SUM",
                  "crossSeriesReducer": "REDUCE_SUM"
                }
              }
            },
            "plotType": "LINE"
          }]
        }
      },
      {
        "title": "Request latency, 99th percentile",
        "xyChart": {
          "dataSets": [{
            "timeSeriesQuery": {
              "timeSeriesFilter": {
                "filter": "metric.type=\"run.googleapis.com/request_latencies\" resource.type=\"cloud_run_revision\" resource.label.\"service_name\"=\"shop-front\"",
                "aggregation": {
                  "alignmentPeriod": "60s",
                  "perSeriesAligner": "ALIGN_PERCENTILE_99",
                  "crossSeriesReducer": "REDUCE_MAX"
                }
              }
            },
            "plotType": "LINE"
          }]
        }
      }
    ]
  }
}
EOF
gcloud monitoring dashboards create --config-from-file=dashboard.json
```

The command prints `Created [...]`. In the console, open **Monitoring > Dashboards** and select **shop-front operations**. After two or three minutes the left chart shows your missing-product requests per minute and the right chart the latency.

## Step 4: Create an alerting policy with documentation

An alert people act on has a clear condition, a sensible window and instructions.

1. Open **Monitoring > Alerting > Edit notification channels**. Next to **Email**, select **Add new**, enter your address, name it `ops-email` and select **Save**.
2. Open **Monitoring > Alerting** and select **Create policy**.
3. **Select a metric:** clear **Active**, search for `missing-product-requests`, and choose **Cloud Run Revision > Logs-based metrics > logging/user/missing-product-requests**. Select **Apply**.
4. **Transform data:** rolling window **5 min**, rolling window function **sum**. Across time series: **sum**. Select **Next**.
5. **Configure alert trigger:** **Threshold**, **Above threshold**, value `5`. Select **Next**.
6. **Notifications:** choose `ops-email`. Under **Documentation**, paste:

   ```
   Clients are asking for products that do not exist (more than 5 in 5 minutes).
   Likely causes: a broken link after a catalogue change, or a scraper.
   1. Open the "shop-front operations" dashboard to see when it started.
   2. In Logs Explorer, group the requests by user agent and referrer.
   3. If a page links to removed products, tell the catalogue team.
   ```

   **Alert policy name:** `shop-front missing products`. Select **Next**, then **Create policy**.

7. Trigger it:

   ```bash
   for i in $(seq 1 20); do curl -s -o /dev/null "$URL/product/does-not-exist"; done
   ```

   Within a few minutes, an incident opens under **Monitoring > Alerting**, and you receive an email that includes your documentation. When the requests stop, the incident closes on its own.

8. Write two lines for your notes on alert hygiene: alert on symptoms users feel, and include the runbook in the alert, so the person woken at night knows the first step.

## Check your work

- `gcloud logging metrics list` shows `missing-product-requests`.
- The **shop-front operations** dashboard shows both charts with data.
- An incident opened for `shop-front missing products`, and the email included your documentation.

## Clean up

1. In the console, delete the alerting policy `shop-front missing products` (**Monitoring > Alerting > Policies**) and the `ops-email` channel (**Edit notification channels**).
2. In Cloud Shell:

   ```bash
   DASH=$(gcloud monitoring dashboards list --filter='displayName="shop-front operations"' --format="value(name)")
   gcloud monitoring dashboards delete $DASH --quiet
   gcloud logging metrics delete missing-product-requests --quiet
   gcloud run services delete shop-front --region=$REGION --quiet
   rm -f dashboard.json
   ```

## Troubleshooting

- **The metric isn't in the alert's metric list.** Clear the **Active** filter; a metric with no recent data is hidden. Or send more requests and wait a few minutes.
- **The dashboard chart for missing products is empty.** The metric only counts entries written after you created it. Run the loop in step 2 again.
- **`gcloud monitoring dashboards create` reports an invalid argument.** Check the JSON with `python3 -m json.tool dashboard.json`; a missing comma is the usual cause.
- **No email arrives.** Check the spam folder and that the channel is attached to the policy. The incident still shows under **Alerting**.
