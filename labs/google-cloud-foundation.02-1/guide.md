# Lab: Explore your costs, export billing data and check quotas

**Goal**: read your lab project's costs in Billing reports, send detailed billing data to BigQuery, label the project for reporting, price a VM three ways, and find a regional quota.

**Where and cost**: your lab project, in the Google Cloud console and Cloud Shell. About 20 minutes. Nothing here costs money: an empty BigQuery dataset is free, and the export adds only a few small tables.

**Before you start**

- Continue in Cloud Shell with the lab project from the previous lab. Run `echo $PROJECT_ID` to check your variables are loaded.
- The billing export needs the **Billing Account Administrator** role on the billing account. If you're on the free trial with your own account, you have it. If someone else manages billing, read those steps and skip ahead.

## Read Billing reports

1. Open **Billing > Reports** from the navigation menu and select your billing account if asked.
2. Set the time range to **Current month**.
3. In the filters on the right, set **Group by** to **Service**. The chart shows cost per service; a new project may show nothing yet, which is a good sign.
4. Change **Group by** to **Project** and find your lab project.
5. Open **Billing > Cost breakdown**. It shows the path from usage cost to the final amount: savings, then **credits** such as free trial or promotional credits, then the total you pay.

## Export billing data to BigQuery

1. In Cloud Shell, create the dataset that will receive the export:

   ```bash
   gcloud services enable bigquery.googleapis.com
   bq --location=US mk --dataset $PROJECT_ID:billing_export
   ```

   `bq` prints `Dataset 'gcf-lab-ab:billing_export' successfully created.`
2. In the console, open **Billing > Billing export**, on the **BigQuery export** tab.
3. Under **Standard usage cost**, choose **Edit settings**. Project: your lab project. Dataset: `billing_export`. Choose **Save**.
4. The status changes to **Enabled**. Google Cloud creates the table `gcp_billing_export_v1_...` and fills it over the next day; data arrives a few times a day, not in real time.

In practice you'd keep the export in a separate, long-lived billing project, not a lab project. Here it shows how the setting works.

## Label the project

Labels appear as columns in the export and as filters in reports.

```bash
gcloud alpha projects update $PROJECT_ID --update-labels=env=lab,team=learning
gcloud projects describe $PROJECT_ID --format="value(labels)"
```

The second command prints `env=lab;team=learning`. Costs from now on carry these labels, so the **Labels** filter in Reports, or a query on the export that uses `UNNEST(project.labels) AS l WHERE l.key = 'team'`, can group spending by team. Project labels are in the export's `project.labels` column; the `labels` column holds labels on individual resources such as VMs. Labels aren't applied to costs from before you added them.

## Price a VM three ways

1. Open the **Google Cloud Pricing Calculator** (search for "Google Cloud pricing calculator").
2. Choose **Add to estimate > Compute Engine**.
3. Set: 1 instance, Linux (free OS), **Machine type** `e2-medium`, **Region** `us-central1` (Iowa), 730 hours per month, **Provisioning model** Regular. Note the monthly price.
4. Change **Provisioning model** to **Spot** and note the price: it's much lower, but the VM can be stopped at any time.
5. Change back to **Regular** and set **Committed use discount** to **1 year**. Note the third price.

You now have three prices for the same machine: on-demand, Spot and a 1-year commitment. Sustained use discounts don't apply to E2 machine types, so the on-demand price is the full rate.

## Find your CPU quota

1. In the console, open **IAM & Admin > Quotas & system limits**.
2. In the filter, type `CPUs` and choose the **CPUs** metric, then filter on **region: us-central1**. Note the value and current usage.
3. In Cloud Shell, read the same quota:

   ```bash
   gcloud compute regions describe us-central1 --flatten=quotas \
     --filter="quotas.metric=CPUS" \
     --format="table(quotas.metric,quotas.limit,quotas.usage)"
   ```

   The table shows `CPUS`, the limit (for example `24.0` on a new account) and the usage, `0.0` if no VMs are running.

If a later lab ever fails with a quota error, this is where you check the limit and, from the console page, request an increase.

## Check your work

- **Billing > Billing export** shows **Standard usage cost** enabled to the `billing_export` dataset (or you've read the steps because you don't manage billing).
- Your calculator estimate shows three monthly prices: Regular, Spot and 1-year committed.
- You can say what your regional CPU quota is in `us-central1`.

## Clean up

Nothing here costs money: the dataset is free while it's empty or small. Keep the export, the labels and the lab project for the next lab; the last lab deletes the project. If you later delete the project, also turn off the billing export in **Billing > Billing export**.
