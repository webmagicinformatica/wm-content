# Lab: Clean up and delete your lab project

**Goal**: list everything left in your lab project, delete the pieces you know about, then shut the project down so nothing in it can cost money again.

**Where and cost**: your lab project, in Cloud Shell and the Google Cloud console. About 10 minutes. Nothing here costs money; it stops any remaining charges.

**Before you start**

- Continue in Cloud Shell with your lab project. Run `echo $PROJECT_ID` and check it prints your **lab** project ID. Everything in that project will be deleted, so make sure it isn't a project you use for anything else.
- You need the Owner role on the project, which you have as its creator.

## 1. List what is left

1. Enable the Cloud Asset API, then search all resources in the project:

   ```bash
   gcloud services enable cloudasset.googleapis.com
   gcloud asset search-all-resources --scope=projects/$PROJECT_ID \
     --format="table(assetType,displayName,location)"
   ```

   The table lists one row per resource: its type (for example `iam.googleapis.com/ServiceAccount` or `artifactregistry.googleapis.com/Repository`), its name and its location. Expect `app-sa`, the default service accounts, the `default` network and its firewall rules, enabled services, and anything an earlier lab left. If the command reports that the API isn't ready, wait a minute and run it again.
2. Narrow it to the types that can cost money:

   ```bash
   gcloud asset search-all-resources --scope=projects/$PROJECT_ID \
     --asset-types="compute.googleapis.com/Instance,compute.googleapis.com/Disk,compute.googleapis.com/Address,compute.googleapis.com/ForwardingRule,storage.googleapis.com/Bucket,run.googleapis.com/Service,container.googleapis.com/Cluster,artifactregistry.googleapis.com/Repository,bigquery.googleapis.com/Dataset" \
     --format="table(assetType,displayName,location)"
   ```

   Expect the Artifact Registry repositories `cloud-run-source-deploy` and `gcf-artifacts`, buckets Google created for builds and source deploys (names ending in `_cloudbuild`, or starting with `gcf-v2-` or `run-sources-`), and perhaps the `billing_export` dataset. That's normal: deleting the project removes them all. Anything else, such as a VM, a disk or a cluster, is something an earlier lab missed.
3. The console shows the same list under **IAM & Admin > Asset Inventory**, on the **Resource** tab. Filter by **Resource type** to narrow it.

## 2. Delete app-sa and other leftovers

Deleting the project removes everything in it, but deleting what you know about first is a good habit: it stops charges straight away and confirms you know what you built.

1. Delete the service account you've used since the IAM lab:

   ```bash
   gcloud iam service-accounts delete app-sa@$PROJECT_ID.iam.gserviceaccount.com --quiet
   ```

   It prints `deleted service account [app-sa@...]`.
2. Delete the Artifact Registry repositories that the source deploy and the function deploy created, if your list shows them:

   ```bash
   gcloud artifacts repositories list --location=us-central1
   gcloud artifacts repositories delete cloud-run-source-deploy --location=us-central1 --quiet
   gcloud artifacts repositories delete gcf-artifacts --location=us-central1 --quiet
   ```

   The list shows each repository's name and format; each delete prints `Deleted repository`. Skip a delete if that repository isn't listed.
3. Delete anything else the search showed: for example a VM with `gcloud compute instances delete NAME --zone=$ZONE`, a bucket with `gcloud storage rm --recursive gs://NAME`, or a reserved address with `gcloud compute addresses delete NAME --global`.
4. If you set up the billing export, open **Billing > Billing export** and turn off the **BigQuery export** for this project's dataset, so it doesn't fail after the project is gone. Then run `bq rm -r -f billing_export`.

## 3. Delete the project

1. Delete it:

   ```bash
   gcloud projects delete $PROJECT_ID
   ```

   gcloud warns that the project and all its resources will be shut down and asks you to confirm. Answer `Y`. It prints that the project was deleted and that you can undo it with `gcloud projects undelete` for a limited time.
2. Check its state:

   ```bash
   gcloud projects describe $PROJECT_ID
   ```

   The output includes `lifecycleState: DELETE_REQUESTED`. The project is shut down now and is removed for good after about 30 days; until then you can restore it.
3. In the console, the same is **IAM & Admin > Settings > Shut down**, where you type the project ID to confirm. **IAM & Admin > Manage resources** lists the project as pending deletion.
4. Clear the deleted project from your gcloud settings, so later commands don't target it:

   ```bash
   gcloud config unset project
   ```

   It prints `Unset property [core/project]`. You can also remove the three `export` lines you added to `~/.bashrc` in the first lab.

## 4. Decide about the budget and check billing

1. Open **Billing > Budgets & alerts**. The `gcf-lab-budget` budget was scoped to the deleted project. Either delete it (select it, then **Delete**), or edit its **Scope** to cover your next project and keep it.
2. Tomorrow, open **Billing > Reports**, set the range to the last 7 days and group by **Project**. Charges for the lab project should stop after today. Small charges can appear a day late, because usage is reported with a delay.

## Check your work

- `gcloud projects describe $PROJECT_ID` shows `lifecycleState: DELETE_REQUESTED`. In a new Cloud Shell session, type your project ID in place of `$PROJECT_ID`, because the variable now comes out empty.

## Clean up

Nothing left: the project is scheduled for deletion, and you can restore it within about 30 days with `gcloud projects undelete` followed by the project ID. Keep the budget only if you re-scoped it to another project.
