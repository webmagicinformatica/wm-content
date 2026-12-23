# Lab: Estimate a workload and watch your spending

**Goal:** estimate a small workload in AWS Pricing Calculator, compare On-Demand with a Savings Plan, see how data transfer adds to the bill, and then look at your real spending in the Billing console and Cost Explorer.

**Where and cost:** AWS Pricing Calculator in your browser (no sign-in needed) and your own AWS account's Billing and Cost Management console. About 20 minutes. Estimates and viewing billing data are free.

**Before you start:** sign in to the console as your admin identity. If billing pages say access is denied, sign in as root once and turn on **IAM user and role access to Billing information** on the **Account** page (see the first lab).

## 1. Estimate two EC2 instances

1. Open AWS Pricing Calculator at `calculator.aws` and choose **Create estimate**.
2. Search for `Amazon EC2` and choose **Configure**.
3. **Location type**: **Region**, **Region**: **US East (N. Virginia)**.
4. **Description**: `Web servers On-Demand`.
5. **Operating system**: **Linux**. **Workload**: **Constant usage**, **Number of instances**: `2`.
6. **EC2 instance specifications**: search for a small general purpose type, for example `t3.small`, and select it.
7. **Pricing strategy**: **On-Demand**. Keep **Usage**: 100% utilised per month.
8. Leave the storage defaults and choose **Save and add service**.

Note the **monthly cost** shown for this line.

## 2. Compare with a Savings Plan

1. In **My estimate**, open the **Actions** menu for the EC2 line and choose **Duplicate**.
2. Edit the copy. **Description**: `Web servers Savings Plan`.
3. **Pricing strategy**: **Compute Savings Plans**, **1 year**, **No upfront**.
4. Choose **Update** (or **Save and view summary**).

Compare the two monthly costs. The Savings Plan line is lower because you commit to a steady amount of compute spend for a year.

## 3. Add S3 storage and data transfer

1. Choose **Add service**, search for `Amazon S3`, and choose **Configure**.
2. Region **US East (N. Virginia)**. Under **S3 Standard**: **S3 Standard storage** `100` GB per month. Leave the request fields at 0.
3. Find **Data Transfer**. Set **Inbound Data Transfer** to `10` GB from **Internet** and **Outbound Data Transfer** to `10` GB to **Internet**.
4. Choose **Save and add service**.

Look at the S3 line's breakdown: storage has a cost, inbound transfer is free, and outbound transfer is charged after the monthly free allowance.

## 4. Save and share the estimate

1. Choose **Save and share** (in **My estimate**), then **Agree and continue**.
2. Copy the **public share link**. Anyone with the link can see the estimate, so share it only with people who should.
3. Optional: choose **Export** to download a CSV or PDF.

## 5. Look at your real spending

1. In the console, open **Billing and Cost Management**.
2. On the **Home** page, look at **Cost summary** and the **month-to-date** cost.
3. Choose **Bills** and open the current month: charges are grouped by **service** and Region. After the earlier labs you may see a few cents, or nothing if credits covered it.
4. Choose **Cost Explorer**. Set the date range to **Last month** (or the last 3 months), **Granularity**: **Monthly**, **Group by**: **Service**. Read the bar chart and table.

If Cost Explorer is new for your account, it can take up to a day to show data after you first open it.

## 6. Tags and budgets

1. Choose **Cost allocation tags**. Under **User-defined cost allocation tags**, look for tag keys such as `project` from the CloudFormation lab. A key appears only after a tagged resource has existed; activating it makes it usable for grouping costs (it takes up to 24 hours to take effect). You don't need to activate it.
2. Choose **Budgets** and open `clf-monthly` from the first lab. Read the current and forecasted spend against the US$10 limit and the two alerts.

Remember the split: **Cost Explorer** shows and forecasts spend; **Budgets** sends alerts.

## Check your work

- You have a saved estimate with an On-Demand line and a Savings Plan line, and its share link.
- You've seen last month's costs grouped by service in Cost Explorer.

## Clean up

Nothing to clean up: estimates and billing views create no resources. Keep the budget `clf-monthly`.
