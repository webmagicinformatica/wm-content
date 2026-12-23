# Lab: Query logs and route them to BigQuery with an exclusion

**Goal**: find your service's errors in the Logs Explorer and save the query, send Cloud Run logs to BigQuery and count errors per revision with SQL, then cut log storage with a sampled exclusion on the `_Default` sink.

**Where and cost**: your Google Cloud DevOps lab project, in Cloud Shell and the console. About 15 minutes. Log volume here stays far inside the Cloud Logging free allotment, and the BigQuery dataset will hold a few kilobytes, so the cost is close to zero. Check the current Cloud Logging and BigQuery pricing pages if you plan to keep the sink running for a long time.

**Before you start**: `hello-devops` runs in `us-central1`, and the canary lab left a `canary` tag on the failing v3 revision (it returns errors on about 20% of requests). Open Cloud Shell; `PROJECT_ID` and `REGION` come from your `~/.bashrc`.

## Send traffic, including errors

1. In Cloud Shell, get the main URL and the canary tag's URL:

   ```bash
   URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
   CANARY_URL=$(gcloud run services describe hello-devops --region us-central1 --format=json \
     | python3 -c "import json,sys; print([t['url'] for t in json.load(sys.stdin)['status']['traffic'] if t.get('tag')=='canary'][0])")
   echo $URL $CANARY_URL
   ```

   If the second command fails with an `IndexError`, the tag is gone. Re-create the failing revision with no traffic, then put the service template back to `v2` without the error rate:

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

2. Send 50 requests to each URL and count the status codes. The identity token works whether or not the service is public:

   ```bash
   TOKEN=$(gcloud auth print-identity-token)
   for i in $(seq 1 50); do
     curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $TOKEN" $URL
     curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $TOKEN" $CANARY_URL
   done | sort | uniq -c
   ```

   Expect mostly `200` and roughly ten `500` lines.

## Write and save a query for the 500s

3. In the console, open **Logging > Logs Explorer**. Set the time range to **Last 1 hour**.
4. Turn on **Show query** if the query editor is hidden, and paste:

   ```
   resource.type="cloud_run_revision"
   resource.labels.service_name="hello-devops"
   httpRequest.status=500
   ```

5. Click **Run query**. The histogram shows a few bars, and each result is a request log entry with status 500. In the **Log fields** pane, look at **Revision name**: all the errors come from the v3 revision.
6. Click **Save** (in the query editor's toolbar), set **Name** to `hello-500s`, and click **Save**. You will find it later under the **Saved** tab of the query library.

## Route Cloud Run logs to BigQuery

7. Create the dataset and the sink in Cloud Shell:

   ```bash
   bq --location=us-central1 mk --dataset $PROJECT_ID:ops_logs
   gcloud logging sinks create hello-logs-to-bq \
     bigquery.googleapis.com/projects/$PROJECT_ID/datasets/ops_logs \
     --log-filter='resource.type="cloud_run_revision"' --use-partitioned-tables
   gcloud logging sinks describe hello-logs-to-bq --format='value(writerIdentity)'
   ```

   The last command prints the writer identity, a service account that starts with `serviceAccount:`. Copy the part after the colon.

8. Grant it access to the dataset only. Open **BigQuery > Studio**, expand your project, click the `ops_logs` dataset, then **Sharing > Permissions > Add principal**. Paste the service account into **New principals**, choose the role **BigQuery Data Editor**, and click **Save**.

   CLI fallback (grants the role on the whole project, which is broader than you need): `gcloud projects add-iam-policy-binding $PROJECT_ID --member="$(gcloud logging sinks describe hello-logs-to-bq --format='value(writerIdentity)')" --role=roles/bigquery.dataEditor`

## Query the exported logs with SQL

9. Run the traffic loop from step 2 again. Only entries written after the sink exists are exported, and the first table can take a few minutes to appear.
10. Check for tables with `bq ls ops_logs`. You should see `run_googleapis_com_requests` (and probably `run_googleapis_com_stdout`).
11. Count errors per revision:

    ```bash
    bq query --use_legacy_sql=false "
    SELECT resource.labels.revision_name AS revision,
           COUNTIF(httpRequest.status >= 500) AS errors,
           COUNT(*) AS requests
    FROM \`$PROJECT_ID.ops_logs.run_googleapis_com_requests\`
    GROUP BY revision
    ORDER BY errors DESC"
    ```

    Expect one row per revision, with all the errors on the v3 revision. You can run the same SQL in **BigQuery > Studio**.

## Add a sampled exclusion to _Default

12. Open **Logging > Log Router**. On the `_Default` row, open the menu (three dots) and choose **Edit sink**.
13. Under **Choose logs to filter out of sink**, click **Add exclusion**. Set **Exclusion filter name** to `drop-most-hello-200s` and **Build an exclusion filter** to:

    ```
    resource.type="cloud_run_revision" AND resource.labels.service_name="hello-devops" AND httpRequest.status=200 AND sample(insertId, 0.9)
    ```

14. Click **Update sink**.

**The trade-off**: from now on, 90% of successful `hello-devops` request logs are not stored in the `_Default` bucket, so you pay to store fewer logs, but you can no longer find most individual successful requests in the Logs Explorer. Errors are untouched. Your BigQuery sink is a separate sink, so it still receives every request.

## Check your work

- Open the saved query `hello-500s` and run it: it returns the status 500 entries.
- `bq query --use_legacy_sql=false "SELECT COUNT(*) FROM \`$PROJECT_ID.ops_logs.run_googleapis_com_requests\`"` returns a number above zero.
- `gcloud logging sinks describe _Default` lists `drop-most-hello-200s` under `exclusions`.

## Clean up

Keep the sink, the `ops_logs` dataset and the exclusion for now: the course's last lab removes them. If you want to remove them earlier:

```bash
gcloud logging sinks delete hello-logs-to-bq
bq rm -r -f --dataset $PROJECT_ID:ops_logs
```

To remove the exclusion, open **Logging > Log Router**, edit the `_Default` sink, delete `drop-most-hello-200s` and click **Update sink**. Keep the `canary` tag: the next labs send errors through it.
