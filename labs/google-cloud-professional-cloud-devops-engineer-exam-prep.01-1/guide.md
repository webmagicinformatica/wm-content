# Lab: Create your DevOps lab project with a budget alert

## Goal

Create the Google Cloud project you will use for every lab, protect it with a budget alert, set `gcloud` defaults in Cloud Shell, and enable the APIs the later labs need.

## Where and cost

- **Where**: the Google Cloud console and Cloud Shell, in your own account.
- **Time**: about 12 minutes.
- **Cost**: nothing. Creating a project, a budget and enabling APIs is free. Later labs use small amounts of Cloud Build, Artifact Registry, Cloud Run and logging; the budget you create here warns you if anything grows.

## Before you start

- A Google account with access to a Cloud Billing account, or a new free trial. Check the current free trial page for the credits it offers.
- Pick your initials in lowercase, for example `ab`. Your project will be called `devops-lab-ab`.

## Create the project

1. Open the Google Cloud console at `console.cloud.google.com`.
2. Click the **project picker** at the top of the page, then **New project**.
3. Fill in the form:
   - **Project name**: `devops-lab-<your initials>`, for example `devops-lab-ab`.
   - **Project ID**: shown under the name. Project IDs are unique across all of Google Cloud, so if `devops-lab-ab` is taken, click **Edit** and add a few digits, for example `devops-lab-ab-4821`. Write the final ID down: you will use it everywhere.
   - **Billing account**: select your billing account or free trial account.
   - **Organization** and **Location**: keep the defaults ("No organization" is fine for a personal account).
4. Click **Create** and wait for the notification. Then select the new project in the project picker.
5. If you did not see a billing account field, open the navigation menu and go to **Billing** with the new project selected. The page says the project has no billing account: click **Link a billing account**, choose your account and click **Set account**.

## Create a budget alert

6. Open the navigation menu and go to **Billing > Budgets & alerts**, then click **Create budget**.
7. **Scope** step:
   - **Name**: `devops-lab-budget`.
   - **Time range**: Monthly.
   - **Projects**: select only your `devops-lab-...` project.
   - **Services**: All services.
   - **Credits**: if you are on the free trial, untick the promotional credits so the budget measures real usage rather than usage after credits. Click **Next**.
8. **Amount** step: **Budget type**: Specified amount. **Target amount**: a small figure, for example `10` in your billing currency. Click **Next**.
9. **Actions** step: set three threshold rules, all on **Actual** cost: **50%**, **90%** and **100%**. Keep **Email alerts to billing admins and users** ticked. Click **Finish**.

Remember: this budget only sends emails. It does not stop any resource or cap your spending.

## Set up Cloud Shell

10. Click the **Activate Cloud Shell** icon (a terminal symbol) in the console toolbar. A terminal opens at the bottom of the page.
11. Set your project ID in a variable and make it the default project. Replace the value with your real project ID:

```bash
PROJECT_ID=devops-lab-ab
gcloud config set project $PROJECT_ID
gcloud config set run/region us-central1
```

Each command prints `Updated property [...]`. If Cloud Shell asks you to authorize, click **Authorize**.

12. Save the two variables in `~/.bashrc` so every new Cloud Shell session has them, then reload it:

```bash
cat >> ~/.bashrc <<EOF
export PROJECT_ID=$PROJECT_ID
export REGION=us-central1
EOF
source ~/.bashrc
echo "$PROJECT_ID $REGION"
```

The last command prints your project ID and `us-central1`. Later labs rely on `PROJECT_ID` and `REGION`, and use `us-east1` as a second, production region.

## Enable the APIs

13. Enable every API the labs use in one command:

```bash
gcloud services enable \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  run.googleapis.com \
  clouddeploy.googleapis.com \
  secretmanager.googleapis.com \
  containeranalysis.googleapis.com \
  containerscanning.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com \
  cloudtrace.googleapis.com \
  iam.googleapis.com \
  cloudresourcemanager.googleapis.com \
  config.googleapis.com
```

It takes a minute or two and ends with a line saying the operation finished successfully. If you see an error about billing, go back to step 5 and link the billing account.

UI alternative: **APIs & Services > Library**, search for each API by name (for example "Cloud Deploy API"), and click **Enable**.

## Check your work

14. Confirm the defaults:

```bash
gcloud config list
```

You should see your account, `project = devops-lab-...` under `[core]`, and `region = us-central1` under `[run]`.

15. Confirm the APIs:

```bash
gcloud services list --enabled --format="value(config.name)" | sort
```

The list includes `artifactregistry.googleapis.com`, `cloudbuild.googleapis.com`, `clouddeploy.googleapis.com` and `run.googleapis.com`, plus the others from step 13 and a few that Google enables by default.

16. In the console, go to **Billing > Budgets & alerts**. Your `devops-lab-budget` appears with its target amount.

You are done when `gcloud config list` shows your lab project and region, the enabled list includes Cloud Build, Artifact Registry, Cloud Run and Cloud Deploy, and the budget appears under **Billing > Budgets & alerts**.

## Clean up

Nothing to delete yet: keep the project, the budget and the `~/.bashrc` lines for the rest of the course. The last lab deletes everything. If you stop studying early, delete the whole project, which removes everything in it:

```bash
gcloud projects delete $PROJECT_ID
```

Then delete `devops-lab-budget` under **Billing > Budgets & alerts**.
