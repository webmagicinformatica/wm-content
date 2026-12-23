# Lab: Build and push a container image with Cloud Build

## Goal

Create the small web service `hello-devops` that the rest of the course deploys, build it with Cloud Build as the `ci-builder` service account, and push version `v1` to your Artifact Registry repository `devops-repo`.

## Where and cost

- **Where:** your lab project `devops-lab-<your initials>`, in Cloud Shell and the Google Cloud console.
- **Time:** about 15 minutes.
- **Cost:** very little. Cloud Build has a free allowance of build minutes on its default machine, and a small image costs very little to store in Artifact Registry. Automatic vulnerability scanning (the Container Scanning API you enabled in the first lab) is charged per scanned image. Check the current pricing pages for Cloud Build, Artifact Registry and Artifact Analysis.

## Before you start

- You finished the Terraform lab: `devops-repo` (Docker, `us-central1`) and the service account `ci-builder` exist.
- Open Cloud Shell and check your variables: `echo $PROJECT_ID $REGION` should print your project ID and `us-central1`. If not, run `source ~/.bashrc`.

## Write the app

1. Create the app folder and open it:

```bash
mkdir -p ~/devops-lab/app && cd ~/devops-lab/app
```

2. Create `main.py`. You can use the Cloud Shell Editor (**Open Editor**, then **File > New File**) or paste this into the terminal:

```bash
cat > main.py <<'PY'
import os
import random

from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    if random.random() < float(os.environ.get("ERROR_RATE", "0")):
        return "simulated failure\n", 500
    version = os.environ.get("APP_VERSION", "dev")
    greeting = os.environ.get("GREETING", "hello")
    return f"{greeting} from hello-devops {version}\n"
PY
```

The app reads three environment variables. `APP_VERSION` is the version it reports. `GREETING` and `ERROR_RATE` are not set yet: later labs use them to inject a secret and to simulate a bad release. With `ERROR_RATE` unset, the app never fails.

3. Create `requirements.txt`:

```bash
cat > requirements.txt <<'TXT'
Flask==3.1.*
gunicorn==23.*
TXT
```

4. Create the `Dockerfile`. Cloud Run tells the container which port to listen on in the `PORT` variable; `8080` is only a default for local runs.

```bash
cat > Dockerfile <<'DF'
FROM python:3.12-slim
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
ENV PORT=8080
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 main:app
DF
```

## Write the build config

5. Create `cloudbuild.yaml`:

```bash
cat > cloudbuild.yaml <<'YML'
steps:
  - id: build
    name: gcr.io/cloud-builders/docker
    args:
      - build
      - --build-arg
      - APP_VERSION=$_TAG
      - -t
      - us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:$_TAG
      - .
images:
  - us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:$_TAG
substitutions:
  _TAG: v1
options:
  logging: CLOUD_LOGGING_ONLY
YML
```

- `$PROJECT_ID` is a built-in substitution; `_TAG` is yours and defaults to `v1`.
- The build argument sets `APP_VERSION` from the tag, so the image tagged `v1` reports `v1`.
- `images` pushes the image after the step succeeds and records it in the build results.
- `logging: CLOUD_LOGGING_ONLY` is required when a build runs as a service account you choose.

## Give ci-builder what it needs

6. Let `ci-builder` push to `devops-repo` only, and write build logs:

```bash
SA=ci-builder@$PROJECT_ID.iam.gserviceaccount.com
gcloud artifacts repositories add-iam-policy-binding devops-repo \
  --location=us-central1 --member=serviceAccount:$SA --role=roles/artifactregistry.writer
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member=serviceAccount:$SA --role=roles/logging.logWriter --condition=None
```

Each command prints the updated policy. The Writer role is granted on the repository, not the project, so this account can push nowhere else.

UI alternative: **Artifact Registry > Repositories**, tick `devops-repo`, **Show info panel > Permissions > Add principal**, principal `ci-builder@...`, role **Artifact Registry Writer**. For logs: **IAM & Admin > IAM > Grant access**, role **Logs Writer**.

## Run the build

7. Submit the build from the app folder:

```bash
cd ~/devops-lab/app
gcloud builds submit --config cloudbuild.yaml \
  --service-account projects/$PROJECT_ID/serviceAccounts/ci-builder@$PROJECT_ID.iam.gserviceaccount.com \
  --substitutions _TAG=v1
```

You own the project, so you may act as `ci-builder`. The command uploads the folder, streams the Docker build output and ends with a table showing `STATUS` `SUCCESS` and the image name.

If the build fails with a message that the account lacks `storage.objects.get` on the `<project-id>_cloudbuild` bucket (where the uploaded source is staged), let `ci-builder` read that bucket and submit again:

```bash
gcloud storage buckets add-iam-policy-binding gs://${PROJECT_ID}_cloudbuild \
  --member=serviceAccount:ci-builder@$PROJECT_ID.iam.gserviceaccount.com \
  --role=roles/storage.objectViewer
```

## Read the build in the console

8. In the console, open **Cloud Build > History** (type "Cloud Build" in the search bar if it isn't in your menu). Pick region **global** if asked.
9. Click your build. The **Build summary** lists the `build` step with its duration, and the total build time is at the top.
10. Click the `build` step to read its log: the `pip install` lines and the Docker layers being built.
11. Open the **Execution details** tab and check that **Service account** is `ci-builder@...`.

## See the image and its digest

12. List the images in the repository:

```bash
gcloud artifacts docker images list us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo --include-tags
```

You see one row for `hello-devops` with a `DIGEST` starting `sha256:` and the tag `v1`. In the console: **Artifact Registry > Repositories > devops-repo > hello-devops**.

## Check your work

- `gcloud artifacts docker images list ...` shows `hello-devops` with tag `v1` and a digest in `devops-repo`.
- `gcloud builds list --limit=1 --format='value(status,serviceAccount)'` prints `SUCCESS` and the `ci-builder` account.

## Clean up

Nothing to delete. Keep the image and the app folder: the next labs test, deploy and change them. Old builds in the history cost nothing to keep. Every later build in the course uses the same `gcloud builds submit ... --service-account ...` command with a different `_TAG`.
