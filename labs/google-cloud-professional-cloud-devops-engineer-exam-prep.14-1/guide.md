# Lab: Clean up your DevOps lab project

**Goal:** remove everything the course created, so nothing keeps running or costing money.

**Where and cost:** your Google Cloud DevOps lab project, in Cloud Shell and the console. About 10 minutes. Deleting costs nothing. Until you finish, the uptime check, the services and stored images keep using small amounts of your free tier or credit.

**Before you start:** open Cloud Shell in your `devops-lab-<your initials>` project and check that `echo $PROJECT_ID` prints it. Choose one path:

- **Path A, delete the whole project** (fastest, removes everything at once): do part 6, then part 7.
- **Path B, keep the project and delete item by item**: do parts 1 to 5 in order, skip part 6, then do part 7. The order matters: role grants are removed while their service accounts still exist, the Terraform state bucket must outlive `terraform destroy`, and the services must go before the identities they run as.

## 1. Delivery pipeline and services

1. Delete the pipeline with its releases and rollouts, then its two targets and both services:

```bash
gcloud deploy delivery-pipelines delete hello-devops-pipeline --region=us-central1 --force --quiet
gcloud deploy targets delete staging --region=us-central1 --quiet
gcloud deploy targets delete prod --region=us-central1 --quiet
gcloud run services delete hello-devops --region=us-central1 --quiet
gcloud run services delete hello-devops --region=us-east1 --quiet
```

Each command reports the deleted resource. A target that is already gone gives a "not found" error, which you can ignore.

## 2. Monitoring

2. Open **Monitoring > Uptime checks**, tick `hello-devops-uptime` and click **Delete**. It runs every 5 minutes, so delete it first.
3. Open **Monitoring > Alerting**. Under **Policies**, delete `hello-devops fast burn` and `hello_errors above 5` (the three-dot menu on each row, then **Delete**). CLI fallback: `gcloud monitoring policies list --format='value(name,displayName)'`, then `gcloud monitoring policies delete POLICY_NAME` for each.
4. Still in **Alerting**, click **Edit notification channels**, find `lab-email` under **Email** and delete it.
5. Open **Monitoring > SLOs**, open the `hello-devops` service, and delete the SLO `99% availability - 7 day rolling` from its menu. Then delete the `hello-devops` service itself from the **Services** list: you defined it in the SLO lab, and deleting the Cloud Run service does not remove it.
6. Delete the dashboard and the log-based metric:

```bash
DASH=$(gcloud monitoring dashboards list --filter='displayName="hello-devops"' --format='value(name)')
gcloud monitoring dashboards delete $DASH --quiet
gcloud logging metrics delete hello_errors --quiet
```

## 3. Logging

7. List your sinks. Besides `_Required` and `_Default`, you see `hello-logs-to-bq`, with a destination ending in `datasets/ops_logs`:

```bash
gcloud logging sinks list
```

8. Delete that sink, the `ops_logs` dataset with its tables, and the `drop-most-hello-200s` exclusion on `_Default`:

```bash
gcloud logging sinks delete hello-logs-to-bq --quiet
bq rm -r -f -d $PROJECT_ID:ops_logs
gcloud logging sinks update _Default --remove-exclusions=drop-most-hello-200s
```

The last command prints the `_Default` sink without the exclusion. Then open **Logging > Logs Explorer**, find `hello-500s` under the **Saved** tab of the query library, and delete it from its menu.

## 4. Role grants, secret, Terraform resources and buckets

9. Remove the project-level roles the labs granted to your service accounts, and `deploy-runner`'s right to act as the Cloud Run runtime account. Do this now, while the accounts still exist; afterwards the grants only show as `deleted:serviceAccount:...` entries:

```bash
SUFFIX=$PROJECT_ID.iam.gserviceaccount.com
for B in deployer:roles/run.admin deployer:roles/artifactregistry.writer \
  deploy-runner:roles/clouddeploy.jobRunner deploy-runner:roles/run.developer \
  ci-builder:roles/logging.logWriter hello-runtime:roles/cloudtrace.agent; do
  gcloud projects remove-iam-policy-binding $PROJECT_ID --member=serviceAccount:${B%%:*}@$SUFFIX \
    --role=${B#*:} --condition=None --quiet > /dev/null && echo "removed $B"
done
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
gcloud iam service-accounts remove-iam-policy-binding $PROJECT_NUMBER-compute@developer.gserviceaccount.com \
  --member=serviceAccount:deploy-runner@$SUFFIX --role=roles/iam.serviceAccountUser
```

A "not found" message for one binding just means it was never granted. The other grants (on `devops-repo`, the `greeting` secret, the `_cloudbuild` bucket and the `deployer` account itself) go when those resources are deleted.

10. Delete the secret (both versions go with it):

```bash
gcloud secrets delete greeting --quiet
```

11. Destroy what Terraform created: the `devops-repo` repository, with every image in it (`v1`, `v2`, `v3`, `v4` and `v2-py313`), and the `ci-builder` service account:

```bash
cd ~/devops-lab/infra
terraform destroy
```

Read the plan. It should list the repository and the service account to destroy (the plan may also mention the cleanup policy and labels that were added outside Terraform: they go with the repository). Type `yes`. If it fails, run `gcloud artifacts repositories delete devops-repo --location=us-central1 --quiet` and try again.

12. Now delete the buckets: the state bucket, and the ones Cloud Build and Cloud Deploy created for uploaded source and rendered manifests:

```bash
gcloud storage ls
gcloud storage rm --recursive gs://$PROJECT_ID-tfstate
gcloud storage rm --recursive gs://${PROJECT_ID}_cloudbuild
```

Delete any other bucket from the list whose name contains `clouddeploy` or `deploy-artifacts` the same way. `--recursive` removes every object version, then the bucket.

If the Spot VM from the cost lab is still there, delete it (if it is already gone, the second line does nothing):

```bash
SPOT_ZONE=$(gcloud compute instances list --filter="name=spot-worker" --format="value(zone.basename())")
[ -n "$SPOT_ZONE" ] && gcloud compute instances delete spot-worker --zone=$SPOT_ZONE --quiet
```

## 5. Service accounts and settings

13. Delete the service accounts you created with gcloud:

```bash
for SA in deployer hello-runtime deploy-runner; do
  gcloud iam service-accounts delete $SA@$PROJECT_ID.iam.gserviceaccount.com --quiet
done
```

If **IAM & Admin > IAM** still shows any `deleted:serviceAccount:...` entries, they grant nothing; remove them from that page to keep it tidy.

14. Turn off the Data Access audit logs you enabled: **IAM & Admin > Audit Logs**, select **Identity and Access Management (IAM) API** and **Secret Manager API**, untick the log types and click **Save**.

## 6. Delete the project (path A)

15. Delete the project. This shuts down everything in it:

```bash
gcloud projects delete $PROJECT_ID
```

Confirm with `Y`. The project enters a pending-deletion state for 30 days, during which you can restore it with `gcloud projects undelete $PROJECT_ID`. After that it is removed for good.

## 7. Billing and Cloud Shell

16. Open **Billing > Budgets & alerts** and delete `devops-lab-budget`. Budgets belong to the billing account, so they stay even when the project goes.
17. In Cloud Shell, remove the local files: `rm -rf ~/devops-lab` (the app, Terraform, delivery files, the cleanup policy, `slo.json` and the dashboard JSON), delete the `PROJECT_ID` and `REGION` lines from `~/.bashrc`, and remove the MCP server entry from `~/.gemini/settings.json` if you kept it.
18. A day later, open **Billing > Reports** for the project and check that the daily cost has stopped.

## Check your work

- Path B: `gcloud run services list` and `gcloud artifacts repositories list` both print `Listed 0 items.`, `gcloud storage ls` lists no course buckets, and `gcloud iam service-accounts list` shows none of `deployer`, `ci-builder`, `hello-runtime` or `deploy-runner`.
- Path A: `gcloud projects describe $PROJECT_ID --format='value(lifecycleState)'` prints `DELETE_REQUESTED`.
- `devops-lab-budget` no longer appears under **Budgets & alerts**.

## Clean up

This lab is the clean-up. Enabled APIs cost nothing and can stay on if you keep the project.
