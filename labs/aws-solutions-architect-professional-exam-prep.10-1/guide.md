# Lab: Cost allocation tags, a cost category and a team budget

## Goal

Tag resources by cost center, activate the tag for billing, group costs into teams with a cost category, and give one team its own budget with a forecast alert.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell.
- About 25 minutes.
- Cost: nothing. Tags, cost allocation tags, cost categories and budgets without actions have no charge (check the AWS Budgets pricing page).

## Before you start

- Sign in as your admin identity in **us-east-1**. In an organization, cost allocation tags and cost categories are managed in the management (payer) account; if you can't open those pages, read along and do steps 1 and 5.
- New tags and categories take up to 24 hours to show in billing data, so some results appear tomorrow.

## Step 1: Tag two resources

Use any two resources you already have, or create two cheap ones in CloudShell:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws s3api create-bucket --bucket sap-cost-$ACCOUNT
aws s3api put-bucket-tagging --bucket sap-cost-$ACCOUNT \
  --tagging 'TagSet=[{Key=cost-center,Value=research}]'
aws logs create-log-group --log-group-name /sap/cost-demo --tags cost-center=platform
```

The commands print the bucket location and nothing for the log group.

## Step 2: Activate the cost allocation tag

1. Open **Billing and Cost Management > Cost organization > Cost allocation tags**.
2. On **User-defined cost allocation tags**, search for `cost-center`. A brand-new key can take up to 24 hours to appear here.
3. Select it and choose **Activate**. Its status shows **Active** (or pending) and applies to cost data from then on.

## Step 3: Create a cost category

1. Open **Cost organization > Cost categories > Create cost category**.
2. Name: `sap-teams`. Choose **Next**.
3. Rule 1: type **Regular**, value `Research`, dimension **Cost allocation tag**, tag key `cost-center`, values `research`.
4. Set the **Default value** to `Platform`, so every other cost lands there.
5. Skip split charges and choose **Create cost category**.

If `cost-center` isn't offered yet in step 3, finish the other steps and add this rule after the tag shows as **Active**.

The category shows a status of **Processing** while AWS applies it to this month's data.

## Step 4: A budget for the Research team

1. Open **Budgets > Create budget > Customize (advanced) > Cost budget**.
2. Name: `research-monthly`. Period **Monthly**, amount `5`.
3. Budget scope: **Filter specific AWS cost dimensions**. Dimension **Cost category**, category `sap-teams`, value `Research`.
4. Add an alert threshold: `80` % of budgeted amount, trigger **Forecasted**, your email.
5. Create the budget.

A forecasted alert warns before the money is spent, based on the spending trend. On a real team you could add a **budget action** that applies an IAM policy or SCP at a threshold, ideally with approval.

## Step 5: Look in Cost Explorer

Open **Cost Explorer**, set the period to this month, and choose **Group by > Cost category > sap-teams**. New categories fill in over the next day; until then you may see only **Platform** or no data. Come back tomorrow to see both groups.

## Check your work

- `cost-center` is listed as an active (or pending) cost allocation tag.
- `sap-teams` has the Research rule and the Platform default.
- `research-monthly` is filtered to Research with a forecasted 80% alert.

## Clean up

1. Delete the budget `research-monthly` and the cost category `sap-teams`.
2. You can keep the tag active, or deactivate it on the same page.
3. Remove the demo resources if you created them:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws s3 rb s3://sap-cost-$ACCOUNT --force
aws logs delete-log-group --log-group-name /sap/cost-demo
```

None of these features cost anything.
