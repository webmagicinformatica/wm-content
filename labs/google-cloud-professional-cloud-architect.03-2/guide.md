# Lab: Deploy to Cloud Run and split traffic between revisions

**Goal:** deploy a container to Cloud Run, test a new revision on its own tagged URL with no user traffic, then move traffic in steps: a canary release.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 25 minutes. Cloud Run's free tier covers this lab's few requests.

**Before you start:** continue in the project and region (`us-central1`) from the earlier labs. The Cloud Run API is enabled.

## Deploy the first revision

1. Deploy Google's sample container as a public service:

   ```bash
   gcloud run deploy hello-arch \
     --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=us-central1 --allow-unauthenticated
   ```

   When it finishes, it prints a **Service URL** ending in `run.app`. Open it: the page shows the service name and the revision name, such as `hello-arch-00001-abc`.

## Deploy a second revision without traffic

2. Deploy a new revision with an environment variable change, no traffic and a tag called `green`:

   ```bash
   gcloud run deploy hello-arch \
     --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=us-central1 \
     --update-env-vars=RELEASE=green \
     --no-traffic --tag=green
   ```

   The output includes a URL that starts with `https://green---hello-arch-`. That's the tagged URL.
3. Open the tagged URL. The page shows the new revision name, `...-00002-...`. Open the main Service URL again: it still shows revision `00001`. Users haven't been moved.

   In the console, **Cloud Run > hello-arch > Revisions** shows both revisions, with 100% of traffic on the first and the `green` tag on the second.

## Split traffic, then complete the release

4. Send 10% of traffic to the tagged revision:

   ```bash
   gcloud run services update-traffic hello-arch \
     --region=us-central1 --to-tags=green=10
   ```

   Refresh the main Service URL several times: about one request in ten shows revision `00002`.
5. Move all traffic to the latest revision:

   ```bash
   gcloud run services update-traffic hello-arch \
     --region=us-central1 --to-latest
   ```

   UI alternative: on the service page, select **Manage traffic**, set the percentages and select **Save**.

## Set scaling limits and read the revisions

6. Set a minimum of 0 and a maximum of 3 instances:

   ```bash
   gcloud run services update hello-arch \
     --region=us-central1 --min-instances=0 --max-instances=3
   ```

   This creates another revision. Because traffic now follows the latest revision, it receives all traffic.
7. List the revisions:

   ```bash
   gcloud run revisions list --service=hello-arch --region=us-central1
   ```

   You'll see three revisions; the newest is marked as serving.

## Check your work

Describe the service and read its traffic section:

```bash
gcloud run services describe hello-arch --region=us-central1 \
  --format="yaml(status.traffic)"
```

It shows 100% on the latest revision and the `green` tag still pointing at revision `00002`. The tagged URL still serves that revision, which is handy for a quick rollback test.

## Clean up

Delete the service and all its revisions:

```bash
gcloud run services delete hello-arch --region=us-central1 --quiet
```
