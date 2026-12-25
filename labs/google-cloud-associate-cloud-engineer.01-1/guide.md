# Lab: Set up your lab project, a budget and two gcloud configurations

**Goal:** prepare the project you'll use for every lab in this course, protect it with a budget, and practise switching between two gcloud configurations.

**Where and cost:** your own Google Cloud lab project, in the Google Cloud console and Cloud Shell. About 25 minutes. Nothing here costs money; enabling an API is free.

**Before you start:** you need a Google Cloud account with a billing account (a free trial is fine) and permission to create projects and budgets. If you already set up a lab project in the earlier setup lesson, use it and skip the parts you've done.

## Create the project and a budget

1. In the console, open the project picker at the top and select **New project**.
   - Project name: `ace-lab`
   - Location: your organization or folder, or **No organization**
   - Select **Create**, then switch to the new project.
2. Go to **Billing > Account management**. If the project shows no billing account, select **Link a billing account** and choose yours.
3. Go to **Billing > Budgets & alerts > Create budget**.
   - Name: `ace-lab-budget`
   - Time range: **Monthly**. Projects: `ace-lab`.
   - Budget type: **Specified amount**, Target amount: `10` (in your billing currency).
   - Threshold rules: `50%`, `90%` and `100%` of actual spend.
   - Notifications: keep **Email alerts to billing admins and users**. Select **Finish**.

A budget only sends alerts. It doesn't stop spending, so you'll still clean up after each lab.

## Set defaults in Cloud Shell

4. Select **Activate Cloud Shell** (the terminal icon in the top bar). When it opens, check the active settings:

   ```bash
   gcloud config list
   ```

   You should see your account and, under `[core]`, `project = ace-lab` or your project ID. If the project is wrong, run `gcloud config set project PROJECT_ID`.
5. Set a default region and zone:

   ```bash
   gcloud config set compute/region us-central1
   gcloud config set compute/zone us-central1-a
   ```

   You can choose a region closer to you; use it in every later lab.

## Work with two configurations

6. Create a second configuration. Creating it also activates it:

   ```bash
   gcloud config configurations create lab-alt
   gcloud config set project PROJECT_ID
   gcloud config set compute/region europe-west1
   gcloud config set account YOUR_EMAIL
   ```

7. List the configurations and switch back:

   ```bash
   gcloud config configurations list
   gcloud config configurations activate default
   ```

   The list shows `default` and `lab-alt`, with `IS_ACTIVE` set to `True` on the active one. In Cloud Shell, the default configuration may be named `cloudshell-NNNN` instead of `default`; activate that one.

## List zones and enable an API

8. List the zones in your region, one per line:

   ```bash
   gcloud compute zones list --filter="region:us-central1" --format="value(name)"
   ```

   If Compute Engine isn't enabled yet, gcloud offers to enable it; answer `y`. You should see names such as `us-central1-a` and `us-central1-b`.
9. Enable the Compute Engine API and confirm it:

   ```bash
   gcloud services enable compute.googleapis.com
   gcloud services list --enabled --filter="name:compute"
   ```

   The list shows `compute.googleapis.com` with the title **Compute Engine API**.

## Check your work

- `gcloud config configurations list` shows two configurations.
- The budget `ace-lab-budget` exists in **Billing > Budgets & alerts**.
- The Compute Engine API is listed as enabled.

## Clean up

Keep the project and the budget: later labs use them. Delete the extra configuration (it can't be the active one); activate your original configuration first, `default` or `cloudshell-NNNN`:

```bash
gcloud config configurations activate default
gcloud config configurations delete lab-alt
```
