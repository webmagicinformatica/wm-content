# Lab: Read vulnerability scans and build provenance

**Goal:** Read the vulnerability findings for `hello-devops:v2`, rebuild on a newer base image and compare the counts. Then read the image's build provenance and its security insights, and decide what would raise this build's SLSA level.

**Where and cost:** your `devops-lab-<initials>` project, in Cloud Shell and the console. About 12 minutes. Automatic scanning of images pushed to Artifact Registry is billed per image scanned, and one extra Cloud Build run uses build minutes. Both are very small amounts here; check the current pricing pages.

## Before you start

Continue in Cloud Shell from the previous lab, in `~/devops-lab/app`. You need the `devops-repo` repository, the `hello-devops:v2` image and the `ci-builder` service account from the CI labs. Set a variable for the image path:

```bash
cd ~/devops-lab/app
IMG=us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops
```

## Check scanning and read the findings for v2

1. Confirm that the Container Scanning API is on:

```bash
gcloud services list --enabled --filter="name:containerscanning.googleapis.com"
```

You should see one line. If the list is empty, enable it with `gcloud services enable containerscanning.googleapis.com`. Only images pushed after that point are scanned automatically.

2. List the vulnerabilities for v2:

```bash
gcloud artifacts docker images describe $IMG:v2 --show-package-vulnerability
```

The output has a summary of findings grouped by severity (CRITICAL, HIGH, MEDIUM, LOW, MINIMAL), followed by each finding with its CVE, package and fixed version. Write down the count for each severity.

3. In the console, open **Artifact Registry > Repositories > devops-repo > hello-devops**, then click the digest tagged `v2`. Open the **Vulnerabilities** tab, sort by **Severity** and check whether **Fix available** is shown for the top findings. Most of them are in operating system packages from the base image, not in your code.

## Rebuild on a newer base image and compare

4. Open `Dockerfile` in the Cloud Shell Editor and change the first line to a newer Python base image:

```dockerfile
FROM python:3.13-slim
```

5. Submit the build exactly as in the CI labs, with a new tag:

```bash
gcloud builds submit --config cloudbuild.yaml \
  --service-account projects/$PROJECT_ID/serviceAccounts/ci-builder@$PROJECT_ID.iam.gserviceaccount.com \
  --substitutions _TAG=v2-py313
```

The tests run first, then the image is pushed as `hello-devops:v2-py313`.

6. Wait two or three minutes for the scan of the new image to finish. Then run:

```bash
gcloud artifacts docker images describe $IMG:v2-py313 --show-package-vulnerability
```

Compare the counts with v2. They are often lower, because the newer base image has newer packages. Sometimes they are much the same: both images use the same slim Debian base. What matters is that you measured the difference. Then change the `FROM` line back to `python:3.12-slim`, so your files match the later labs. In a real project you would keep the newer base image and rebuild regularly.

## Read the build provenance

7. Print the provenance for the new image:

```bash
gcloud artifacts docker images describe $IMG:v2-py313 --show-provenance --format=json
```

8. In the output, find these three things. Depending on the provenance version, they sit under `slsaProvenance` or under `buildDefinition` and `runDetails`.
   - **Builder ID**: the build platform, for example `https://cloudbuild.googleapis.com/GoogleHostedWorker`.
   - **Source**: because you ran `gcloud builds submit` from Cloud Shell, the source is an uploaded archive in a Cloud Storage bucket (`gs://..._cloudbuild/source/...tgz`), not a Git commit.
   - **Build ID**: the invocation or build ID. It matches the build's ID under **Cloud Build > History**.

If no provenance is printed, the build didn't produce any. Add `requestedVerifyOption: VERIFIED` under `options` in `cloudbuild.yaml`, then repeat step 5 with `--region us-central1` added (it now builds from the `python:3.12-slim` line you restored, which is fine for reading provenance), and read the provenance again. With this option, the build fails instead of finishing without provenance. Afterwards remove the `requestedVerifyOption` line again, so `cloudbuild.yaml` matches the later labs. Check the current Cloud Build documentation if provenance still doesn't appear.

## Look at the security insights

9. Open **Cloud Build > History** and click the build you just ran.
10. In the build summary, open **Security insights** (labels can move; look for that name). Read the panel: the SLSA level the build reached, the vulnerabilities found in the image, its dependencies and the build details.

## Decide what would raise the SLSA level

11. Write down one change that would raise trust in this build. For example:
    - Build from a **Cloud Build trigger** connected to your Git repository, so that the provenance names a source commit on a protected branch instead of an uploaded archive.
    - Set `requestedVerifyOption: VERIFIED` so that a build without provenance fails.
    - Verify the provenance (builder ID, source and digest) before deploy, for example with a Binary Authorization policy.

## Check your work

- You have the vulnerability counts by severity for `v2` and for `v2-py313`.
- You can name the provenance's builder ID and its source (a Cloud Storage archive), and you can match its build ID to a build in Cloud Build history.
- You have written down one change that would raise this build's SLSA level.

## Clean up

Nothing new to delete. The `v2-py313` image is a small extra version in `devops-repo`, and the repository's cleanup policy will remove it eventually. Keep everything else for the next labs.
