# Lab: Deploy two Cloud Run revisions, split traffic and react to a Cloud Storage event

**Goal:** release a new Cloud Run revision safely with a tag and a traffic split, set autoscaling limits, and run a function when a file lands in a bucket.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 30 minutes. Cloud Run and Cloud Run functions have a free tier that covers this lab; the bucket holds one small file.

**Before you start:** use the project and region from the first lab (`us-central1`). Replace `PROJECT_ID` and `BUCKET` with your values; bucket names must be globally unique, for example `PROJECT_ID-ace-events`.

## Deploy the first revision

1. Enable the APIs and deploy the sample container:

   ```bash
   gcloud services enable run.googleapis.com cloudfunctions.googleapis.com \
     eventarc.googleapis.com cloudbuild.googleapis.com
   gcloud run deploy ace-hello --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=us-central1 --allow-unauthenticated
   ```

   The command prints a **Service URL**. Open it to see the hello page.

## Deploy a second revision without traffic

2. Deploy a new revision with a changed environment variable, no traffic and a tag:

   ```bash
   gcloud run deploy ace-hello --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=us-central1 --set-env-vars=COLOR=green --no-traffic --tag=green
   ```

   The output shows a URL starting with `https://green---`. Open it: it reaches only the new revision.
3. List the revisions and note their names:

   ```bash
   gcloud run revisions list --service=ace-hello --region=us-central1
   ```

## Split traffic, then move it all

4. Send 10% to the new revision:

   ```bash
   gcloud run services update-traffic ace-hello --region=us-central1 \
     --to-revisions=OLD_REVISION=90,NEW_REVISION=10
   ```

   In the console, **Cloud Run > ace-hello > Revisions** shows the 90/10 split.
5. Move all traffic to the new revision:

   ```bash
   gcloud run services update-traffic ace-hello --region=us-central1 --to-latest
   ```

## Set autoscaling limits

6. Set the limits and read them back:

   ```bash
   gcloud run services update ace-hello --region=us-central1 \
     --min-instances=0 --max-instances=3 --concurrency=50
   gcloud run services describe ace-hello --region=us-central1 \
     --format="yaml(spec.template.metadata.annotations,spec.template.spec.containerConcurrency)"
   ```

   The annotations include `autoscaling.knative.dev/maxScale: '3'`, and concurrency is `50`.

## React to a Cloud Storage event

7. Create a bucket and give the Cloud Storage service agent permission to publish events:

   ```bash
   gcloud storage buckets create gs://BUCKET --location=us-central1
   SA=$(gcloud storage service-agent --project=PROJECT_ID)
   gcloud projects add-iam-policy-binding PROJECT_ID \
     --member="serviceAccount:$SA" --role=roles/pubsub.publisher
   PN=$(gcloud projects describe PROJECT_ID --format="value(projectNumber)")
   gcloud projects add-iam-policy-binding PROJECT_ID \
     --member="serviceAccount:$PN-compute@developer.gserviceaccount.com" \
     --role=roles/eventarc.eventReceiver
   gcloud projects add-iam-policy-binding PROJECT_ID \
     --member="serviceAccount:$PN-compute@developer.gserviceaccount.com" \
     --role=roles/run.invoker
   ```

   The trigger runs as the Compute Engine default service account, which needs to receive events and invoke the function.

8. Write a small Python function:

   ```bash
   mkdir fn && cd fn
   cat > main.py <<'PY'
   import functions_framework

   @functions_framework.cloud_event
   def on_upload(event):
       print(f"New object: {event.data['name']}")
   PY
   echo "functions-framework==3.*" > requirements.txt
   ```

9. Deploy it with a Cloud Storage trigger:

   ```bash
   gcloud functions deploy ace-on-upload --gen2 --runtime=python312 \
     --region=us-central1 --source=. --entry-point=on_upload \
     --trigger-event-filters="type=google.cloud.storage.object.v1.finalized" \
     --trigger-event-filters="bucket=BUCKET"
   cd ..
   ```

   The first deployment can take a few minutes, and the trigger may need a few more minutes before events arrive. If it reports a permission error on the Eventarc service agent, wait a minute and run it again. If the build fails on permissions, grant `roles/cloudbuild.builds.builder` to `PROJECT_NUMBER-compute@developer.gserviceaccount.com`: in newer organizations that account no longer gets the Editor role automatically.
10. Upload a file and find the log line:

    ```bash
    echo "test" > hello.txt
    gcloud storage cp hello.txt gs://BUCKET/
    ```

    In **Logging > Logs Explorer**, run the query `textPayload:"New object: hello.txt"`. One entry appears.

## Check your work

- `ace-hello` serves 100% of traffic from the new revision.
- The function's log shows `New object: hello.txt`.

## Clean up

```bash
gcloud run services delete ace-hello --region=us-central1 --quiet
gcloud functions delete ace-on-upload --region=us-central1 --quiet
gcloud storage rm -r gs://BUCKET
gcloud artifacts repositories delete gcf-artifacts --location=us-central1 --quiet
gcloud storage buckets list --format="value(name)" --filter="name~gcf-v2"
```

The function deploy also created build buckets named `gcf-v2-sources-...` and `gcf-v2-uploads-...`; delete each one the last command lists with `gcloud storage rm -r gs://NAME`.

Deleting the function also deletes its Eventarc trigger. Check **Eventarc > Triggers** and delete any trigger that remains.
