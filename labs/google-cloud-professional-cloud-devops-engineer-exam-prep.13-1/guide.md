# Lab: Review recommendations, labels and cost reports

**Goal:** read what Active Assist says about your lab project, label your services and repository so cost can be allocated, and find where your lab's money and log volume go.

**Where and cost:** your Google Cloud DevOps lab project, in Cloud Shell and the console. About 10 minutes. Everything here only reads data or adds labels, so it costs nothing.

**Before you start:** continue in Cloud Shell in your `devops-lab-<your initials>` project from the earlier labs. Check that `echo $PROJECT_ID $REGION` prints your project and `us-central1`. You need the `hello-devops` services in `us-central1` and `us-east1` and the `devops-repo` repository.

## 1. Read Active Assist recommendations

1. In the console search bar, type **Recommendations** and open the **Recommendation Hub** (part of Active Assist). Make sure your lab project is selected at the top.
2. Look at the categories (cost, security, performance, reliability, manageability, sustainability). A project that is only a few weeks old often shows few or none: recommenders need some days of usage data before they suggest anything. Note what you see, even if it is empty.
3. gcloud has no command that lists every recommender. The full list of recommender IDs is in the Recommender documentation ("Recommenders"). The commands use the Recommender API, which the first lab did not enable, so turn it on first (it is free), then query three common ones in Cloud Shell:

```bash
gcloud services enable recommender.googleapis.com

# IAM roles that are broader than what was used (global)
gcloud recommender recommendations list --project=$PROJECT_ID \
  --location=global --recommender=google.iam.policy.Recommender

# Unused external IP addresses in the region
gcloud recommender recommendations list --project=$PROJECT_ID \
  --location=us-central1 --recommender=google.compute.address.IdleResourceRecommender

# A project that nobody seems to use any more
gcloud recommender recommendations list --project=$PROJECT_ID \
  --location=global --recommender=google.resourcemanager.projectUtilization.Recommender
```

Each command prints a table of recommendations, or `Listed 0 items.` Either is a correct result. If the IAM recommender lists a role for `deployer` or `ci-builder`, read its description: it is suggesting a smaller role based on the permissions that account actually used.

4. Look at the insights behind the IAM recommendations:

```bash
gcloud recommender insights list --project=$PROJECT_ID \
  --location=global --insight-type=google.iam.policy.Insight
```

Don't apply or dismiss anything in this lab. The roles in your project are what the later labs expect.

## 2. Label your services and repository

Labels are key-value pairs that appear in billing reports and the billing export. Your `us-central1` service is the staging target and `us-east1` is production.

5. Label both Cloud Run services:

```bash
gcloud run services update hello-devops --region=us-central1 \
  --update-labels=team=devops-lab,env=staging
gcloud run services update hello-devops --region=us-east1 \
  --update-labels=team=devops-lab,env=prod
```

Each command deploys a new revision with the same image and settings and prints its URL. The next Cloud Deploy release would replace these changes, because your `service.yaml` has no labels. In a real team you would add the labels to `service.yaml` instead.

6. Check the labels:

```bash
gcloud run services describe hello-devops --region=us-central1 \
  --format='value(metadata.labels)'
```

The output includes `team=devops-lab` and `env=staging` (and any label an earlier lab added).

7. Label the repository. It serves both environments, so give it the staging label where the images are built:

```bash
gcloud artifacts repositories update devops-repo --location=us-central1 \
  --update-labels=team=devops-lab,env=staging
```

UI alternative: **Artifact Registry > Repositories**, click `devops-repo`, then **Edit**, add the two labels under **Labels**, and click **Update**.

Terraform created `devops-repo`, so `terraform plan` in `~/devops-lab/infra` will now show the labels (and the cleanup policy from an earlier lab) as differences. Don't run `terraform apply` now: it would remove them. The lasting fix is to add `labels` and the cleanup policy to the repository block in `main.tf`.

## 3. Find the top cost in Billing reports

8. Open **Billing > Reports**. If you have several billing accounts, pick the one linked to your lab project.
9. On the right, set **Time range** to **Current month** (or **Last 30 days**). Under **Projects**, select only your lab project.
10. Set **Group by** to **Service**. The chart and table show cost per service. Note the most expensive one. In a small lab it is often Cloud Build, Artifact Registry storage or Cloud Run, and the amounts may be zero or close to it after free tiers and credits.
11. Change **Group by** to **SKU** to see what inside that service costs money, such as build minutes or storage.
12. Change **Group by** to a label key such as `team`. New labels can take a day or more to show here, and they only apply to cost from the time you add them, so an empty result today is expected.

## 4. Check your log volume

13. Open **Logging > Logs Storage**. The table lists your log buckets (`_Required` and `_Default`) with the volume ingested this month and a projection.
14. Note the volume for `_Default`. The `_Required` bucket holds audit logs and costs nothing. If `_Default` is far higher than you expected, think back to the traffic loops in the earlier labs and the exclusion you added to the `_Default` sink.

## Check your work

- `gcloud run services describe hello-devops --region=us-central1 --format='value(metadata.labels)'` and the same for `us-east1` show `team=devops-lab` with `env=staging` and `env=prod`.
- `gcloud artifacts repositories describe devops-repo --location=us-central1` shows the two labels.
- You can name the most expensive service in your lab project from Billing reports, and the `_Default` log volume from Logs Storage.
- You have a note of what the Recommendation Hub and the three recommenders returned, even if that was nothing.

## Clean up

Nothing new to delete. Keep the labels: they cost nothing, and the final clean-up lab removes the services and the repository.
