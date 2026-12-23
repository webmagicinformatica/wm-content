# Lab: Clean up your DevOps lab project

**Goal:** remove everything the course created, so nothing keeps running or costing money.

**Where and cost:** your Google Cloud DevOps lab project, in Cloud Shell and the console. About 10 minutes. Deleting costs nothing. Until you finish, the uptime check, the services and stored images keep using small amounts of your free tier or credit.

**Before you start:** open Cloud Shell in your `devops-lab-<your initials>` project and check that `echo $PROJECT_ID` prints it. Choose one path:

- **Path A, delete the whole project** (fastest, removes everything at once): do part 6, then part 7.
- **Path B, keep the project and delete item by item**: do parts 1 to 7 in order. The order matters: the Terraform state bucket must outlive `terraform destroy`, and the services must go before the identities they run as.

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
5. Open **Monitoring > SLOs** (or **Monitoring > Services**), open the `hello-devops` service, and delete the SLO `99% availability - 7 day rolling` from its menu.
6. Delete the dashboard and the log-based metric:

```bash
DASH=$(gcloud monitoring dashboards list --filter='displayName="hello-devops"' --format='value(name)')
gcloud monitoring dashboards delete $DASH --quiet
gcloud logging metrics delete hello_errors --quiet
```

## 3. Logging

7. List your sinks. Besides `_Required` and `_Default`, you see the sink you created to BigQuery, with a destination ending in `datasets/ops_logs`:

```bash
gcloud logging sinks list
```

8. Delete that sink, the dataset and the exclusion on `_Default` (replace the two names with the ones you see):

```bash
gcloud logging sinks delete SINK_NAME --quiet
bq rm -r -f -d $PROJECT_ID:ops_logs
gcloud logging sinks describe _Default --format='value(exclusions[].name)'
gcloud logging sinks update _Default --remove-exclusions=EXCLUSION_NAME
```

The last command prints the `_Default` sink without the exclusion. A saved query in Logs Explorer costs nothing; delete it from **Saved queries** if you like.

## 4. Secret, Terraform resources and buckets

9. Delete the secret (both versions go with it):

```bash
gcloud secrets delete greeting --quiet
```

10. Destroy what Terraform created, the `devops-repo` repository with all its images and tags and the `ci-builder` service account:

```bash
cd ~/devops-lab/infra
terraform destroy
```

Read the plan. It should list the repository and the service account to destroy (the plan may also mention the cleanup policy and labels that were added outside Terraform: they go with the repository). Type `yes`. If it fails, run `gcloud artifacts repositories delete devops-repo --location=us-central1 --quiet` and try again.

11. Now delete the buckets: the state bucket, and the ones Cloud Build and Cloud Deploy created for uploaded source and rendered manifests:

```bash
gcloud storage ls
gcloud storage rm --recursive gs://$PROJECT_ID-tfstate
gcloud storage rm --recursive gs://${PROJECT_ID}_cloudbuild
```

Delete any other bucket from the list whose name contains `clouddeploy` or `deploy-artifacts` the same way. `--recursive` removes every object version, then the bucket.

## 5. Service accounts and settings

12. Delete the service accounts you created with gcloud:

```bash
for SA in deployer hello-runtime deploy-runner; do
  gcloud iam service-accounts delete $SA@$PROJECT_ID.iam.gserviceaccount.com --quiet
done
```

Their old role grants now show on **IAM & Admin > IAM** as `deleted:serviceAccount:...`. They grant nothing; remove them from that page to keep it tidy.

13. Turn off the Data Access audit logs you enabled: **IAM & Admin > Audit Logs**, select **Identity and Access Management (IAM) API** and **Secret Manager API**, untick the log types and click **Save**.

## 6. Delete the project (path A)

14. Delete the project. This shuts down everything in it:

```bash
gcloud projects delete $PROJECT_ID
```

Confirm with `Y`. The project enters a pending-deletion state for 30 days, during which you can restore it with `gcloud projects undelete $PROJECT_ID`. After that it is removed for good.

## 7. Billing and Cloud Shell

15. Open **Billing > Budgets & alerts** and delete `devops-lab-budget`. Budgets belong to the billing account, so they stay even when the project goes.
16. In Cloud Shell, remove the local files: `rm -rf ~/devops-lab`, delete the `PROJECT_ID` and `REGION` lines from `~/.bashrc`, and remove the MCP server entry from `~/.gemini/settings.json` if you kept it.
17. A day later, open **Billing > Reports** for the project and check that the daily cost has stopped.

## Check your work

- Path B: `gcloud run services list` and `gcloud artifacts repositories list` both print `Listed 0 items.`, `gcloud storage ls` lists no course buckets, and `gcloud iam service-accounts list` shows none of `deployer`, `ci-builder`, `hello-runtime` or `deploy-runner`.
- Path A: `gcloud projects describe $PROJECT_ID --format='value(lifecycleState)'` prints `DELETE_REQUESTED`.
- `devops-lab-budget` no longer appears under **Budgets & alerts**.

## Clean up

This lab is the clean-up. Enabled APIs cost nothing and can stay on if you keep the project.
