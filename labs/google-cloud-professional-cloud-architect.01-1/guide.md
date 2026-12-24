# Lab: Set up your lab project, a budget and Cloud Shell for the course

**Goal:** create a project for this course's labs with a budget alert, set up Cloud Shell and gcloud, enable the APIs later labs use, and save the exam guide and case studies.

**Where and cost:** your own Google Cloud account, in the Google Cloud console and Cloud Shell. About 20 minutes. Creating a project, a budget and enabling APIs costs nothing. A free trial account works.

**Before you start:** you need a Google account with a billing account (a free trial is fine) and permission to create projects. If your organisation controls projects, ask an administrator for a project you can use.

## Create the project and budget

1. In the console, open the project picker at the top of the page and select **New project**.
   - Project name: `pca-lab`. Google adds a number to the **Project ID** if `pca-lab` is taken; note the ID it shows.
   - Select **Create**, then switch to the new project in the project picker.
2. Go to **Billing**. If the page says the project has no billing account, select **Link a billing account**, choose yours and select **Set account**.
3. In **Billing**, select **Budgets & alerts**, then **Create budget**.
   - Name: `pca-lab-budget`.
   - **Projects:** select only `pca-lab`. Select **Next**.
   - **Budget type:** Specified amount. **Target amount:** `10` (in your billing currency). Select **Next**.
   - **Threshold rules:** set 50%, 90% and 100% of actual spend.
   - Under notifications, keep **Email alerts to billing admins and users** selected. Select **Finish**.

   A budget sends alerts; it doesn't stop spending. Each lab's clean-up step keeps costs near zero.

## Set up Cloud Shell and gcloud

4. Select **Activate Cloud Shell** (the terminal icon at the top right). When it opens, check the configuration:

   ```bash
   gcloud config list
   ```

   You'll see your account and, usually, the project. If the project is missing or wrong, set it (use your own project ID):

   ```bash
   gcloud config set project pca-lab
   ```

5. Set a default region and zone for later labs:

   ```bash
   gcloud config set compute/region us-central1
   gcloud config set compute/zone us-central1-a
   ```

   You can choose a region closer to you; use the same one in every lab.

## Enable the APIs later labs use

6. Enable five APIs in one command:

   ```bash
   gcloud services enable compute.googleapis.com run.googleapis.com \
     cloudkms.googleapis.com storage.googleapis.com monitoring.googleapis.com
   ```

   It takes a minute and prints `Operation ... finished successfully`.

7. Check them:

   ```bash
   gcloud services list --enabled --format="value(config.name)" | sort
   ```

   The list includes `cloudkms.googleapis.com`, `compute.googleapis.com`, `monitoring.googleapis.com`, `run.googleapis.com` and `storage.googleapis.com`, among others that are on by default.

## Save the exam guide and case studies

8. Open the Professional Cloud Architect page on Google Cloud's certification site (search for "Google Cloud Professional Cloud Architect certification").
   - Download the **exam guide**.
   - Download the four **case studies**: Altostrat Media, Cymbal Retail, EHR Healthcare and KnightMotives Automotive.
   - Save them in one folder; you'll use them in the case-study section.
9. For each case study, write one line: the company, its top business requirement and one product you expect to use. For example: "EHR Healthcare: 99.9% availability for customer apps: regional GKE behind a global load balancer."

## Check your work

- **Billing > Budgets & alerts** shows `pca-lab-budget` with thresholds at 50%, 90% and 100%.
- `gcloud services list --enabled` shows the five APIs.
- You have a one-line note for each of the four case studies.

## Clean up

Keep the project and the budget: later labs use them. Nothing else was created.
