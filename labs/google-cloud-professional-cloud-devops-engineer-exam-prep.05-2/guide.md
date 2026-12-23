# Lab: Add tests and a cleanup policy to the pipeline

## Goal

Make a failing test stop the build before any image is pushed, publish `hello-devops:v2`, and add a cleanup policy to `devops-repo` that keeps the 5 most recent versions.

## Where and cost

- **Where:** your lab project, in Cloud Shell and the console.
- **Time:** about 12 minutes.
- **Cost:** very little: two or three short builds and one more small image. A cleanup policy costs nothing. Check the current Cloud Build and Artifact Registry pricing pages.

## Before you start

Continue in `~/devops-lab/app` from the previous lab, where `hello-devops:v1` was built as `ci-builder`. Run `cd ~/devops-lab/app && source ~/.bashrc`.

## Add a test

1. Create `test_main.py`:

```bash
cat > test_main.py <<'PY'
from main import app


def test_index_says_hello():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"hello from hello-devops" in response.data
PY
```

The test calls the `/` route through Flask's test client, with no server and no network. `ERROR_RATE` is unset, so the route always succeeds.

## Run tests as the first build step

2. Open `cloudbuild.yaml` (in the Cloud Shell Editor or with `nano cloudbuild.yaml`) and add a `test` step above the `build` step. The whole file now reads:

```yaml
steps:
  - id: test
    name: python:3.12-slim
    entrypoint: bash
    args:
      - -c
      - pip install --no-cache-dir -r requirements.txt pytest && pytest -q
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
```

Steps run in order. If `pytest` finds a failure, it exits with a non-zero code, the `test` step fails and Cloud Build stops: the `build` step never runs and nothing in `images` is pushed.

## Break the test on purpose

3. Change the expected text so the test must fail:

```bash
sed -i 's/hello from hello-devops/goodbye from hello-devops/' test_main.py
```

4. Submit a build with a throwaway tag:

```bash
gcloud builds submit --config cloudbuild.yaml \
  --service-account projects/$PROJECT_ID/serviceAccounts/ci-builder@$PROJECT_ID.iam.gserviceaccount.com \
  --substitutions _TAG=v1-broken
```

The output shows pytest reporting `1 failed`, then the build ends with `ERROR` and `STATUS` `FAILURE`.

5. In the console, open **Cloud Build > History** and click the failed build. The `test` step is red; the `build` step is marked as not run (cancelled or queued, depending on the console view). Click `test` to read the assertion error.

6. Confirm that nothing was pushed:

```bash
gcloud artifacts docker images list us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo --include-tags
```

You still see only the `v1` tag. There is no `v1-broken`.

7. Fix the test:

```bash
sed -i 's/goodbye from hello-devops/hello from hello-devops/' test_main.py
```

## Build v2

8. Submit again with the tag `v2`:

```bash
gcloud builds submit --config cloudbuild.yaml \
  --service-account projects/$PROJECT_ID/serviceAccounts/ci-builder@$PROJECT_ID.iam.gserviceaccount.com \
  --substitutions _TAG=v2
```

You don't need to edit the Dockerfile: the build passes `--build-arg APP_VERSION=$_TAG`, so the `v2` image reports `v2`. The test passes (`1 passed`), the image builds, and the build ends with `SUCCESS`.

9. List the images again. `hello-devops` now has two versions, one tagged `v1` and one tagged `v2`, each with its own digest.

## Add a cleanup policy, dry run first

10. Write the policy. A keep rule alone deletes nothing, so it is paired with a delete rule; when a version matches both, keep wins.

```bash
cat > ~/devops-lab/cleanup-policy.json <<'JSON'
[
  {
    "name": "delete-old-versions",
    "action": {"type": "Delete"},
    "condition": {"tagState": "any", "olderThan": "7d"}
  },
  {
    "name": "keep-5-most-recent",
    "action": {"type": "Keep"},
    "mostRecentVersions": {"keepCount": 5}
  }
]
JSON
```

Only versions older than seven days that are not among the 5 most recent can be deleted.

11. Apply it in dry-run mode, which only logs what would be deleted:

```bash
gcloud artifacts repositories set-cleanup-policies devops-repo \
  --location=us-central1 --policy=$HOME/devops-lab/cleanup-policy.json --dry-run
```

12. Check it:

```bash
gcloud artifacts repositories describe devops-repo --location=us-central1
```

The output lists `cleanupPolicies` with both rules and `cleanupPolicyDryRun: true`.

13. In the console, open **Artifact Registry > Repositories > devops-repo** and click **Edit** to see the same policies and the dry-run setting. Click **Cancel**.

14. With only two versions, nothing would be deleted, so turn the policy on:

```bash
gcloud artifacts repositories set-cleanup-policies devops-repo \
  --location=us-central1 --policy=$HOME/devops-lab/cleanup-policy.json --no-dry-run
```

Cleanup runs in the background on a schedule, not immediately.

Note: Terraform created `devops-repo`, so `terraform plan` in `~/devops-lab/infra` may now report the policy as a difference. In a real team you would add a `cleanup_policies` block to the repository in `main.tf` instead of using gcloud.

## Check your work

- The `v1-broken` build failed at the `test` step and no `v1-broken` image exists.
- `gcloud artifacts docker images list ... --include-tags` shows `hello-devops` with `v1` and `v2`.
- `gcloud artifacts repositories describe devops-repo --location=us-central1` shows the cleanup policies.

## Clean up

Nothing to delete. Keep the app, the tests, the `v2` image and the cleanup policy: the next section deploys `hello-devops:v2` with Cloud Deploy.
