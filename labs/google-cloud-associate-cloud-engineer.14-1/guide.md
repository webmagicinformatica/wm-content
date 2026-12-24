# Lab: Install the Ops Agent, turn on Data Access logs and route logs to BigQuery

**Goal:** collect logs from a VM with the Ops Agent, record data reads with Data Access audit logs, write Logs Explorer queries, and route logs to BigQuery and a Observability Analytics bucket.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 30 minutes. An `e2-small` VM and small amounts of logs cost a few cents; Data Access logs can grow large, so you turn them off again at the end.

**Before you start:** use the project, region and zone from the first lab. Choose a globally unique bucket name such as `PROJECT_ID-ace-logs-test` for `BUCKET`.

## Install the Ops Agent

1. Create a VM:

   ```bash
   gcloud compute instances create ace-log-vm --zone=us-central1-a \
     --machine-type=e2-small --image-family=debian-12 --image-project=debian-cloud
   ```

2. Install the agent with its install script over SSH:

   ```bash
   gcloud compute ssh ace-log-vm --zone=us-central1-a --command='
     curl -sSO https://dl.google.com/cloudagents/add-google-cloud-ops-agent-repo.sh &&
     sudo bash add-google-cloud-ops-agent-repo.sh --also-install &&
     sudo systemctl status google-cloud-ops-agent --no-pager'
   ```

   The status shows `active (exited)` for the main unit, which starts the agent's sub-services. In the console, **Compute Engine > VM instances > ace-log-vm > Observability** starts showing memory metrics after a few minutes. You can also install the agent on many VMs at once with an agent policy.

## Turn on Data Access logs

3. In the console, go to **IAM & Admin > Audit Logs**. Filter for **Google Cloud Storage**, tick it, and in the side panel tick **Data Read** and **Data Write**. Select **Save**.
4. Create a bucket with one object and read it:

   ```bash
   gcloud storage buckets create gs://BUCKET --location=us-central1
   echo "log test" > test.txt
   gcloud storage cp test.txt gs://BUCKET/
   gcloud storage cat gs://BUCKET/test.txt
   ```

5. In **Logging > Logs Explorer**, run:

   ```
   logName:"cloudaudit.googleapis.com%2Fdata_access"
   protoPayload.methodName="storage.objects.get"
   ```

   After a minute, an entry appears with your account in `protoPayload.authenticationInfo.principalEmail`.

## Query the VM's logs

6. Write a query for warnings and worse from the VM:

   ```
   resource.type="gce_instance"
   resource.labels.instance_id="INSTANCE_ID"
   severity>=WARNING
   ```

   Get the ID with `gcloud compute instances describe ace-log-vm --zone=us-central1-a --format="value(id)"`. If nothing matches, lower the filter to `severity>=INFO`.
7. Expand one entry. Note the `resource` with its labels, the `logName` (for example `syslog`), and the `textPayload` or `jsonPayload` with the message.

## Route logs to BigQuery

8. Create a dataset and a sink:

   ```bash
   bq --location=US mk --dataset ace_logs
   gcloud logging sinks create ace-vm-sink \
     bigquery.googleapis.com/projects/PROJECT_ID/datasets/ace_logs \
     --log-filter='resource.type="gce_instance"'
   ```

   The output names the sink's writer identity, a service account.
9. Grant it access to the dataset:

   ```bash
   WRITER=$(gcloud logging sinks describe ace-vm-sink --format="value(writerIdentity)")
   gcloud projects add-iam-policy-binding PROJECT_ID \
     --member="$WRITER" --role=roles/bigquery.dataEditor
   ```

   For a tighter grant, share only the dataset with that identity in the BigQuery console. New VM log entries appear as tables in `ace_logs` within a few minutes (`bq ls ace_logs`).

## Query logs with Observability Analytics

10. Create a log bucket with Observability Analytics and route VM logs to it too:

    ```bash
    gcloud logging buckets create ace-analytics --location=global \
      --enable-analytics --retention-days=30
    gcloud logging sinks create ace-analytics-sink \
      logging.googleapis.com/projects/PROJECT_ID/locations/global/buckets/ace-analytics \
      --log-filter='resource.type="gce_instance"'
    ```

11. Open **Observability Analytics** (formerly Log Analytics; search for it in the console), choose the `ace-analytics` view, and run:

    ```sql
    SELECT log_name, COUNT(*) AS entries
    FROM `PROJECT_ID.global.ace-analytics._AllLogs`
    GROUP BY log_name
    ```

    Results appear once new entries have arrived in the bucket.

## Check your work

- The Ops Agent is active on `ace-log-vm`.
- A Data Access entry for `storage.objects.get` is visible.
- VM log entries appear in the `ace_logs` dataset.

## Clean up

```bash
gcloud logging sinks delete ace-vm-sink --quiet
gcloud logging sinks delete ace-analytics-sink --quiet
gcloud logging buckets delete ace-analytics --location=global --quiet
bq rm -r -f ace_logs
gcloud compute instances delete ace-log-vm --zone=us-central1-a --quiet
gcloud storage rm -r gs://BUCKET
gcloud projects remove-iam-policy-binding PROJECT_ID --member="$WRITER" --role=roles/bigquery.dataEditor
```

Then turn the Cloud Storage **Data Read** and **Data Write** logs off again in **IAM & Admin > Audit Logs**. A deleted log bucket stays in a pending state for 7 days before it is removed.
