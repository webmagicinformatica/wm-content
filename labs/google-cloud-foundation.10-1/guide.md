# Lab: Store a secret, use it from Cloud Run, and review your security posture

**Goal**: keep an API key in Secret Manager, give one service account access to that secret only, use it from a Cloud Run service without ever printing it, rotate it to a new version, and read what Google Cloud's security tools say about your project.

**Where and cost**: your lab project, in Cloud Shell and the Google Cloud console. About 25 minutes. A secret with two versions, a few accesses and an idle Cloud Run service fit inside the free tiers. Security Command Center Standard tier and IAM recommendations are free.

**Before you start**

- Continue in Cloud Shell with your lab project. Run `echo $PROJECT_ID $REGION` to check your variables.
- You need the service account `app-sa` from the IAM lab. The `hello` service was deleted at the end of the operations lab, so this lab deploys its own small service.
- Enable the APIs:

  ```bash
  gcloud services enable secretmanager.googleapis.com run.googleapis.com \
    cloudbuild.googleapis.com artifactregistry.googleapis.com
  ```

## 1. Create the secret

The value is made up. Never put a real key in a lab, a script or a chat.

1. In the console, open **Security > Secret Manager** and choose **Create secret**.
2. **Name**: `api-key`. **Secret value**: `demo-key-0001`. Leave **Replication policy** as automatic and choose **Create secret**.

Or in Cloud Shell. `printf` avoids adding a newline to the value:

```bash
printf 'demo-key-0001' | gcloud secrets create api-key --data-file=-
gcloud secrets versions list api-key
```

The create prints `Created version [1] of the secret [api-key]`. The list shows version `1` with state `enabled`.

## 2. Give app-sa access to this secret only

1. In the console, open the `api-key` secret and the **Permissions** tab, and choose **Grant access**.
2. **New principals**: `app-sa@<your project ID>.iam.gserviceaccount.com`. **Role**: Secret Manager Secret Accessor. Choose **Save**.

Or:

```bash
SA=app-sa@$PROJECT_ID.iam.gserviceaccount.com
gcloud secrets add-iam-policy-binding api-key \
  --member="serviceAccount:$SA" --role=roles/secretmanager.secretAccessor
```

It prints the secret's policy with your binding. Granting the role on the secret, not the project, means `app-sa` can read `api-key` and no other secret.

## 3. Deploy a service that uses the secret

1. Write a tiny app that reports the length of `API_KEY`, never its value:

   ```bash
   mkdir -p ~/secret-demo && cd ~/secret-demo
   cat > app.py <<'PY'
   import os
   from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


   class Handler(BaseHTTPRequestHandler):
       def do_GET(self):
           key = os.environ.get("API_KEY", "")
           body = f"The secret is {len(key)} characters long.\n".encode()
           self.send_response(200)
           self.send_header("Content-Type", "text/plain")
           self.send_header("Content-Length", str(len(body)))
           self.end_headers()
           self.wfile.write(body)


   ThreadingHTTPServer(("", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
   PY
   cat > Dockerfile <<'DOCKER'
   FROM python:3.12-slim
   WORKDIR /app
   COPY app.py .
   CMD ["python", "app.py"]
   DOCKER
   ```

2. Deploy from source, mapping version 1 of the secret to the variable `API_KEY`:

   ```bash
   gcloud run deploy secret-demo --source=. --region=$REGION \
     --service-account=$SA --allow-unauthenticated \
     --set-secrets=API_KEY=api-key:1
   ```

   `--source` builds the image with Cloud Build. The first time, gcloud asks to create an Artifact Registry repository named `cloud-run-source-deploy` in `us-central1` to store it; answer `Y`. After a few minutes it prints the **Service URL**.
3. Test it:

   ```bash
   URL=$(gcloud run services describe secret-demo --region=$REGION --format='value(status.url)')
   curl $URL
   ```

   It prints `The secret is 13 characters long.` The service read the secret as `app-sa`; the value never appeared in your code, image or deploy command.

In the console, **Cloud Run > secret-demo > Revisions** shows the secret under the revision's **Variables & Secrets**.

## 4. Rotate to a new version

1. Add version 2:

   ```bash
   printf 'demo-key-0002-rotated' | gcloud secrets versions add api-key --data-file=-
   ```

   It prints `Created version [2] of the secret [api-key]`.
2. Redeploy, this time pointing at `latest`, so future versions are picked up at each new revision:

   ```bash
   gcloud run services update secret-demo --region=$REGION \
     --update-secrets=API_KEY=api-key:latest
   curl $URL
   ```

   A new revision is deployed, and `curl` prints `The secret is 21 characters long.` That's version 2. A secret in an environment variable is read when an instance starts, which is why you need a new revision.
3. Disable the old version so nothing can use it any more:

   ```bash
   gcloud secrets versions disable 1 --secret=api-key
   gcloud secrets versions list api-key
   ```

   The list shows version `2` `enabled` and version `1` `disabled`. In the console, the secret's **Versions** tab shows the same, and offers **Disable** and **Enable** on each version. Disabling, rather than destroying, lets you switch back if something still needed the old key.

## 5. Review your security posture

1. Open **Security > Security Command Center**. If it isn't set up, the page offers to activate it; for a project without an organization, choose the **Standard** tier (free) if it's offered at project level. Activation can take some time before findings appear.
2. Open **Findings**. Choose one, for example a public IP address or a missing setting, and read its **Description**, **Severity** and suggested **Next steps**. If the list is empty, that's a good sign; read the categories it checks under **Vulnerabilities** instead. If Security Command Center isn't available for your account, skip this step.
3. Open **IAM & Admin > IAM**. The **Security insights** column flags principals with excess permissions; click one to see the IAM recommender's suggestion. Search the console for **Recommendation Hub** to see all recommendations for the project in one place.
4. From Cloud Shell, the same IAM recommendations:

   ```bash
   gcloud services enable recommender.googleapis.com
   gcloud recommender recommendations list --project=$PROJECT_ID \
     --location=global --recommender=google.iam.policy.Recommender
   ```

   A young project may print `Listed 0 items.`: the IAM recommender needs enough history of how permissions are used before it suggests changes.

## Check your work

- `curl $URL` returns the length of the secret from version 2 (21 characters).
- `gcloud secrets versions list api-key` shows version 1 as `disabled`.
- You have read at least one finding in Security Command Center or one IAM recommendation, or seen that none exist yet.

## Clean up

Delete the Cloud Run service, then the secret, which deletes all its versions:

```bash
gcloud run services delete secret-demo --region=$REGION --quiet
gcloud secrets delete api-key --quiet
cd ~ && rm -rf ~/secret-demo
```

Each command prints a `Deleted` line. The `cloud-run-source-deploy` repository and `app-sa` are removed in the last lab, which deletes the whole project.
