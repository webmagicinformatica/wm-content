# Lab: Keep credentials in Secret Manager and give one workload access to one secret

**Goal:** design credential handling the way the exam expects: no passwords in code, images or plain environment variables. You store a fake API key in Secret Manager, give a dedicated service account access to that one secret only, run a Cloud Run job that reads it, then rotate the secret and pin a version.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 25 minutes. Secret Manager's free tier covers a few active secret versions and thousands of access operations a month, and Cloud Run's free tier covers the short job runs. This lab normally costs nothing.

**Before you start:** watch the lesson "Secret Manager, Parameter Manager and Certificate Manager". Continue in the project from the first lab, with the Cloud Run API enabled. The value you store is made up: never paste a real credential into a lab.

## Step 1: Create the secret

1. Enable the API and set variables:

   ```bash
   gcloud services enable secretmanager.googleapis.com
   export PROJECT_ID=$(gcloud config get-value project)
   export REGION=us-central1
   ```

2. Create a secret with automatic replication and a first version. The value comes from standard input, so it never appears in a file or your shell history:

   ```bash
   printf 'fake-key-version-one' | gcloud secrets create partner-api-key \
     --replication-policy=automatic --data-file=-
   gcloud secrets versions list partner-api-key
   ```

   The list shows version `1` with state `enabled`.

   **UI alternative:** **Security > Secret Manager > Create secret**, name `partner-api-key`, paste the value and select **Create secret**.

## Step 2: Create an identity for the workload

1. Create a service account for the job, with no roles at all:

   ```bash
   gcloud iam service-accounts create report-job --display-name="Nightly report job"
   export JOB_SA=report-job@${PROJECT_ID}.iam.gserviceaccount.com
   ```

2. Grant it **Secret Manager Secret Accessor** on this one secret, not on the project:

   ```bash
   gcloud secrets add-iam-policy-binding partner-api-key \
     --member="serviceAccount:${JOB_SA}" --role=roles/secretmanager.secretAccessor
   ```

   The output shows the secret's policy with one binding. Granting on the secret, not the project, means a compromise of this job exposes one credential, not all of them.

## Step 3: Run a job that reads the secret

The job prints only the length of the key, never the key itself. Logging secrets is a common leak.

1. Create the job. `--set-secrets` maps the secret to an environment variable:

   ```bash
   gcloud run jobs create report-job --region=$REGION \
     --image=busybox:1.36 \
     --service-account=$JOB_SA \
     --set-secrets=PARTNER_API_KEY=partner-api-key:latest \
     --command=sh \
     --args=-c,'echo "Key loaded: ${#PARTNER_API_KEY} characters"' \
     --max-retries=0
   ```

   The command prints `Job [report-job] has successfully been created.`

2. Run it and wait for it to finish:

   ```bash
   gcloud run jobs execute report-job --region=$REGION --wait
   ```

   It ends with `Execution [report-job-xxxxx] has successfully completed.`

3. Read the job's log:

   ```bash
   sleep 30
   gcloud logging read 'resource.type="cloud_run_job" AND resource.labels.job_name="report-job" AND logName:"run.googleapis.com%2Fstdout"' \
     --limit=5 --format="value(textPayload)"
   ```

   You see `Key loaded: 20 characters`, the length of `fake-key-version-one`.

## Step 4: Rotate the secret

1. Add a new version, as you would after the partner issues a new key:

   ```bash
   printf 'fake-key-version-two-longer' | gcloud secrets versions add partner-api-key --data-file=-
   gcloud run jobs execute report-job --region=$REGION --wait
   sleep 30
   gcloud logging read 'resource.type="cloud_run_job" AND resource.labels.job_name="report-job" AND logName:"run.googleapis.com%2Fstdout"' \
     --limit=2 --format="value(textPayload)"
   ```

   The newest line says `Key loaded: 27 characters`. The job reads `latest` each time it starts, so rotation needed no redeploy.

2. Disable the old version, so nothing can use the leaked or retired key:

   ```bash
   gcloud secrets versions disable 1 --secret=partner-api-key
   gcloud secrets versions list partner-api-key
   ```

   Version `2` is `enabled` and version `1` is `disabled`. Disabling is reversible; destroying is not, so teams usually disable first and destroy later.

## Step 5: Pin a version and see least privilege work

1. Pin the job to version 1, the disabled one, and run it:

   ```bash
   gcloud run jobs update report-job --region=$REGION \
     --update-secrets=PARTNER_API_KEY=partner-api-key:1
   gcloud run jobs execute report-job --region=$REGION --wait
   ```

   The execution fails, and the error in the console or the log says the secret version is disabled. Pinning gives you control over when a workload moves to a new key, but a pinned workload breaks if you disable its version. Set it back to `latest`:

   ```bash
   gcloud run jobs update report-job --region=$REGION \
     --update-secrets=PARTNER_API_KEY=partner-api-key:latest
   ```

2. Check that your own user can read the secret only because you are an Owner, and that the job's identity has no other access:

   ```bash
   gcloud projects get-iam-policy $PROJECT_ID \
     --flatten="bindings[].members" --filter="bindings.members:${JOB_SA}" \
     --format="value(bindings.role)"
   ```

   The output is empty: the service account has no project-level roles. Its only permission is on the secret.

## Check your work

- `partner-api-key` has version 1 `disabled` and version 2 `enabled`.
- The job log shows `Key loaded: 20 characters`, then `Key loaded: 27 characters`.
- The job pinned to version 1 failed; it is back on `latest`.
- `report-job@` has no project-level roles.

## Clean up

```bash
gcloud run jobs delete report-job --region=$REGION --quiet
gcloud secrets delete partner-api-key --quiet
gcloud iam service-accounts delete $JOB_SA --quiet
```

## Troubleshooting

- **The execution fails with `Permission denied on secret`.** The binding in step 2 is missing or went to another account. Check it with `gcloud secrets get-iam-policy partner-api-key`.
- **The log query returns nothing.** Logs take up to a minute to arrive. Wait and run it again, or open the execution in **Cloud Run > Jobs > report-job > Logs**.
- **The `--args` value is split wrongly.** `--args` splits on commas. The message in step 3 has none; if you change it, avoid commas or use `^;^` as described in `gcloud topic escaping`.
- **`Image 'busybox:1.36' not found`.** Cloud Run pulls public images from Docker Hub. If your organization blocks Docker Hub, use `us-docker.pkg.dev/cloudrun/container/job` and skip reading the key; the access check still happens when the job starts.
