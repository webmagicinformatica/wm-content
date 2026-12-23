# Lab: Watch Cloud Run autoscale and set its limits

**Goal:** see Cloud Run add instances under load, see the maximum instances setting stop it, and see how concurrency changes the number of instances you need.

**Where and cost:** your `devops-lab-<your initials>` project, in Cloud Shell and the Google Cloud console. About 12 minutes. A few thousand short requests stay well inside the Cloud Run free tier. The one setting that costs money while idle is **minimum instances above 0**: you set it to 1 for a moment in the last step and set it back to 0 straight away.

**Before you start:** continue with the `hello-devops` service in `us-central1`, left healthy with all traffic on the latest revision at the end of the SLO lab. The `canary` tag on the failing `v3` revision stays as it is; this lab doesn't use it. Open Cloud Shell; `PROJECT_ID` and `REGION` come from your `~/.bashrc`.

## 1. Set concurrency 5, min 0, max 5

1. In the console, open **Cloud Run**, click `hello-devops` (region `us-central1`), then **Edit & deploy new revision**.
2. On the container's **Settings** tab, set **Maximum concurrent requests per instance** to `5`.
3. Under **Revision scaling** (the section name can differ slightly; some console versions also show service-level scaling), set **Minimum number of instances** to `0` and **Maximum number of instances** to `5`.
4. Keep **Serve this revision immediately** selected and click **Deploy**.

CLI fallback (does the same):

```bash
gcloud run services update hello-devops --region us-central1 \
  --concurrency 5 --min-instances 0 --max-instances 5
```

Each change creates a new revision. Check that it receives all traffic:

```bash
gcloud run services describe hello-devops --region us-central1 \
  --format='value(status.traffic)'
```

If the output pins traffic to an older revision name, run `gcloud run services update-traffic hello-devops --region us-central1 --to-latest`. (These are direct gcloud changes; the next Cloud Deploy release would replace them.)

## 2. Generate load

1. Get the URL and test it once:

   ```bash
   URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
   curl -s $URL
   ```

   You see `namaste from Secret Manager from hello-devops v2`.

2. Send 2,000 requests, 50 at a time, and count the status codes:

   ```bash
   time (seq 2000 | xargs -P 50 -I{} curl -s -o /dev/null -w "%{http_code}\n" $URL | sort | uniq -c)
   ```

   If your organization blocks public access (`403`), use a token instead:

   ```bash
   TOKEN=$(gcloud auth print-identity-token)
   time (seq 2000 | xargs -P 50 -I{} curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $TOKEN" $URL | sort | uniq -c)
   ```

   Most responses are `200`. You may also see some `429`: 50 requests at once need 10 instances at concurrency 5, but the maximum is 5, so 25 requests can run at a time and the rest wait or are turned away. Note the `real` time printed at the end.

3. Run the same command once more so the charts have a clear peak.

## 3. Watch the metrics

1. In the console, on the `hello-devops` page, open the **Metrics** tab and choose a 1-hour range. Charts can take a minute or two to show new data.
2. Look at:
   - **Container instance count**: it rises during the load and stops at **5** (the maximum), then drops back towards 0 when the load ends.
   - **Request latencies**: the 95th and 99th percentile rise while requests wait for a free slot.
   - **Container CPU utilization**: low per instance, because each request does very little work.
3. Write down the peak instance count and the latency.

## 4. Raise concurrency to 50 and repeat

1. Change concurrency, either in **Edit & deploy new revision** (Maximum concurrent requests per instance: `50`) or with:

   ```bash
   gcloud run services update hello-devops --region us-central1 --concurrency 50
   ```

2. Run the load command from step 2 again and note the status codes and the `real` time.
3. On the **Metrics** tab, compare: the instance count now peaks much lower, often 1 or 2, because one instance accepts up to 50 requests at once. You should see few or no `429` responses. Latency per request can go up a little, because the app runs gunicorn with 8 threads, so an instance handling 50 requests queues some of them inside the container.

The lesson: with the same traffic, **instances needed is roughly concurrent requests divided by concurrency**, capped by the maximum.

## 5. Try minimum instances

1. Open **Edit & deploy new revision** and set **Minimum number of instances** to `1`. Before you deploy, read the note the console shows: a minimum instance stays running and is billed even with no traffic. Click **Deploy**.

   CLI: `gcloud run services update hello-devops --region us-central1 --min-instances 1`

2. Wait a minute and check the **Container instance count** chart: one instance stays up with no traffic, so the first request has no cold start.
3. Set it straight back to 0 (see Clean up).

## Check your work

- The **Container instance count** chart rose under load and stopped at 5 when concurrency was 5.
- You can explain why concurrency 50 needed far fewer instances: each instance took up to 50 requests at once instead of 5.
- `gcloud run services describe hello-devops --region us-central1 --format='value(spec.template.metadata.annotations)'` shows `autoscaling.knative.dev/maxScale` set to `5`.

## Clean up

Set minimum instances back to 0 so the service costs nothing while idle:

```bash
gcloud run services update hello-devops --region us-central1 --min-instances 0
```

Keep the service and its other settings; later labs use it. You can leave concurrency at 50 and max instances at 5.
