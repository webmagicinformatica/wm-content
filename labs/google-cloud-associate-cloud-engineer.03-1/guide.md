# Lab: Check quotas, search your assets and export billing data

**Goal:** read your project's quotas, find resources and Owner bindings with Cloud Asset Inventory, and start a billing export to BigQuery.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 25 minutes. Nothing here costs money; the billing export dataset stores very little data.

**Before you start:** use the project and gcloud defaults from the first lab. Billing export needs the Billing Account Administrator role on the billing account (you have it on your own trial account).

## Read your quotas

1. In Cloud Shell, list the Compute Engine quotas for your region:

   ```bash
   gcloud compute regions describe us-central1 \
     --flatten="quotas[]" \
     --format="table(quotas.metric,quotas.limit,quotas.usage)"
   ```

   Find the rows `CPUS` and `IN_USE_ADDRESSES`. The limit is your quota; the usage is what you use now.
2. In the console, go to **IAM & Admin > Quotas & system limits**.
   - In the filter, choose **Service: Compute Engine API**, then type `CPUs`.
   - Select the row for your region and select **Edit quotas** (or **Edit**). The request form opens with a new value field and a justification.
   - Select **Cancel**. Don't send the request.

## Search your assets

3. Enable the Cloud Asset API and search the project's resources:

   ```bash
   gcloud services enable cloudasset.googleapis.com
   gcloud asset search-all-resources \
     --scope=projects/$(gcloud config get-value project) \
     --format="table(assetType,name)"
   ```

   You'll see assets such as the project, service accounts and any default network. A new API can take a minute before results appear.
4. Find who holds the Owner role:

   ```bash
   gcloud asset search-all-iam-policies \
     --scope=projects/$(gcloud config get-value project) \
     --query="policy:roles/owner"
   ```

   The result shows the project's policy with your account as a member of `roles/owner`.

## Export billing data

5. Create a dataset for the export in the same project:

   ```bash
   bq --location=US mk --dataset billing_export
   ```

6. In the console, go to **Billing > Billing export**, on the **BigQuery export** tab.
   - Under **Standard usage cost**, select **Edit settings**.
   - Project: `ace-lab`. Dataset: `billing_export`. Select **Save**.
   - The page shows the dataset as the destination. Data starts arriving within about a day; a multi-region dataset like this one also gets the current and previous month.

## Ask Gemini Cloud Assist

7. Open the **Gemini** panel from the console's top bar (the spark icon). If prompted, enable Gemini Cloud Assist for the project.
8. Ask: `Which APIs are enabled in this project?`
9. Compare its answer with the command line:

   ```bash
   gcloud services list --enabled --format="value(config.title)"
   ```

   AI answers can be incomplete, so the gcloud list is the source of truth.

## Check your work

- You can name your CPU quota for the region.
- The asset search lists your resources, and the Owner search shows your account.
- **Billing > Billing export** shows `billing_export` as the standard usage cost destination.

## Clean up

Keep the billing export: it costs almost nothing and later lessons use it. Nothing else was created.
