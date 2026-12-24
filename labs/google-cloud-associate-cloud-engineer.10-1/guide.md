# Lab: Secure a bucket, add lifecycle rules and load a CSV into BigQuery

**Goal:** create a private bucket with versioning and lifecycle rules, share one object with a signed URL, and load a CSV file into BigQuery.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 25 minutes. A few kilobytes of storage, a free batch load and a tiny query cost practically nothing.

**Before you start:** use the project and region from the first lab. Choose a globally unique bucket name, for example `PROJECT_ID-ace-data`, and use it wherever you see `BUCKET`.

## Create a protected bucket

1. Create the bucket:

   ```bash
   gcloud storage buckets create gs://BUCKET --location=us-central1 \
     --uniform-bucket-level-access --public-access-prevention
   ```

   In the console, **Cloud Storage > Buckets > BUCKET > Configuration** shows **Access control: Uniform** and **Public access: Not public**.

## Versioning

2. Turn on versioning, then upload the same file name twice with different content:

   ```bash
   gcloud storage buckets update gs://BUCKET --versioning
   printf "city,visitors\nPune,120\nLagos,95\n" > sample.csv
   gcloud storage cp sample.csv gs://BUCKET/sample.csv
   printf "city,visitors\nPune,120\nLagos,95\nLima,80\n" > sample.csv
   gcloud storage cp sample.csv gs://BUCKET/sample.csv
   gcloud storage ls -a gs://BUCKET/sample.csv
   ```

   The list shows two entries, each ending in `#` and a generation number.

## Lifecycle rules

3. Write the rules and apply them:

   ```bash
   cat > lifecycle.json <<'JSON'
   {"rule": [
     {"action": {"type": "SetStorageClass", "storageClass": "NEARLINE"},
      "condition": {"age": 30, "matchesStorageClass": ["STANDARD"]}},
     {"action": {"type": "Delete"},
      "condition": {"isLive": false, "daysSinceNoncurrentTime": 7}}
   ]}
   JSON
   gcloud storage buckets update gs://BUCKET --lifecycle-file=lifecycle.json
   gcloud storage buckets describe gs://BUCKET --format="yaml(lifecycle_config)"
   ```

   The output lists both rules. You can also see them on the bucket's **Lifecycle** tab.

## Share one object with a signed URL

4. Signing needs a service account key or impersonation. Use impersonation with the Compute Engine default service account, which exists in your project:

   ```bash
   SA=$(gcloud iam service-accounts list --filter="email~compute@" --format="value(email)")
   gcloud iam service-accounts add-iam-policy-binding $SA \
     --member="user:$(gcloud config get-value account)" \
     --role=roles/iam.serviceAccountTokenCreator
   gcloud storage buckets add-iam-policy-binding gs://BUCKET \
     --member="serviceAccount:$SA" --role=roles/storage.objectViewer
   gcloud storage sign-url gs://BUCKET/sample.csv --duration=10m \
     --impersonate-service-account=$SA
   ```

   The role grant can take a minute to apply. Open the `signed_url` value in a browser: the file downloads without signing in. After 10 minutes, the URL stops working.

## Load into BigQuery

5. Create a dataset and load the CSV:

   ```bash
   bq --location=us-central1 mk --dataset ace_lab
   bq load --autodetect --source_format=CSV ace_lab.sample gs://BUCKET/sample.csv
   bq query --use_legacy_sql=false "SELECT COUNT(*) AS row_count FROM ace_lab.sample"
   ```

   The query returns `3`.
6. Inspect the load job:

   ```bash
   bq ls -j -n 5
   bq show -j JOB_ID
   ```

   Use the ID of the `load` job from the list. Its state is `SUCCESS`, with the output row count.

## Check your work

- `gcloud storage ls -a` shows two generations of `sample.csv`.
- The bucket's lifecycle configuration has both rules.
- The signed URL downloaded the file, and the table returned its row count.

## Clean up

```bash
gcloud storage rm -r gs://BUCKET
bq rm -r -f ace_lab
gcloud iam service-accounts remove-iam-policy-binding $SA \
  --member="user:$(gcloud config get-value account)" \
  --role=roles/iam.serviceAccountTokenCreator
```

`gcloud storage rm -r` deletes every version of each object and then the bucket.
