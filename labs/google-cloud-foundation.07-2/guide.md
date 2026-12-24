# Lab: Trigger a Cloud Run function when a file lands in Cloud Storage

**Goal**: deploy a small Python function that runs every time a file is uploaded to a bucket, using an Eventarc trigger and its own service account, and read what it logged.

**Where and cost**: your lab project, in Cloud Shell and the Google Cloud console. About 30 minutes. A few function runs, one bucket and a small build fit inside the free tiers of Cloud Run functions, Cloud Build, Eventarc and Cloud Storage.

**Before you start**

- Continue in Cloud Shell with your lab project. Run `echo $PROJECT_ID $REGION` to check your variables.
- Cloud Run functions (formerly Cloud Functions) are functions that run on Cloud Run. Eventarc delivers the Cloud Storage event to them through Pub/Sub.

## 1. Enable the APIs and let Cloud Storage publish events

1. Enable the APIs:

   ```bash
   gcloud services enable eventarc.googleapis.com run.googleapis.com \
     cloudbuild.googleapis.com artifactregistry.googleapis.com \
     cloudfunctions.googleapis.com pubsub.googleapis.com
   ```

   It ends with `Operation ... finished successfully`.
2. Cloud Storage sends its events through Pub/Sub, so its **service agent** (a Google-managed account for your project) needs the Pub/Sub Publisher role:

   ```bash
   GCS_SA=$(gcloud storage service-agent)
   echo $GCS_SA
   gcloud projects add-iam-policy-binding $PROJECT_ID \
     --member="serviceAccount:$GCS_SA" --role=roles/pubsub.publisher
   ```

   `echo` prints an address ending in `@gs-project-accounts.iam.gserviceaccount.com`, and the binding prints the updated project policy.

## 2. Create the uploads bucket

1. In the console, open **Cloud Storage > Buckets > Create**.
2. **Name**: your project ID followed by `-uploads`, for example `gcf-lab-ab-uploads`. **Location type**: Region, `us-central1`. Keep **Uniform** access control and public access prevention on. Choose **Create**.

Or in Cloud Shell:

```bash
gcloud storage buckets create gs://$PROJECT_ID-uploads --location=us-central1 \
  --uniform-bucket-level-access
```

The bucket must be in the same region as the trigger, which is why both use `us-central1`.

## 3. Write the function

```bash
mkdir -p ~/upload-logger && cd ~/upload-logger
cat > main.py <<'PY'
import functions_framework


@functions_framework.cloud_event
def log_upload(cloud_event):
    data = cloud_event.data
    print(f"New file: bucket={data['bucket']} name={data['name']} size={data.get('size')}")
PY
echo "functions-framework==3.*" > requirements.txt
```

The function receives a **CloudEvent**, a standard envelope for events. For a Cloud Storage event, `data` holds the object's details, including `bucket` and `name`. Anything the function prints goes to Cloud Logging.

## 4. Create the service account and deploy

1. Create `events-sa` for the function and its trigger, and give it the roles it needs: Eventarc Event Receiver, to receive events, and Cloud Run Invoker, so the trigger can call the function:

   ```bash
   gcloud iam service-accounts create events-sa --display-name="Eventarc lab"
   EVENTS_SA=events-sa@$PROJECT_ID.iam.gserviceaccount.com
   gcloud projects add-iam-policy-binding $PROJECT_ID \
     --member="serviceAccount:$EVENTS_SA" --role=roles/eventarc.eventReceiver
   gcloud projects add-iam-policy-binding $PROJECT_ID \
     --member="serviceAccount:$EVENTS_SA" --role=roles/run.invoker
   ```

   Each binding prints the updated policy. Wait about a minute for new roles to take effect.
2. Deploy the function with a Cloud Storage trigger for new objects:

   ```bash
   gcloud functions deploy upload-logger --gen2 --region=us-central1 \
     --runtime=python312 --source=. --entry-point=log_upload \
     --trigger-event-filters="type=google.cloud.storage.object.v1.finalized" \
     --trigger-event-filters="bucket=$PROJECT_ID-uploads" \
     --trigger-location=us-central1 \
     --service-account=$EVENTS_SA --trigger-service-account=$EVENTS_SA
   ```

   The first deploy takes a few minutes: Cloud Build packages your code into a container image. It ends by printing the function's details, including `state: ACTIVE` and an `eventTrigger` section with the event type and your bucket. The event `object.v1.finalized` fires when an object is created or overwritten.

In the console, the function appears under **Cloud Run > Services** as `upload-logger`. Open it and look at the **Triggers** tab, which shows the Eventarc trigger and the bucket. The trigger is also listed under **Eventarc > Triggers**.

If the deploy fails with a message about the trigger or a missing role, wait a minute and run the same command again; new roles and service agents can take a little while to be ready.

## 5. Upload files and read the logs

1. Upload two files:

   ```bash
   echo "first test" > first.txt
   echo "second test" > second.txt
   gcloud storage cp first.txt second.txt gs://$PROJECT_ID-uploads/
   ```

   Each file prints a `Copying` line.
2. Wait about 30 seconds, then read the function's logs:

   ```bash
   gcloud functions logs read upload-logger --region=us-central1 --limit=10
   ```

   Among the lines you see two entries like `New file: bucket=gcf-lab-ab-uploads name=first.txt size=11`, one for each file. If they aren't there yet, wait a little and run it again.
3. In the console, open **Logging > Logs Explorer**, and in the query box enter:

   ```
   resource.type="cloud_run_revision"
   resource.labels.service_name="upload-logger"
   textPayload:"New file"
   ```

   Choose **Run query**. You see the same two entries, with their time and the revision that handled them.

## Check your work

- The function's logs show one `New file` entry for each uploaded file, naming the bucket and the object.

## Clean up

Delete the function, which also deletes its Eventarc trigger, then check the trigger is gone:

```bash
gcloud functions delete upload-logger --region=us-central1 --quiet
gcloud eventarc triggers list --location=us-central1
```

The list prints nothing (or `Listed 0 items`). If a trigger is still listed, delete it with `gcloud eventarc triggers delete NAME --location=us-central1`.

Delete the bucket, the service account and the local files:

```bash
gcloud storage rm --recursive gs://$PROJECT_ID-uploads
gcloud iam service-accounts delete events-sa@$PROJECT_ID.iam.gserviceaccount.com --quiet
cd ~ && rm -rf ~/upload-logger
```

The deploy also stored the function's image in an Artifact Registry repository named `gcf-artifacts`; it costs very little and is removed with the project. Keep `app-sa`, the `hello` service and the `apps` repository. Keep the lab project for the next lab; the last lab deletes it.
