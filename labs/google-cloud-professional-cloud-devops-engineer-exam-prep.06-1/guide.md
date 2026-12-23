# Lab: Deliver to staging and production with Cloud Deploy and an approval

**Goal:** build your first Cloud Deploy delivery pipeline. One release of `hello-devops:v2`, pinned by digest, goes to a staging Cloud Run service in `us-central1`. After you approve it, the same release goes to production in `us-east1`.

**Where and cost:** your `devops-lab-<your initials>` project, in Cloud Shell and the console. It takes about 20 minutes. Cloud Deploy runs each render and deploy as a short Cloud Build job, and the two Cloud Run services scale to zero when idle, so the cost is very small. Cloud Deploy charges per active delivery pipeline, with a free allowance. Check the current Cloud Deploy pricing page.

**Before you start:** you need the image `hello-devops:v2` in `devops-repo` from the continuous integration labs, and the Cloud Deploy and Cloud Run APIs enabled. Open Cloud Shell and check that `echo $PROJECT_ID $REGION` prints your project and `us-central1`.

## 1. Create the execution service account

Cloud Deploy renders and deploys as an **execution service account**. You give it only the roles it needs.

1. Create `deploy-runner` and look up the identity your Cloud Run service will run as. Cloud Run uses the Compute Engine default service account unless you choose another one. If that account doesn't exist yet in your project, enabling the Compute Engine API creates it. The API costs nothing until you create VMs.

   ```bash
   gcloud iam service-accounts create deploy-runner --display-name="Cloud Deploy execution"
   DEPLOY_SA=deploy-runner@$PROJECT_ID.iam.gserviceaccount.com
   PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
   RUNTIME_SA=$PROJECT_NUMBER-compute@developer.gserviceaccount.com
   gcloud iam service-accounts describe $RUNTIME_SA --format='value(email)' || gcloud services enable compute.googleapis.com
   ```

   If you had to enable the API, wait a minute and run the `describe` command again until it prints the email.

2. Grant the roles. `clouddeploy.jobRunner` lets it run Cloud Deploy jobs, `run.developer` lets it deploy Cloud Run services, and `iam.serviceAccountUser` on the runtime identity lets it deploy a service that runs as that account.

   ```bash
   gcloud projects add-iam-policy-binding $PROJECT_ID --member=serviceAccount:$DEPLOY_SA --role=roles/clouddeploy.jobRunner --condition=None
   gcloud projects add-iam-policy-binding $PROJECT_ID --member=serviceAccount:$DEPLOY_SA --role=roles/run.developer --condition=None
   gcloud iam service-accounts add-iam-policy-binding $RUNTIME_SA --member=serviceAccount:$DEPLOY_SA --role=roles/iam.serviceAccountUser
   ```

   Each command prints the updated policy. Role changes can take a minute or two to apply. You, as project owner, can already act as `deploy-runner`, which Cloud Deploy checks when you create a release.

3. In the console, open **IAM & Admin > IAM** and confirm that `deploy-runner` shows **Cloud Deploy Runner** and **Cloud Run Developer**.

## 2. Write the Cloud Run service and Skaffold files

1. Make a folder for the delivery configuration:

   ```bash
   mkdir -p ~/devops-lab/deploy && cd ~/devops-lab/deploy
   ```

2. Write `service.yaml`. The image `hello-devops` is a placeholder. Cloud Deploy replaces it with the real image when you create a release.

   ```bash
   cat > service.yaml <<'EOF'
   apiVersion: serving.knative.dev/v1
   kind: Service
   metadata:
     name: hello-devops
   spec:
     template:
       spec:
         containers:
         - image: hello-devops
   EOF
   ```

3. Write `skaffold.yaml`. It tells Cloud Deploy to render `service.yaml` and deploy it to Cloud Run:

   ```bash
   cat > skaffold.yaml <<'EOF'
   apiVersion: skaffold/v4beta7
   kind: Config
   metadata:
     name: hello-devops
   manifests:
     rawYaml:
     - service.yaml
   deploy:
     cloudrun: {}
   EOF
   ```

## 3. Define and register the pipeline

1. Write `clouddeploy.yaml`. The heredoc has no quotes around `EOF`, so the shell fills in your project ID. The pipeline and both targets live in `us-central1`; the `prod` target deploys to `us-east1`.

   ```bash
   cat > clouddeploy.yaml <<EOF
   apiVersion: deploy.cloud.google.com/v1
   kind: DeliveryPipeline
   metadata:
     name: hello-devops-pipeline
   description: hello-devops from staging to production
   serialPipeline:
     stages:
     - targetId: staging
     - targetId: prod
   ---
   apiVersion: deploy.cloud.google.com/v1
   kind: Target
   metadata:
     name: staging
   description: Cloud Run in us-central1
   run:
     location: projects/$PROJECT_ID/locations/us-central1
   executionConfigs:
   - usages: [RENDER, DEPLOY]
     serviceAccount: deploy-runner@$PROJECT_ID.iam.gserviceaccount.com
   ---
   apiVersion: deploy.cloud.google.com/v1
   kind: Target
   metadata:
     name: prod
   description: Cloud Run in us-east1, approval required
   requireApproval: true
   run:
     location: projects/$PROJECT_ID/locations/us-east1
   executionConfigs:
   - usages: [RENDER, DEPLOY]
     serviceAccount: deploy-runner@$PROJECT_ID.iam.gserviceaccount.com
   EOF
   ```

2. Register it:

   ```bash
   gcloud deploy apply --file=clouddeploy.yaml --region=us-central1
   ```

   You should see one line each for the pipeline and the two targets, created.

3. In the console, open **Cloud Deploy > Delivery pipelines** and click **hello-devops-pipeline**. The visualization shows two boxes, **staging** and **prod**, with no releases yet.

## 4. Create a release by digest

1. Look up the digest of `v2` and build the full image reference:

   ```bash
   REPO=us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops
   DIGEST=$(gcloud artifacts docker images describe $REPO:v2 --format='value(image_summary.digest)')
   echo $DIGEST
   ```

   It prints `sha256:` followed by 64 hexadecimal characters.

2. Create the release from the `~/devops-lab/deploy` folder:

   ```bash
   gcloud deploy releases create rel-v2 \
     --delivery-pipeline=hello-devops-pipeline --region=us-central1 \
     --images=hello-devops=$REPO@$DIGEST
   ```

   The command uploads the folder, renders a manifest for each target and starts a rollout to `staging`. It takes a few minutes.

3. In the pipeline page, watch the **staging** box. When it shows a green tick, the rollout succeeded. Click the release **rel-v2** and open its **Artifacts** tab (the exact tab name can change, so check the current console) to see the rendered manifest for each target, with your digest in place of the placeholder.

4. Make the staging service reachable and call it:

   ```bash
   gcloud run services add-iam-policy-binding hello-devops --region=us-central1 --member=allUsers --role=roles/run.invoker
   URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
   curl $URL
   ```

   You should see `hello from hello-devops v2`. If an organization policy blocks `allUsers`, skip the binding and call it with `curl -H "Authorization: Bearer $(gcloud auth print-identity-token)" $URL`.

## 5. Promote, approve and check production

1. On the pipeline page, click **Promote** on the staging box (or the release's **Promote** button), keep the target **prod**, and click **Promote**. CLI fallback:

   ```bash
   gcloud deploy releases promote --release=rel-v2 --delivery-pipeline=hello-devops-pipeline --region=us-central1
   ```

2. The **prod** box now shows **Pending approval**. Click **Review**, read the manifest, and click **Approve**. CLI fallback (the first rollout to prod is named `rel-v2-to-prod-0001`):

   ```bash
   gcloud deploy rollouts list --release=rel-v2 --delivery-pipeline=hello-devops-pipeline --region=us-central1 --format='value(name.basename(),approvalState)'
   gcloud deploy rollouts approve rel-v2-to-prod-0001 --release=rel-v2 --delivery-pipeline=hello-devops-pipeline --region=us-central1
   ```

3. When prod shows a green tick, open it:

   ```bash
   gcloud run services add-iam-policy-binding hello-devops --region=us-east1 --member=allUsers --role=roles/run.invoker
   curl $(gcloud run services describe hello-devops --region us-east1 --format='value(status.url)')
   ```

From the next labs on, you change the `us-central1` service directly with gcloud to practise. The next Cloud Deploy release would replace those changes with what is in `service.yaml`.

## Check your work

- `curl` on the `us-central1` and the `us-east1` URLs both return `hello from hello-devops v2`.
- The prod rollout shows your approval:

  ```bash
  gcloud deploy rollouts describe rel-v2-to-prod-0001 --release=rel-v2 --delivery-pipeline=hello-devops-pipeline --region=us-central1 --format='value(approvalState,approveTime)'
  ```

  It prints `APPROVED` and a time. To see who approved, open **Logging > Logs Explorer** and run `protoPayload.methodName="google.cloud.deploy.v1.CloudDeploy.ApproveRollout"`. The entry shows your account as the principal.

If a rollout fails, click it and open the **Logs** link for the failed job. A missing role on `deploy-runner` shows as a permission error there.

## Clean up

Keep the pipeline, its two targets, both services, `deploy-runner` and the `~/devops-lab/deploy` folder: the next labs use them. At the end of the course, remove them with:

```bash
gcloud deploy delivery-pipelines delete hello-devops-pipeline --force --region us-central1
gcloud deploy targets delete staging --region us-central1
gcloud deploy targets delete prod --region us-central1
gcloud run services delete hello-devops --region us-central1 --quiet
gcloud run services delete hello-devops --region us-east1 --quiet
gcloud iam service-accounts delete deploy-runner@$PROJECT_ID.iam.gserviceaccount.com --quiet
```

Deleting the pipeline with `--force` also deletes its releases and rollouts, but targets are separate resources, so they are deleted on their own.
