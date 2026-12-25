# Lab: Release through staging to production with Cloud Deploy, an approval and a canary

**Goal:** manage releases the way the exam's operations section expects. You create a Cloud Deploy delivery pipeline with two Cloud Run targets, deploy a release to staging, promote it to production behind a manual approval, then ship a second release to production as a canary at 25% and 50% before it becomes stable. Each step leaves an audit trail.

**Where and cost:** your `pca-lab` project, in Cloud Shell and the console. About 40 minutes. Cloud Deploy's first active delivery pipeline in a billing account has no charge, renders and deploys use a few Cloud Build minutes from the free allowance, and the two Cloud Run services stay in the free tier. Delete everything at the end.

**Before you start:** watch the lessons "Cloud Deploy: delivery pipelines, targets, releases and rollouts" and "Canary, blue/green and traffic splitting on Cloud Run and GKE, with success metrics". Continue in the project from the first lab. Your user account is an Owner of the project. Staging runs in `us-east1` and production in `us-central1`, so the two services don't share a name in one region.

## Step 1: Enable the APIs and create a deployer identity

Cloud Deploy renders and deploys as an execution service account. A dedicated one keeps its permissions small and visible.

```bash
gcloud services enable clouddeploy.googleapis.com cloudbuild.googleapis.com run.googleapis.com
export PROJECT_ID=$(gcloud config get-value project)
export REGION=us-central1
gcloud iam service-accounts create cd-deployer --display-name="Cloud Deploy execution"
export CD_SA=cd-deployer@${PROJECT_ID}.iam.gserviceaccount.com
for ROLE in roles/clouddeploy.jobRunner roles/run.developer roles/iam.serviceAccountUser roles/storage.objectAdmin; do
  gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:${CD_SA}" \
    --role=$ROLE --condition=None --quiet > /dev/null && echo "Granted $ROLE"
done
```

You see four `Granted` lines. **Cloud Deploy Runner** runs the jobs, **Cloud Run Developer** deploys services, **Service Account User** lets it deploy services that run as the default runtime identity, and **Storage Object Admin** lets it read and write the release files Cloud Deploy stores. In production you would grant the last two on the specific service account and bucket only.

## Step 2: Write the pipeline, targets and app definition

```bash
mkdir -p ~/cd-lab && cd ~/cd-lab
cat > clouddeploy.yaml <<EOF
apiVersion: deploy.cloud.google.com/v1
kind: DeliveryPipeline
metadata:
  name: web-pipeline
description: Staging, then production with a canary
serialPipeline:
  stages:
  - targetId: staging
  - targetId: prod
    strategy:
      canary:
        runtimeConfig:
          cloudRun:
            automaticTrafficControl: true
        canaryDeployment:
          percentages: [25, 50]
          verify: false
---
apiVersion: deploy.cloud.google.com/v1
kind: Target
metadata:
  name: staging
run:
  location: projects/${PROJECT_ID}/locations/us-east1
executionConfigs:
- usages: [RENDER, DEPLOY]
  serviceAccount: ${CD_SA}
---
apiVersion: deploy.cloud.google.com/v1
kind: Target
metadata:
  name: prod
requireApproval: true
run:
  location: projects/${PROJECT_ID}/locations/us-central1
executionConfigs:
- usages: [RENDER, DEPLOY]
  serviceAccount: ${CD_SA}
EOF
cat > skaffold.yaml <<'EOF'
apiVersion: skaffold/v4beta7
kind: Config
metadata:
  name: web-app
manifests:
  rawYaml:
  - service.yaml
deploy:
  cloudrun: {}
EOF
cat > service.yaml <<'EOF'
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: web-app
spec:
  template:
    spec:
      containers:
      - image: web-image
        env:
        - name: APP_VERSION
          value: "v1"
EOF
```

`web-image` is a placeholder that each release replaces with a real image. The prod target requires approval, and the prod stage uses a canary: 25%, then 50%, then the stable 100%. The service has no `traffic` section, because Cloud Deploy manages traffic.

## Step 3: Register the pipeline and create the first release

1. Register the pipeline and targets:

   ```bash
   gcloud deploy apply --file=clouddeploy.yaml --region=$REGION
   ```

   You see that the delivery pipeline `web-pipeline` and the targets `staging` and `prod` were created.

2. Create release `rel-1` with the sample image. It deploys to the first target, staging, at once:

   ```bash
   gcloud deploy releases create rel-1 --delivery-pipeline=web-pipeline --region=$REGION \
     --images=web-image=us-docker.pkg.dev/cloudrun/container/hello
   ```

   The command waits for the render, then starts the rollout to staging. In the console, open **Cloud Deploy > Delivery pipelines > web-pipeline**: the pipeline view shows `rel-1` deploying to **staging**. After two or three minutes it is green.

3. Check the staging service:

   ```bash
   gcloud run services list --format="table(metadata.name,region,status.url)"
   ```

   `web-app` is listed in `us-east1`.

## Step 4: Promote to production with an approval

1. Promote `rel-1` to the next target:

   ```bash
   gcloud deploy releases promote --release=rel-1 --delivery-pipeline=web-pipeline --region=$REGION --quiet
   ```

   The rollout to prod waits with **Pending approval** in the pipeline view.

2. Approve it, as the release manager would after checking staging:

   ```bash
   gcloud deploy rollouts approve rel-1-to-prod-0001 --release=rel-1 \
     --delivery-pipeline=web-pipeline --region=$REGION --quiet
   ```

   The rollout runs. This is the first deployment to prod, so there is no old version to split traffic with: Cloud Deploy skips the canary phases and goes straight to stable. After a few minutes, `web-app` also runs in `us-central1`.

## Step 5: Ship a second release as a canary

1. Change the app's configuration and create `rel-2`:

   ```bash
   sed -i 's/"v1"/"v2"/' service.yaml
   gcloud deploy releases create rel-2 --delivery-pipeline=web-pipeline --region=$REGION \
     --images=web-image=us-docker.pkg.dev/cloudrun/container/hello
   ```

   Wait until it is deployed to staging, then promote and approve it:

   ```bash
   gcloud deploy releases promote --release=rel-2 --delivery-pipeline=web-pipeline --region=$REGION --quiet
   gcloud deploy rollouts approve rel-2-to-prod-0001 --release=rel-2 \
     --delivery-pipeline=web-pipeline --region=$REGION --quiet
   ```

2. When the rollout reaches its first phase, check production traffic:

   ```bash
   gcloud run services describe web-app --region=$REGION --format="yaml(status.traffic)"
   ```

   You see two revisions: the new one with `percent: 25` and the old one with `percent: 75`. The pipeline view shows the rollout paused in phase `canary-25`. This is where you would watch error rates and latency before going further.

3. Advance to 50%, check, then advance to stable:

   ```bash
   gcloud deploy rollouts advance rel-2-to-prod-0001 --release=rel-2 \
     --delivery-pipeline=web-pipeline --region=$REGION --quiet
   gcloud run services describe web-app --region=$REGION --format="yaml(status.traffic)"
   ```

   Traffic is now split 50/50. When the phase `canary-50` has finished, advance once more:

   ```bash
   gcloud deploy rollouts advance rel-2-to-prod-0001 --release=rel-2 \
     --delivery-pipeline=web-pipeline --region=$REGION --quiet
   ```

   The rollout completes the `stable` phase, and the new revision takes 100% of traffic.

4. Write two lines for your notes: what would make you stop at 25% (a rise in 5xx rate or latency against the SLO), and how to go back (`gcloud deploy targets rollback prod --delivery-pipeline=web-pipeline --region=us-central1`, or the **Rollback** button in the pipeline view, which redeploys the previous release).

## Check your work

- The pipeline view shows `rel-1` and `rel-2` deployed to staging and prod.
- During `rel-2`, production traffic was split 25/75, then 50/50, then 100% to the new revision.
- Each prod rollout needed an approval, recorded in the rollout's history.

## Clean up

```bash
gcloud deploy delete --file=clouddeploy.yaml --region=$REGION --force
gcloud run services delete web-app --region=us-east1 --quiet
gcloud run services delete web-app --region=us-central1 --quiet
for ROLE in roles/clouddeploy.jobRunner roles/run.developer roles/iam.serviceAccountUser roles/storage.objectAdmin; do
  gcloud projects remove-iam-policy-binding $PROJECT_ID --member="serviceAccount:${CD_SA}" \
    --role=$ROLE --condition=None --quiet > /dev/null
done
gcloud iam service-accounts delete $CD_SA --quiet
rm -rf ~/cd-lab
```

`--force` also deletes the releases and rollouts. Cloud Deploy keeps release files in a bucket whose name ends in `_clouddeploy`, and rendered files in a bucket whose name contains `deploy-artifacts`; list buckets with `gcloud storage buckets list --format="value(name)"` and delete each with `gcloud storage rm -r gs://BUCKET_NAME` if only this lab used it.

## Troubleshooting

- **The render or deploy fails with a permission error naming `cd-deployer`.** One of the four roles is missing. Grant it, then retry the failed rollout with the **Retry** button in the console.
- **`rel-2-to-prod-0001` not found.** List the rollouts with `gcloud deploy rollouts list --release=rel-2 --delivery-pipeline=web-pipeline --region=us-central1` and use the name shown.
- **`advance` says the rollout is not in a state that can advance.** The current phase is still running. Wait until the pipeline view shows the phase as succeeded and the rollout as pending advance.
- **The traffic didn't split for `rel-2`.** The canary needs a previous revision to split with. Check that `rel-1` reached prod first.
