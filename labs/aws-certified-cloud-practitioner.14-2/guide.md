# Lab: Tag resources and track costs with Tag Editor, Cost Explorer and the Free Tier page

**Goal:** tag a few resources by project, find and tag resources in bulk with Tag Editor, group them in a resource group, turn on a cost allocation tag, and use Cost Explorer and the Free Tier page to see where your money (or your credits) goes.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. Tags, Tag Editor, resource groups, cost allocation tags and the Cost Explorer console are free. The two practice resources (an empty S3 bucket and an SNS topic with no messages) cost nothing. Cost Explorer's API is charged per request, so this lab uses the console only.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and open **AWS CloudShell**.

## 1. Create two resources with tags

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=clf-lab-tags-$ACCOUNT
aws s3 mb s3://$BUCKET --region us-east-1
aws s3api put-bucket-tagging --bucket $BUCKET \
  --tagging 'TagSet=[{Key=project,Value=clf-lab},{Key=env,Value=dev}]'
TOPIC=$(aws sns create-topic --name clf-lab-alerts --tags Key=project,Value=clf-lab --query TopicArn --output text)
aws s3api get-bucket-tagging --bucket $BUCKET --output table
```

The table shows the `project` and `env` tags on the bucket. A tag is a key and a value you choose; AWS does nothing with it until you use it to find, control or bill resources.

## 2. Find and tag resources in bulk with Tag Editor

1. Open **Resource Groups & Tag Editor** (search for "Tag Editor"), then choose **Tag Editor** in the left menu.
2. **Regions**: `us-east-1`. **Resource types**: **All supported resource types**. **Tags**: key `project`, value `clf-lab`. Choose **Search resources**.
3. You see the bucket and the topic. Select both and choose **Manage tags of selected resources**.
4. Choose **Add tag**: key `owner`, value your first name. Choose **Review and apply tag changes**, then **Apply changes to all selected**.

Back in CloudShell, check the topic:

```bash
aws sns list-tags-for-resource --resource-arn $TOPIC --output table
```

The topic now has `project` and `owner`. Tag Editor is how teams fix missing tags across many services and Regions at once.

## 3. Group resources by tag

1. In the left menu, choose **Create Resource Group** (under **Resources**, or **Resource Groups** then **Create resource group**).
2. **Group type**: **Tag based**. **Resource types**: **All supported resource types**. **Tags**: `project` = `clf-lab`. Choose **Preview group resources**: you see the bucket and the topic.
3. **Group name**: `clf-lab`. Choose **Create group**.

A resource group lets you view, and in Systems Manager act on, all resources of one project or application together.

## 4. Activate a cost allocation tag

1. Open **Billing and Cost Management**, then **Cost allocation tags**.
2. On **User-defined cost allocation tags**, search for `project`. If it's listed, select it and choose **Activate**. New tag keys can take up to 24 hours to appear here; if `project` isn't listed yet, come back tomorrow.
3. Look at **AWS-generated cost allocation tags** too, for example `aws:createdBy`, which records who created a resource.

After a tag is active, AWS adds it to your billing data from then on (not backwards), so Cost Explorer and budgets can split costs by project. Tag first, activate early.

## 5. Read your costs in Cost Explorer

1. In **Billing and Cost Management**, choose **Cost Explorer**.
2. Set **Date range** to **Month to date**, **Granularity** to **Daily**, and **Group by**: **Service**. The chart shows which services cost something this month (on the free plan, the costs your credits are paying for).
3. Change **Group by** to **Tag** and choose `project` (only after the tag is active and has data, which can take a day). Untagged costs show as **No tag key**.
4. Choose **Usage type** under **Group by** to see the detailed line items, such as hours of a given instance type or GB stored.

## 6. Check the Free Tier and credits

1. In **Billing and Cost Management**, choose **Free Tier**. Read which offers you are using, how much of each monthly allowance is used, and the forecast.
2. If your account is on the free plan, choose **Credits** and read the remaining credit balance and expiry date.

Together with the budget you created in the first lab, this is how you notice a forgotten resource before it costs real money.

## Check your work

- Tag Editor found both resources by the `project` tag, and the topic now has an `owner` tag.
- The `clf-lab` resource group lists the bucket and the topic.
- Cost Explorer shows this month's costs grouped by service, and the Free Tier page shows your usage.

## Clean up

If `project` hasn't appeared under **Cost allocation tags** yet, keep the empty bucket (it costs nothing) until you have activated the tag, then delete it with the `aws s3 rb` line below. You can leave the tag active; it's free and useful for later labs.

```bash
aws sns delete-topic --topic-arn $TOPIC
aws s3 rb s3://$BUCKET
aws resource-groups delete-group --group clf-lab --query Group.Name --output text
```

## Troubleshooting

- **Tag Editor finds nothing**: check the Region is `us-east-1` and the tag key and value match exactly (tags are case-sensitive).
- **`project` isn't in Cost allocation tags**: wait up to 24 hours after tagging a resource, then look again.
- **Cost Explorer asks you to enable it**: new accounts may need to open it once and wait up to 24 hours for data.
