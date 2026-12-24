# Lab: Price the same small web app in the AWS, Azure and Google Cloud calculators

## Goal

Estimate the monthly cost of one small web application on all three clouds with their public pricing calculators, then see how much a one-year commitment saves. You learn what drives a cloud bill and how to compare like with like.

## Where and cost

- **Where:** any web browser. No cloud account is needed: the calculators are public pages.
- **Time:** about 25 minutes.
- **Cost:** nothing. Calculators create no resources.

## Before you start

Write down the app you will price. Use the same values on every calculator:

| Item | Value |
|---|---|
| Region | One region near you, available on all three (for example Mumbai: AWS Asia Pacific (Mumbai), Azure Central India, Google asia-south1) |
| Virtual machines | 2 small Linux VMs with 2 vCPUs and 4 to 8 GB of memory each, running all month (730 hours) |
| Object storage | 100 GB, standard (hot) class |
| Data out to the internet | 50 GB per month |

The numbers you get will differ by region and change over time. What matters is how the estimate is built.

## 1. AWS Pricing Calculator

1. Open calculator.aws in a browser and select **Create estimate**.
2. Search **Amazon EC2** > **Configure**. Choose your **Region**, operating system **Linux**, number of instances `2`, and an instance type with 2 vCPUs and 4 to 8 GB memory (for example from the general purpose `t3` or `m` families). Usage: 730 hours a month. Pricing model: **On-Demand**. Select **Save and add service**.
3. Search **Amazon S3** > **Configure**. **S3 Standard** storage `100` GB per month. Select **Save and add service**.
4. Add **AWS Data Transfer** (or the data transfer section of the EC2 page): outbound to the internet `50` GB per month.
5. Note the **monthly total** on the estimate summary.

## 2. Azure pricing calculator

6. Open azure.microsoft.com/pricing/calculator.
7. Select **Virtual Machines**. Choose your **Region**, **Linux**, a size with 2 vCPUs and 4 to 8 GB (for example a B-series or D-series size), `2` virtual machines, 730 hours, **Pay as you go**.
8. Add **Storage Accounts**: Block Blob Storage, **Hot** access tier, LRS redundancy, capacity `100` GB.
9. Add **Bandwidth**: data transfer out to the internet `50` GB.
10. Note the **estimated monthly cost** at the bottom.

## 3. Google Cloud Pricing Calculator

11. Open cloud.google.com/products/calculator and select **Add to estimate**.
12. Choose **Compute Engine**. Set **Number of instances** `2`, operating system **Free: Debian, CentOS…** (or another Linux image with no licence charge), a machine type with 2 vCPUs and 4 to 8 GB (for example `e2-standard-2` or `e2-medium`), your **Region**, 730 hours a month, provisioning model **Regular**.
13. Add **Cloud Storage**: **Standard** storage class, your region, `100` GB.
14. Search the calculator for **Networking** (data transfer / internet egress), add it, and enter `50` GB from your region to the internet.
15. Note the **estimated monthly cost**.

## 4. Try a commitment

16. In each calculator, change the VMs to a one-year commitment and note the new total:
    - AWS: change the EC2 **Pricing model** to **Compute Savings Plans** (or EC2 Instance Savings Plans), 1 year, no upfront.
    - Azure: change **Pay as you go** to **1 year savings plan** (or a 1-year reserved instance).
    - Google Cloud: set **Committed use discount** to **1 year**.
17. Write a three-line summary: the three on-demand totals, the three one-year totals, and which item (VMs, storage or data out) is the biggest part of each bill.

## Check your work

You have three monthly estimates for the same app, and a note of how much a one-year commitment saves on each.

## Clean up

Nothing to clean up: calculators create no resources. Each calculator can save or share an estimate link if you want to keep it.
