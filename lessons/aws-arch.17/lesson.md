# Cost allocation at scale: tag policies, cost categories, split cost allocation and chargeback

The monthly AWS bill arrives for an organization with two hundred accounts. The chief financial officer asks a simple question: how much does each business unit spend, and why did it rise last month? Half the resources have no owner tag, a shared Kubernetes cluster serves eight teams, and a new AI assistant has quietly become a large line item. Cost allocation is the design work that makes that question easy to answer.

## A tagging strategy

Keep the required tags few and well defined. A common set:

| Tag key | Example values | Used for |
|---|---|---|
| `cost-center` | `cc-1001` | Chargeback to finance codes |
| `project` | `checkout` | Showback per product |
| `environment` | `prod`, `dev` | Separating production from the rest |
| `owner` | `team-payments` | Who to ask about a resource |

Decide the exact spelling of keys and values, because `Prod`, `prod` and `production` are three different values to the bill. Then **activate** the keys as **cost allocation tags** in the Billing and Cost Management console of the management account. Tags show up in cost data only after activation; check the current documentation for how far back data can be filled in.

## Enforcing tags

No single control does everything, so combine three:

- **Tag policies** in AWS Organizations standardize keys and allowed values, and can block tagging operations with non-compliant values for chosen resource types. On their own they don't stop console or API calls that omit a tag; their required-tag-key setting can block CloudFormation, Terraform and Pulumi deployments that miss one.
- **Service control policies (SCPs)** can deny creating a resource when a required tag is missing from the request, using a `Null` condition on `aws:RequestTag/<key>`.
- The **AWS Config** managed rule `required-tags` finds existing resources that lack the tags, so you can fix what was created before the rules existed.

Accounts are also a strong allocation boundary: a resource in the payments team's account belongs to that team even without a tag.

## AWS Cost Categories

**AWS Cost Categories** group costs into the structure your business uses. Rules can match **accounts, tags, services, charge types** or other cost categories. For example, a "Business unit" category maps twenty accounts to *Retail*, fifteen to *Banking*, and anything tagged `project=shared-data` to *Data platform*.

**Split charges** share a common cost across categories. You choose to split **evenly**, **proportionally** to each category's own spend, or by **fixed** percentages. This is how the cost of a shared networking account or support plan reaches the teams that benefit. Cost categories then appear as a dimension in Cost Explorer, AWS Budgets and the cost and usage report.

## Shared containers and AI

- **Split cost allocation data** for **Amazon ECS** and **Amazon EKS** breaks the cost of shared instances down to each task or pod, based on the CPU and memory it reserves and uses. You turn it on in the cost management preferences, and the detail appears in your cost and usage data, where it can be grouped by the tags on tasks and pods.
- **Amazon Bedrock**: give each team or application its own **application inference profile** with cost allocation tags, so token spend is allocated per team. Amazon CloudWatch metrics for Bedrock, such as input and output token counts, show usage in near real time.

## Reporting and alerts

- **AWS Cost Explorer** for quick, interactive views by tag, account and cost category.
- **AWS Data Exports** delivers **CUR 2.0** (the Cost and Usage Report) to Amazon S3 in Parquet. Query it with **Amazon Athena** and build **showback** dashboards on top.
- **AWS Budgets** alerts on actual or forecast spend, and **budget actions** can apply an IAM policy or SCP, or stop chosen EC2 or RDS instances, with or without approval.
- **AWS Cost Anomaly Detection** uses machine learning to spot unusual spend by service, account, cost category or tag, and alerts through email or Amazon SNS.

**Showback** reports costs to teams for awareness. **Chargeback** moves the money: each team's budget is actually charged. Chargeback only works when teams trust the numbers, so tags and categories come first.

## Worked example

An insurer with 200 accounts:

1. Required tags: `cost-center`, `project`, `environment`, `owner`, activated as cost allocation tags.
2. A tag policy fixes allowed `environment` values; an SCP denies `ec2:RunInstances` without `cost-center`; the `required-tags` rule reports old resources.
3. A "Business unit" cost category maps accounts; split charges share the network account proportionally.
4. Split cost allocation data allocates the shared EKS cluster per namespace tag.
5. Each team calls Bedrock through its own tagged inference profile.
6. The SCP below is tested in a sandbox account, then attached to the OUs that hold workload accounts.
7. CUR 2.0 lands in S3; Athena views feed a monthly chargeback report; Cost Anomaly Detection alerts each business unit.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "DenyUntaggedInstances",
    "Effect": "Deny",
    "Action": "ec2:RunInstances",
    "Resource": "arn:aws:ec2:*:*:instance/*",
    "Condition": { "Null": { "aws:RequestTag/cost-center": "true" } }
  }]
}
```

## Try it

1. Sign in to the management account (or a standalone account) and open **Billing and Cost Management > Cost categories > Create cost category**.
2. Name it `demo-business-unit`, add one rule that maps your account ID to the value `Platform`, and create it.
3. Open **Cost allocation tags** and look at which user-defined and AWS-generated tags are active. Change nothing.
4. Clean up: delete the `demo-business-unit` cost category.

## Exam tips

- "Must not create resources without a cost-center tag" points to an **SCP** with `aws:RequestTag`; standard values point to **tag policies**.
- Grouping accounts and tags into business units, and sharing common costs, points to **Cost Categories with split charges**.
- Cost per task or pod on shared clusters points to **split cost allocation data**.
- Detailed, queryable billing data points to **Data Exports (CUR 2.0) and Athena**; unexpected spikes point to **Cost Anomaly Detection**.

## Key terms

- **Cost allocation tag:** an activated tag key that appears in billing data.
- **Cost category:** a rule-based grouping of costs into business dimensions.
- **Split charge:** a rule that shares one cost across several categories.
- **Showback / chargeback:** reporting costs to teams, or actually charging them.
