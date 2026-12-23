# AWS cost management tools: Cost Explorer, Budgets, Cost and Usage Report and tags

An AWS invoice tells you the total, not the story. To know which team, project or service caused a change, what next month will cost, and to be warned before a limit is passed, you need the cost management tools in the **AWS Billing and Cost Management** console, plus a tagging habit.

## Cost allocation tags

- **User-defined tags**: key-value pairs you add to resources, such as `team = payments`, `project = checkout`, `environment = production`.
- **AWS-generated tags**: added by AWS, such as `aws:createdBy`, which records who created a resource.
- Tags appear in cost tools only after you **activate** them as cost allocation tags in the Billing and Cost Management console (in AWS Organizations, from the management account). It can take up to a day for them to appear.
- Activation applies from then on by default; the management account can request a **backfill** to apply the tag to up to the previous 12 months of cost data (only for resources that already carried the tag).
- Keep the set small and consistent; enforce it with **tag policies** in AWS Organizations, AWS Config rules, or infrastructure as code. Untagged resources show as "No tag key".

## AWS Cost Explorer

- Interactive charts of cost and usage by **service**, **linked account**, **Region**, **tag**, **cost category** and more, daily or monthly.
- **Forecasts** of future spend based on past usage.
- **Savings Plans** and **Reserved Instance** recommendations, plus utilization and coverage reports for existing commitments.
- **Right-sizing recommendations** for EC2 instances (AWS Compute Optimizer gives deeper recommendations).

## AWS Budgets

| Budget type | Tracks |
|---|---|
| Cost budget | Spend against an amount (monthly, quarterly, yearly) |
| Usage budget | Usage of a service, such as instance hours or GB stored |
| Savings Plans / RI utilization | How much of your commitment you are using |
| Savings Plans / RI coverage | How much eligible usage your commitments cover |

- **Alerts** on actual or **forecast** values, as an amount or a percentage, by email or Amazon SNS (and from there to chat tools).
- **Budget actions** can apply an IAM policy or a service control policy, or stop EC2 or RDS instances, automatically or after approval.

## AWS Cost and Usage Report (CUR)

- The most detailed billing data: line items per resource and per hour (or day), with pricing, discounts, credits and your activated tags.
- Created through **Data Exports** as **CUR 2.0**, delivered to an S3 bucket in Parquet or CSV. (Data Exports also offers other formats, such as FOCUS; check the documentation.)
- Query with **Amazon Athena**, load into Amazon Redshift, or visualize with Amazon Quick for custom reports and chargeback.

## Organizations: consolidated billing and cost categories

- **Consolidated billing**: one bill for all accounts in an organization; usage is combined for volume pricing tiers, and Savings Plans and Reserved Instance discounts can be shared across accounts.
- **Cost categories**: rules that map accounts, tags, services and other dimensions into business groups (for example one per department), usable in Cost Explorer, Budgets and CUR.

## AWS Cost Anomaly Detection

- Uses machine learning to learn normal spend patterns and flag unusual increases, by service, account, cost category or tag.
- Sends alerts (individually, daily or weekly summaries) with a root-cause analysis, so a forgotten resource is caught in days, not at month end.

## Worked example

A company with accounts in AWS Organizations:

1. Activates the `team` and `environment` tags; a tag policy requires them.
2. Creates cost categories: one per department.
3. Uses Cost Explorer grouped by `team` to find that the data team's spend grew on Amazon EMR.
4. Sets a monthly cost budget per team with an alert at 80% of the **forecast**, sent to each team's SNS topic.
5. Exports CUR 2.0 to S3 and queries it with Athena for monthly chargeback.
6. Turns on Cost Anomaly Detection for each linked account.

## Try it

1. Open **Billing and Cost Management > Cost Explorer** and group the last three months by **Service**.
2. Open **Budgets > Create budget**, choose a **Cost budget** with a small monthly amount, and add an alert at 80% of **forecasted** cost to your email.
3. Open **Cost allocation tags** and see which tags are available to activate.
4. Clean up: delete the budget if you don't want to keep it. (Budgets has a free allowance; check the current pricing page.)

## Exam tips

- Questions about "alert when forecast spend exceeds a threshold" point to AWS Budgets, not Cost Explorer.
- "Most detailed billing data" or "query billing data with SQL" points to the Cost and Usage Report with Athena.
- "Allocate costs to teams or projects" points to cost allocation tags, which must be activated.
- "Detect unexpected spend increases automatically" points to Cost Anomaly Detection.
- "Recommendations for Savings Plans or Reserved Instances" points to Cost Explorer.

## Key terms

- **Cost allocation tag**: an activated tag used to group costs.
- **Forecast**: projected spend based on past usage.
- **Budget action**: an automatic response when a budget threshold is crossed.
- **CUR 2.0**: the current Cost and Usage Report format, delivered by Data Exports.
- **Consolidated billing**: one bill for every account in an organization.
