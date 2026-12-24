# Lab: Set a budget, read a billing report and estimate a workload

**Goal:** put cost controls on your project, read where money goes, and estimate a workload with the pricing calculator.

**Where and cost:** your own Google Cloud project with the free trial or billing, in the Google Cloud console, plus the public pricing calculator. Nothing in this lab costs money. About 25 minutes.

**Before you start**

Continue in your trial project from the earlier labs, and have your migration table from the six Rs lab open.

## Create or open a budget

1. Open the navigation menu > **Billing** > **Budgets and alerts**.
2. If you already created the `cdl-labs` budget, open it and check its settings. Otherwise select **Create budget**:
   - **Name:** `cdl-labs`
   - **Scope:** your project
   - **Amount:** a small **Specified amount**
   - **Actions:** threshold rules at **50%**, **90%** and **100%** of actual spend, with email alerts on.
3. Select **Finish** or **Save**.

Remember: a budget alerts you; it doesn't stop resources or spending by itself.

## Read a billing report

1. Go to **Billing** > **Reports**.
2. Set the time range to the current month (or since you started the labs).
3. In the **Group by** filter, choose **Service**. Note which services, if any, have cost money, and how much. With the free tier and the free trial credit, many lines may show zero or be covered by credits.
4. Change **Group by** to **Project**. In a real organisation, this shows which team or application spends what.
5. Note what you find in one or two lines.

## Estimate a workload

1. Open the pricing calculator at **cloud.google.com/products/calculator**.
2. Pick one workload from your migration table, for example the customer website and its database.
3. Select **Add to estimate** and add:
   - **Cloud SQL**: a small instance in a region near you, with a small amount of storage.
   - **Cloud Run**: a service with a modest number of requests per month.
   - **Compute Engine**: one small VM for a batch job that runs each night.
4. Note the **total estimated monthly cost**. Prices change, so treat the number as an estimate for comparison only.
5. Save the estimate: use the calculator's **Share** option (or copy the page link) and paste the link into your notes.

## Change one choice and compare

Change **one** setting and note how the estimate moves:

- a different **region**,
- a **committed use discount** (for example a one-year commitment, if offered for the service), or
- for a Compute Engine VM, a **Spot VM** instead of a standard VM.

Write the before and after totals and one sentence on why the change made sense, or didn't, for this workload. For example, a committed use discount suits steady, predictable workloads; Spot VMs suit work that can be stopped and restarted.

## Write a cost plan

Write a short plan with three parts:

1. **Owner:** who owns the budget for this application, for example the product owner, with finance reviewing monthly.
2. **Labels:** the labels you'd add to resources for cost allocation, for example `team`, `app` and `environment`.
3. **One control:** a quota, an extra alert, or a monthly review of recommendations such as idle or oversized resources.

## Check your work

Your project has a budget with three alerts, you read a billing report, saved an estimate with one change compared, and wrote a short cost plan.

## Clean up

Keep the budget for later labs, or shut down the project if you are done (**IAM and Admin** > **Settings** > **Shut down**). The pricing calculator estimate creates nothing in your project; you can keep its link in your notes.
