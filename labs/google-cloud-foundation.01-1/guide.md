# Lab: Create your lab project with a budget alert and set up Cloud Shell

**Goal**: create the lab project you'll use for the whole course, protect it with a budget alert, and set up Cloud Shell and gcloud so every later lab starts in seconds.

**Where and cost**: your own Google Cloud account, in the Google Cloud console and Cloud Shell. About 20 minutes. Nothing in this lab costs money: projects, budgets, labels and enabling APIs are free.

**Before you start**

- Sign in at **console.cloud.google.com** with your Google account. If you don't have a billing account yet, start the free trial when the console offers it; it asks for a card but doesn't charge it during the trial.
- Pick your initials and a short number, for example `ab42`. Project IDs are unique across all of Google Cloud, so `gcf-lab-ab` may already be taken; `gcf-lab-ab42` is more likely to be free. The guides write `gcf-lab-ab`; use your own ID everywhere.

## Create the project and link billing

1. In the console, open the project picker at the top of the page and choose **New project**.
2. Project name: `gcf-lab-ab`. Check that the **Project ID** under the name is the one you want (click **Edit** to change it). Location: your organization or **No organization**. Choose **Create**.
3. When it's ready, select the project in the project picker.
4. Open **Billing** from the navigation menu. If the project isn't linked, choose **Link a billing account** and pick your billing account or free trial.

## Create a budget with alerts

1. Go to **Billing > Budgets & alerts > Create budget**.
2. Name: `gcf-lab-budget`. Under **Scope**, set **Projects** to your lab project only.
3. Under **Credits**, clear **Promotions and others**, so the budget tracks real cost even while trial credit pays the bill. Choose **Next**.
4. **Budget type**: Specified amount. **Target amount**: a small amount, for example `10` in US dollars or `500` in rupees. Choose **Next**.
5. **Threshold rules**: 50%, 90% and 100% of actual spend. Keep **Email alerts to billing admins and users** on. Choose **Finish**.

A budget sends alerts; it doesn't stop spending. That's why every lab ends with a clean-up.

## Set up Cloud Shell

1. Click the **Activate Cloud Shell** icon (`>_`) at the top right of the console. A terminal opens at the bottom of the page.
2. Set the project and the default location. Replace `gcf-lab-ab` with your project ID:

   ```bash
   gcloud config set project gcf-lab-ab
   gcloud config set compute/region us-central1
   gcloud config set compute/zone us-central1-a
   ```

   If Cloud Shell asks to authorise gcloud, choose **Authorize**. Each command prints `Updated property`.
3. Save the values for later labs. Cloud Shell keeps your home directory between sessions, but not gcloud's settings, so `~/.bashrc` sets them again each time Cloud Shell starts. Replace `gcf-lab-ab` with your project ID:

   ```bash
   cat >> ~/.bashrc <<'VARS'
   export PROJECT_ID=gcf-lab-ab
   export REGION=us-central1
   export ZONE=us-central1-a
   gcloud config set project $PROJECT_ID --quiet >/dev/null 2>&1
   gcloud config set compute/region $REGION --quiet >/dev/null 2>&1
   gcloud config set compute/zone $ZONE --quiet >/dev/null 2>&1
   VARS
   source ~/.bashrc
   echo $PROJECT_ID $REGION $ZONE
   ```

   The last command prints your project ID, `us-central1` and `us-central1-a`. Later labs also pass `--region` and `--zone` explicitly, so they work even if a setting is lost.

## Enable the APIs you'll need

```bash
gcloud services enable compute.googleapis.com cloudresourcemanager.googleapis.com iam.googleapis.com
gcloud services list --enabled
```

Enabling takes up to a minute and ends with `Operation ... finished successfully`. The list includes `compute.googleapis.com`. In the console, the same list is at **APIs & Services > Enabled APIs & services**.

## Explore locations, filters and formats

1. List the zones in your region:

   ```bash
   gcloud compute zones list --filter="region:us-central1" --format="table(name,status)"
   ```

   You'll see `us-central1-a`, `-b`, `-c` and `-f`, each `UP`.
2. Compare two machine types:

   ```bash
   gcloud compute machine-types list --zones=us-central1-a \
     --filter="name~'^e2-(micro|medium)$'" --format="table(name,guestCpus,memoryMb)"
   ```

   `e2-micro` shows 2 vCPUs (shared) and 1,024 MB; `e2-medium` shows 2 and 4,096 MB.
3. Add a label to the project, then check it:

   ```bash
   gcloud alpha projects update $PROJECT_ID --update-labels=env=lab
   gcloud projects describe $PROJECT_ID --format="value(labels)"
   ```

   Project labels are set with the `alpha` command group; if Cloud Shell offers to install it, answer `Y`. The second command prints `env=lab`. In the console, labels are under **IAM & Admin > Labels**, where you can add the same label instead.

## Use a second gcloud configuration

Configurations let you keep separate settings, for example for work and for labs.

```bash
export ORIG=$(gcloud config configurations list --filter=is_active:true --format="value(name)")
echo $ORIG
gcloud config configurations create lab-alt
gcloud config configurations list
gcloud config configurations activate $ORIG
gcloud config list
```

The first two commands save and print the name of the configuration you're using, usually `default`. Creating `lab-alt` activates it, so `list` shows it with `IS_ACTIVE` set to `True`. After you activate the original one again, `gcloud config list` shows your project, region and zone.

## Check your work

- `gcloud config list` shows your lab project, `compute/region = us-central1` and `compute/zone = us-central1-a`.
- `gcloud services list --enabled` lists `compute.googleapis.com`.
- The budget `gcf-lab-budget` appears under **Billing > Budgets & alerts**.
- `gcloud projects describe $PROJECT_ID` shows the label `env=lab`.

## Clean up

Delete the extra configuration (you can't delete the active one, so make sure the original one is active first):

```bash
gcloud config configurations delete lab-alt --quiet
```

Keep the lab project, the budget and your `~/.bashrc` settings: every later lab uses them, and the last lab deletes the project.
