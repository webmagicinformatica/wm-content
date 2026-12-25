# Lab: A Cloud Build pipeline that tests, builds and stores an image, and stops on a failing test

**Goal:** define the CI part of a software delivery process. You write a small app with a unit test, a Cloud Build configuration that runs the tests before it builds a container image, and push the image to Artifact Registry. Then you break the test and see the pipeline stop before anything is published.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 30 minutes. Cloud Build includes 2,500 free build-minutes a month on its default machine, and this lab uses under 10. Artifact Registry includes 0.5 GB of free storage; the image here is about 50 MB. Delete the repository at the end.

**Before you start:** watch the lessons "CI/CD architecture on Google Cloud: Cloud Build, Cloud Deploy, Artifact Registry and third-party tools" and "Testing in the pipeline: unit, integration and quality gates". Continue in the project from the first lab. Your user account is an Owner of the project.

## Step 1: Create the repository and a build identity

1. Enable the APIs and set variables:

   ```bash
   gcloud services enable cloudbuild.googleapis.com artifactregistry.googleapis.com
   export PROJECT_ID=$(gcloud config get-value project)
   export REGION=us-central1
   ```

2. Create a Docker repository in Artifact Registry:

   ```bash
   gcloud artifacts repositories create apps --repository-format=docker \
     --location=$REGION --description="Lab images"
   ```

3. Create a service account for builds with only the roles it needs: write images, write logs, read the uploaded source:

   ```bash
   gcloud iam service-accounts create ci-builder --display-name="CI builds"
   export CI_SA=ci-builder@${PROJECT_ID}.iam.gserviceaccount.com
   for ROLE in roles/artifactregistry.writer roles/logging.logWriter roles/storage.objectViewer; do
     gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:${CI_SA}" \
       --role=$ROLE --condition=None --quiet > /dev/null && echo "Granted $ROLE"
   done
   ```

   You see three `Granted` lines.

## Step 2: Write the app, its test and its Dockerfile

```bash
mkdir -p ~/ci-lab && cd ~/ci-lab
cat > app.py <<'EOF'
def price_with_tax(price, rate=0.2):
    """Return the price including tax, rounded to cents."""
    return round(price * (1 + rate), 2)

if __name__ == "__main__":
    print(price_with_tax(10))
EOF
cat > test_app.py <<'EOF'
from app import price_with_tax

def test_default_rate():
    assert price_with_tax(10) == 12.0

def test_zero_rate():
    assert price_with_tax(10, rate=0) == 10.0
EOF
cat > Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY app.py .
CMD ["python", "app.py"]
EOF
python3 -m pytest -q 2>/dev/null || echo "pytest isn't installed locally; the pipeline will run it"
```

If `pytest` is installed in Cloud Shell, you see `2 passed`. Either way, the pipeline runs the tests itself.

## Step 3: Write the pipeline

```bash
cat > cloudbuild.yaml <<EOF
serviceAccount: projects/${PROJECT_ID}/serviceAccounts/${CI_SA}
options:
  logging: CLOUD_LOGGING_ONLY
steps:
- id: unit-tests
  name: python:3.12-slim
  entrypoint: bash
  args: ["-c", "pip install --quiet pytest && python -m pytest -q"]
- id: build
  name: gcr.io/cloud-builders/docker
  args: ["build", "-t", "${REGION}-docker.pkg.dev/${PROJECT_ID}/apps/price:\$_TAG", "."]
images:
- ${REGION}-docker.pkg.dev/${PROJECT_ID}/apps/price:\$_TAG
EOF
cat cloudbuild.yaml
```

The file shows your project id. Steps run in order, and a failing step stops the build, so the image is only built and pushed if the tests pass. `images:` pushes the image to Artifact Registry at the end of a successful build. `$_TAG` is a user-defined substitution (its name starts with an underscore) that you pass with each build. A trigger from a Git repository would usually use the built-in `$SHORT_SHA`, the commit id, instead.

## Step 4: Run the pipeline

```bash
gcloud builds submit --region=$REGION --config=cloudbuild.yaml \
  --substitutions=_TAG=v1 .
```

The log shows `2 passed` in the `unit-tests` step, the Docker build, and the push. gcloud ends with a table whose `STATUS` is `SUCCESS` and whose `IMAGES` column shows `.../apps/price:v1`.

Check the image:

```bash
gcloud artifacts docker images list ${REGION}-docker.pkg.dev/${PROJECT_ID}/apps --include-tags
```

You see the `price` image with tag `v1`.

**UI alternative:** **Cloud Build > History** (region `us-central1`) shows the build with both steps green, and **Artifact Registry > apps** shows the image.

## Step 5: Break the test and watch the gate

1. Introduce a bug: the default tax rate changes by mistake:

   ```bash
   sed -i 's/rate=0.2/rate=0.25/' app.py
   gcloud builds submit --region=$REGION --config=cloudbuild.yaml \
     --substitutions=_TAG=v2 .
   ```

   The `unit-tests` step reports `1 failed, 1 passed` with `assert 12.5 == 12.0`, and the command ends with `ERROR: (gcloud.builds.submit) build ... completed with status "FAILURE"`.

2. Check that nothing was published:

   ```bash
   gcloud artifacts docker images list ${REGION}-docker.pkg.dev/${PROJECT_ID}/apps --include-tags
   ```

   Only `v1` is there. The broken code never became an image, so it can't be deployed.

3. Fix the bug and run again:

   ```bash
   sed -i 's/rate=0.25/rate=0.2/' app.py
   gcloud builds submit --region=$REGION --config=cloudbuild.yaml \
     --substitutions=_TAG=v3 .
   ```

   The build succeeds and `v3` appears in the repository.

4. Write down where the other test types would go in this pipeline: integration tests after the build against a test environment, and load tests before a production release. In a real repository, a Cloud Build trigger on a pull request runs this file on every change.

## Check your work

- `gcloud builds list --region=us-central1 --limit=3` shows `SUCCESS`, `FAILURE`, `SUCCESS` from oldest to newest.
- Artifact Registry has `price:v1` and `price:v3`, and no `v2`.

## Clean up

```bash
gcloud artifacts repositories delete apps --location=$REGION --quiet
for ROLE in roles/artifactregistry.writer roles/logging.logWriter roles/storage.objectViewer; do
  gcloud projects remove-iam-policy-binding $PROJECT_ID --member="serviceAccount:${CI_SA}" \
    --role=$ROLE --condition=None --quiet > /dev/null
done
gcloud iam service-accounts delete $CI_SA --quiet
gcloud storage rm -r gs://${PROJECT_ID}_cloudbuild
rm -rf ~/ci-lab
```

The `_cloudbuild` bucket holds the uploaded source archives. If the last command says the bucket doesn't exist, list buckets with `gcloud storage buckets list --format="value(name)"` and delete the one whose name ends in `_cloudbuild`, if it holds only this lab's uploads.

## Troubleshooting

- **The build fails at once about logs or the logs bucket.** A build with its own service account needs `options: logging: CLOUD_LOGGING_ONLY`. Check the indentation in `cloudbuild.yaml`.
- **`denied: Permission "artifactregistry.repositories.uploadArtifacts" denied`.** `ci-builder` is missing **Artifact Registry Writer**, or the repository name or region in the image path is wrong.
- **The build can't fetch the source, with a 403 from Cloud Storage.** `ci-builder` is missing **Storage Object Viewer**. Grant it, wait a minute and submit again.
- **`invalid image name` with an empty tag.** Pass `--substitutions=_TAG=v1` (or another tag) with every `gcloud builds submit`.
