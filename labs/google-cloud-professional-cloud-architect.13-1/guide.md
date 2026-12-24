# Lab: An uptime check, an alerting policy and an SLO for a Cloud Run service

**Goal:** set up the basics of operations for a service: an uptime check from several regions, an alert that reaches a person, and an availability SLO with a burn-rate alert. Then break the service on purpose and watch it all react.

**Where and cost:** your `pca-lab` project, mostly in the console under **Monitoring**, with Cloud Shell for the service. About 30 minutes. Uptime checks, alerting and SLOs at this scale fall within Cloud Monitoring's free allowance, and Cloud Run's free tier covers the requests.

**Before you start:** continue in the project and region (`us-central1`) from the earlier labs. The Cloud Run and Monitoring APIs are enabled.

## Deploy the service

1. In Cloud Shell, deploy the sample container:

   ```bash
   gcloud run deploy ops-demo \
     --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=us-central1 --allow-unauthenticated
   ```

   Copy the hostname from the **Service URL**, without `https://`, for example `ops-demo-abc123-uc.a.run.app`.

## Create a notification channel

2. In the console, go to **Monitoring > Alerting** and select **Edit notification channels**.
   - Next to **Email**, select **Add new**.
   - Email address: your own. Display name: `me-email`. Select **Save**.

## Create the uptime check and its alert

3. Go to **Monitoring > Uptime checks** and select **Create uptime check**.
   - **Protocol:** HTTPS. **Resource type:** URL. **Hostname:** the hostname you copied. **Path:** `/`.
   - **Check frequency:** 1 minute.
   - Expand **More target options**. Under **Regions**, select at least three regions, for example a USA, a Europe and an Asia Pacific location. Select **Continue**.
   - **Response validation:** keep the defaults (a 2xx response passes). Select **Continue**.
   - **Alert & notification:** keep **Create an alert** turned on, and under **Notification channels** select `me-email`. Select **Continue**.
   - Title: `ops-demo uptime`. Select **Test** to see a successful response, then **Create**.
4. Open the new check. After two or three minutes, the **Uptime** panel shows results from each region you chose.

   The alert you created appears under **Monitoring > Alerting > Policies** as an alerting policy for the uptime check failing.

## Define an SLO with a burn-rate alert

5. Go to **Monitoring > SLOs**. Cloud Run services are detected automatically: select **ops-demo** in the services list. (If it isn't listed yet, wait a few minutes after sending a request to the URL.)
6. Select **Create SLO**.
   - **Metric:** Availability. **Evaluation method:** Request-based. Select **Continue**.
   - **Compliance period:** Rolling, **7 days**. **Performance goal:** `99%`. Select **Continue**, then **Create SLO**.

   The service page now shows the SLO, its current compliance and the remaining error budget.
7. Next to the SLO, select **Create SLO alert**.
   - **Lookback duration:** 60 minutes. **Burn rate threshold:** `10`.
   - Notification channel: `me-email`. Select **Save**.

   A burn rate of 10 means the error budget is being used ten times faster than the SLO allows: a fast-burn alert.

## Make the check fail, then recover

8. In Cloud Shell, block traffic from the internet:

   ```bash
   gcloud run services update ops-demo --region=us-central1 --ingress=internal
   ```

   Requests from the uptime checkers are now refused. Within a few minutes the uptime check turns red in each region, and you receive an email from the alerting policy.
9. Restore public access:

   ```bash
   gcloud run services update ops-demo --region=us-central1 --ingress=all
   ```

   The check turns green again, and the alert incident closes on its own after the condition clears.

## Check your work

- The uptime check shows results from three regions.
- **Alerting > Policies** lists the uptime alert and the SLO burn-rate alert.
- **SLOs** shows a 99% availability SLO over a rolling 7 days for `ops-demo`.
- You saw the check fail and recover.

## Clean up

Delete in this order, from the console:

1. **Monitoring > SLOs > ops-demo**: delete the SLO (this removes its alert's condition; delete the burn-rate alerting policy under **Alerting > Policies** if it remains).
2. **Monitoring > Alerting > Policies**: delete the uptime alerting policy.
3. **Monitoring > Uptime checks**: delete `ops-demo uptime`.
4. **Monitoring > Alerting > Edit notification channels**: delete `me-email`.

Then delete the service:

```bash
gcloud run services delete ops-demo --region=us-central1 --quiet
```
