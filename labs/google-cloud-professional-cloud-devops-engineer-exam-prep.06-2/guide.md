# Lab: Run a canary on Cloud Run and roll it back

**Goal:** send a small share of traffic to a new revision that fails on purpose, measure the damage, and roll back in one command. You use Cloud Run revisions, tags and traffic splits directly.

**Where and cost:** your `devops-lab-<your initials>` project, in Cloud Shell and the console. It takes about 12 minutes. One Cloud Build run and a few hundred requests cost very little, and the service scales to zero when idle.

**Before you start:** continue in Cloud Shell from the Cloud Deploy lab. The `hello-devops` service in `us-central1` serves `v2` and allows `allUsers` to invoke it. Here you change that service directly with gcloud. The next Cloud Deploy release would replace these changes with what is in `service.yaml`.

## 1. Build v3

1. Build the image with the same Cloud Build command as before, with the tag `v3`. The code doesn't change. The failure comes from the `ERROR_RATE` environment variable you set at deploy time.

   ```bash
   cd ~/devops-lab/app
   gcloud builds submit --config cloudbuild.yaml \
     --service-account projects/$PROJECT_ID/serviceAccounts/ci-builder@$PROJECT_ID.iam.gserviceaccount.com \
     --substitutions _TAG=v3
   ```

   The build runs the tests, then pushes `hello-devops:v3`. It ends with `STATUS: SUCCESS`.

## 2. Deploy the canary with no traffic

1. Save the name of the revision that serves users now, so you can roll back to it:

   ```bash
   OLD_REV=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.latestReadyRevisionName)')
   echo $OLD_REV
   ```

2. Deploy `v3` as a new revision with no traffic, a tag named `canary`, and an error rate of 20%:

   ```bash
   gcloud run deploy hello-devops --region us-central1 \
     --image us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:v3 \
     --update-env-vars ERROR_RATE=0.2 \
     --no-traffic --tag canary
   NEW_REV=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.latestReadyRevisionName)')
   ```

   The output says the revision serves 0% of traffic and prints a URL that starts with `https://canary---hello-devops-`.

3. Test only the tagged URL. Users see nothing yet.

   ```bash
   CANARY_URL=$(gcloud run services describe hello-devops --region us-central1 --format=json | jq -r '.status.traffic[] | select(.tag=="canary") | .url')
   for i in $(seq 20); do curl -s -o /dev/null -w '%{http_code}\n' $CANARY_URL; done | sort | uniq -c
   ```

   Most answers are `200`, and about one in five is `500`.

## 3. Send 10% of traffic to the canary

1. In the console, open **Cloud Run > hello-devops > Revisions** and click **Manage traffic**. Set the new revision to `10` and the old one to `90`, then click **Save**. CLI fallback:

   ```bash
   gcloud run services update-traffic hello-devops --region us-central1 \
     --to-revisions $NEW_REV=10,$OLD_REV=90
   ```

2. The **Revisions** tab now shows 90% and 10% in the **Traffic** column.

## 4. Measure the canary

1. Send 100 requests to the main URL and count the status codes:

   ```bash
   URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
   for i in $(seq 100); do curl -s -o /dev/null -w '%{http_code}\n' $URL; done | sort | uniq -c
   ```

   About 10% of requests reach the canary and a fifth of those fail, so expect around two `500` answers. Traffic is split at random, so run the loop again if you see none.

2. Open **Cloud Run > hello-devops > Metrics** and look at the **Request count** chart. After a minute or two, the 5xx requests appear. For a view by revision, open **Monitoring > Metrics Explorer**, choose **Cloud Run Revision > Request Count**, filter `response_code_class = 5xx`, and group by `revision_name`. Only the new revision has errors.

## 5. Roll back

1. Your success metric failed, so roll back. In **Manage traffic**, set the old revision to `100` and save, or run:

   ```bash
   gcloud run services update-traffic hello-devops --region us-central1 --to-revisions $OLD_REV=100
   gcloud run services update-traffic hello-devops --region us-central1 --remove-tags canary
   ```

   The rollback takes effect in seconds because the old revision is still there. Nothing is rebuilt.

2. Send 100 requests again:

   ```bash
   for i in $(seq 100); do curl -s -o /dev/null -w '%{http_code}\n' $URL; done | sort | uniq -c
   ```

   You should see `100 200`.

## Check your work

- During the canary, some of your requests returned `500`, and Metrics Explorer showed them on the new revision only.
- After the rollback, all 100 requests returned `200`.
- The **Revisions** tab, or `gcloud run services describe hello-devops --region us-central1`, shows 100% of traffic on the `v2` revision (`$OLD_REV`).

## Clean up

Keep the service and the `v3` revision: later labs send requests to the failing revision on purpose, to create errors for SLOs, logs and alerts. Two small resets keep those labs predictable.

1. The service's current configuration is still `v3` with `ERROR_RATE=0.2`, and traffic is pinned to the old revision. Any later `gcloud run services update` would build on that. Deploy `v2` again without the error rate and send traffic to the latest revision:

   ```bash
   gcloud run deploy hello-devops --region us-central1 \
     --image us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:v2 \
     --remove-env-vars ERROR_RATE
   gcloud run services update-traffic hello-devops --region us-central1 --to-latest
   ```

2. Attach the `canary` tag to the failing revision again, with no traffic:

   ```bash
   gcloud run services update-traffic hello-devops --region us-central1 --update-tags canary=$NEW_REV
   ```

Users still get 100% `v2`, and `curl $URL` still prints `hello from hello-devops v2`. The tag only gives the failing revision its own URL. Deleting the failed revision with `gcloud run revisions delete $NEW_REV --region us-central1` is optional, but skip it if you plan to do the later labs.
