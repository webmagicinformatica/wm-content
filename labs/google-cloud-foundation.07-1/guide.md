# Lab: Build an image with Cloud Build and deploy it to Cloud Run with a canary rollout

**Goal**: build a container image with Cloud Build, store it in Artifact Registry, run it on Cloud Run, then release a second version safely: test it on its own URL, give it 10% of traffic, move everything to it, and roll back.

**Where and cost**: your lab project, in Cloud Shell and the Google Cloud console. About 30 minutes. Cloud Build, Artifact Registry and Cloud Run all have free tiers that cover this lab. An idle Cloud Run service with minimum instances at 0 costs nothing; the image storage is a few cents a month at most.

**Before you start**

- Continue in Cloud Shell with your lab project. Run `echo $PROJECT_ID $REGION` to check your variables.
- You need the service account `app-sa` from the IAM lab. The service will run as this identity.
- Enable the APIs:

  ```bash
  gcloud services enable artifactregistry.googleapis.com cloudbuild.googleapis.com run.googleapis.com
  ```

  It ends with `Operation ... finished successfully`.

## 1. Create the Artifact Registry repository

1. In the console, open **Artifact Registry > Repositories** and choose **Create repository** (the **+** button).
2. **Name**: `apps`. **Format**: Docker. **Mode**: Standard. **Location type**: Region. **Region**: `us-central1`. Choose **Create**.

The same in Cloud Shell:

```bash
gcloud artifacts repositories create apps --repository-format=docker \
  --location=us-central1 --description="Lab images"
```

It prints `Created repository [apps]`. Save the image path in a variable:

```bash
IMAGE=us-central1-docker.pkg.dev/$PROJECT_ID/apps/hello
```

## 2. Write the app and build version 1

1. Create the app. It uses only the Python standard library and listens on the port Cloud Run gives it in `PORT`:

   ```bash
   mkdir -p ~/hello && cd ~/hello
   cat > app.py <<'PY'
   import os
   from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

   MESSAGE = "Hello from Cloud Run, version 1"


   class Handler(BaseHTTPRequestHandler):
       def do_GET(self):
           body = (MESSAGE + "\n").encode()
           self.send_response(200)
           self.send_header("Content-Type", "text/plain")
           self.send_header("Content-Length", str(len(body)))
           self.end_headers()
           self.wfile.write(body)


   port = int(os.environ.get("PORT", "8080"))
   ThreadingHTTPServer(("", port), Handler).serve_forever()
   PY
   cat > Dockerfile <<'DOCKER'
   FROM python:3.12-slim
   WORKDIR /app
   COPY app.py .
   ENV PYTHONUNBUFFERED=1
   CMD ["python", "app.py"]
   DOCKER
   ```

2. Build and push it with Cloud Build. You don't need Docker in Cloud Shell; the build runs in Google Cloud:

   ```bash
   gcloud builds submit --tag $IMAGE:v1 .
   ```

   You see the upload of your source, then the build log streams. It ends with a table showing the build `ID`, the image `.../apps/hello:v1` and `STATUS` `SUCCESS`. In the console, **Artifact Registry > apps > hello** now lists the `v1` tag.

If the build fails with a permission error on the repository, the bucket or the logs, your project's build service account lacks a role. New projects build as the Compute Engine default service account; some organisations remove its automatic roles. Grant it the Cloud Build role, wait a minute, and run the build again:

```bash
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$PROJECT_NUMBER-compute@developer.gserviceaccount.com" \
  --role=roles/cloudbuild.builds.builder
```

The same fix applies to later labs that build from source.

## 3. Deploy to Cloud Run

```bash
gcloud run deploy hello --image=$IMAGE:v1 --region=$REGION \
  --service-account=app-sa@$PROJECT_ID.iam.gserviceaccount.com \
  --allow-unauthenticated
```

After about a minute it prints that revision `hello-00001-...` has been deployed and is serving 100 percent of traffic, followed by the **Service URL**. Save and test it:

```bash
URL=$(gcloud run services describe hello --region=$REGION --format='value(status.url)')
curl $URL
```

`curl` prints `Hello from Cloud Run, version 1`.

In the console the same deploy is **Cloud Run > Deploy container > Service**: **Container image URL** `.../apps/hello:v1`, **Service name** `hello`, **Region** `us-central1`, **Authentication** Allow public access (older consoles say "Allow unauthenticated invocations"), and under **Containers, Volumes, Networking, Security > Security**, **Service account** `app-sa`.

## 4. Release version 2 as a canary

1. Change the message and build `v2`:

   ```bash
   sed -i 's/version 1/version 2/' app.py
   gcloud builds submit --tag $IMAGE:v2 .
   ```

2. Deploy it with no traffic and a **tag**, which gives the new revision its own URL:

   ```bash
   gcloud run deploy hello --image=$IMAGE:v2 --region=$REGION --no-traffic --tag=v2
   ```

   The output says the revision is deployed but serving 0 percent of traffic, and that it can be reached directly at a URL starting `https://v2---hello-`. Copy that URL.
3. Test both URLs:

   ```bash
   curl https://v2---hello-REPLACE-uc.a.run.app   # paste your tag URL
   curl $URL
   ```

   The tag URL prints version 2; the main URL still prints version 1. Users see no change yet.
4. Send 10% of traffic to the tagged revision:

   ```bash
   gcloud run services update-traffic hello --region=$REGION --to-tags=v2=10
   for i in $(seq 1 30); do curl -s $URL; done | sort | uniq -c
   ```

   The traffic table shows 90% on the first revision and 10% on the `v2` revision. The loop counts the answers, for example `27` for version 1 and `3` for version 2; the exact split varies with so few requests.

In the console, open **Cloud Run > hello > Revisions** and choose **Manage traffic** to set the same percentages.

## 5. Move all traffic, then roll back

1. Send everything to the newest revision:

   ```bash
   gcloud run services update-traffic hello --region=$REGION --to-latest
   curl $URL
   ```

   Now every request prints version 2.
2. Something is wrong with version 2 (pretend), so roll back. Find the first revision's name and send it all traffic:

   ```bash
   gcloud run revisions list --service=hello --region=$REGION
   FIRST=$(gcloud run revisions list --service=hello --region=$REGION \
     --sort-by=metadata.creationTimestamp --format='value(metadata.name)' --limit=1)
   echo $FIRST
   gcloud run services update-traffic hello --region=$REGION --to-revisions=$FIRST=100
   curl $URL
   ```

   The list shows two revisions, `hello-00001-...` and `hello-00002-...`. After the update, 100% goes to `hello-00001-...` and `curl` prints version 1. Rolling back takes seconds because the old revision still exists; nothing is rebuilt.

## 6. Set scaling limits

```bash
gcloud run services update hello --region=$REGION --min=0 --max=3
gcloud run revisions list --service=hello --region=$REGION
gcloud run services describe hello --region=$REGION
```

`--min` and `--max` set service-level limits, shared by the revisions that receive traffic, without creating a new revision. Minimum 0 lets the service scale to zero when idle, so it costs nothing; maximum 3 caps the cost of a traffic spike. The revision list still shows two revisions, and `describe` shows the traffic, with 100% on the first revision and the `v2` tag still pointing to the second. (The per-revision flags `--min-instances` and `--max-instances` do the same for one revision, but they deploy a new revision.)

## Check your work

- The service URL returned version 1 or 2 according to the split you set.
- The `v2` tag URL always returns version 2.
- After the rollback, `describe` shows 100% of traffic on the first revision and `curl $URL` prints version 1.

## Clean up

Keep the `hello` service, the `apps` repository and both images: the GKE lab and the operations section use them, and they cost nothing while idle. Keep `~/hello` too. Keep the lab project for the next lab; the last lab deletes it.
