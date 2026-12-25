# Lab: Create an alerting policy, a log-based metric and an uptime check

**Goal:** watch a Cloud Run service with an uptime check, alert on errors with a log-based metric, build a dashboard, and look at platform health.

**Where and cost:** your `ace-lab` project, in the console with Cloud Shell. About 25 minutes. Cloud Run's free tier covers the service; uptime checks and a few alerting policies cost little or nothing at this scale (check the current Cloud Monitoring pricing page).

**Before you start:** use the project and region from the first lab.

## Deploy a service to watch

1. Deploy the sample container:

   ```bash
   gcloud run deploy ace-watch --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=us-central1 --allow-unauthenticated
   ```

   Copy the **Service URL**.

## Create a notification channel

2. Go to **Monitoring > Alerting > Edit notification channels**. Under **Email**, select **Add new**, enter your email address and the display name `me`, then **Save**.

## Create an uptime check

3. Go to **Monitoring > Uptime checks > Create uptime check**.
   - Protocol: **HTTPS**. Resource type: **URL**. Hostname: the service's host name, without `https://`. Path: `/`.
   - Check frequency: **1 minute**.
   - Regions: select three, for example **USA**, **Europe** and **Asia Pacific**.
   - Select **Continue** to the alert step, keep **Create an alert** on, and choose the channel `me`.
   - Title: `ace-watch-up`. Select **Create**.

## Alert on errors with a log-based metric

4. Go to **Logging > Log-based Metrics > Create metric**.
   - Metric type: **Counter**. Name: `ace_errors`.
   - Filter:

     ```
     resource.type="cloud_run_revision"
     resource.labels.service_name="ace-watch"
     severity>=ERROR
     ```

   - Select **Create metric**.
5. In the metric list, open the menu next to `ace_errors` and select **Create alert from metric**.
   - Configure the trigger: **Threshold**, above `0`.
   - Set the evaluation window or retest window to **5 minutes**.
   - Notification channel: `me`. Name: `ace-errors-alert`. Select **Create policy**.

   This service doesn't log errors, so the alert stays quiet. That's expected.

## Build a dashboard

6. Go to **Monitoring > Dashboards > Create dashboard**, name it `ace-watch`, and add three charts with **Add widget > Line**:
   - Metric **Cloud Run Revision > Request count**, filtered to `service_name = ace-watch`.
   - Metric **Cloud Run Revision > Request latencies**, aggregated as the 95th percentile.
   - Metric **logging/user/ace_errors**.
7. Call the service a few times from Cloud Shell so the charts have data:

   ```bash
   for i in $(seq 1 20); do curl -s -o /dev/null SERVICE_URL; done
   ```

## Look at platform health

8. Search the console for **Personalized Service Health**. Note any active incidents for Cloud Run or Cloud Monitoring in your region; often there are none.
9. Open **Cloud Hub** and look at the application health and active events it shows for your project. Ask **Gemini Cloud Assist** "Is anything wrong with ace-watch?" and compare its answer with your dashboard.

## Check your work

- The uptime check shows passing results from three regions.
- **Monitoring > Alerting** lists `ace-watch-up` and `ace-errors-alert` as enabled.

## Clean up

Delete, in the console:

- the alerting policies, in **Monitoring > Alerting**;
- the uptime check, in **Monitoring > Uptime checks**;
- the `ace_errors` metric, in **Logging > Log-based Metrics**;
- the `ace-watch` dashboard, in **Monitoring > Dashboards**.

Then delete the service:

```bash
gcloud run services delete ace-watch --region=us-central1 --quiet
```

You can keep the email notification channel for later work.
