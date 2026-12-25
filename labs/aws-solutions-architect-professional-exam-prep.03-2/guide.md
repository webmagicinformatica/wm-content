# Lab: A conformance pack, an aggregator and advanced queries in AWS Config

## Goal

Govern with AWS Config the way a multi-account design does: deploy a whole set of rules as one **conformance pack**, see compliance through an **aggregator** (the view a delegated administrator account uses for every account and Region), and answer inventory questions with **advanced queries**.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell in us-east-1.
- About 30 minutes.
- Cost: a few cents. AWS Config charges per configuration item recorded and per rule evaluation; with one or two buckets recorded for an hour this is well under US$0.10. The aggregator and advanced queries have no extra charge. Stop recording at the end.

## Before you start

- Watch the lessons "AWS Config: recording, rules, conformance packs, aggregators and remediation" and "Delegated administrators: running security services centrally".
- Lab 03-1 showed single rules; this lab does not need it, and works whether or not you kept its recorder.
- Sign in as your admin identity in **us-east-1**.

## Step 1: Record S3 buckets

If a recorder from lab 03-1 is still running, skip to Step 2. Otherwise:

1. Open **AWS Config**. If you see **Get started**, choose it; otherwise choose **Settings > Edit**.
2. Recording strategy: **Specific resource types**. Add **AWS S3 Bucket** with frequency **Continuous**.
3. IAM role: **Use an existing AWS Config service-linked role** (or create it).
4. Delivery method: **Create a bucket**, keep the suggested name.
5. Skip any rules the wizard offers and choose **Confirm**.

Then create a test bucket in CloudShell, with versioning off (the default):

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws s3 mb s3://sap-conform-$ACCOUNT
```

## Step 2: Deploy a conformance pack from a sample template

1. In AWS Config, choose **Conformance packs > Deploy conformance pack**.
2. Choose **Use sample template** and pick **Operational Best Practices for Amazon S3**. Choose **Next**.
3. Name: `sap-s3-baseline`. Leave the parameters at their defaults. Choose **Next**, then **Deploy conformance pack**.
4. Wait until **Deployment status** is **Complete** (two to five minutes; refresh the page).

A conformance pack is deployed as one unit: its rules are created and deleted together, and in an organization you deploy it to every account from the management or delegated administrator account with `put-organization-conformance-pack`.

## Step 3: Read the pack's compliance

Open `sap-s3-baseline`. The page shows a compliance score and the list of rules with **Compliant** or **Noncompliant**. Evaluations take a few minutes after deployment.

In CloudShell:

```bash
aws configservice get-conformance-pack-compliance-summary --conformance-pack-names sap-s3-baseline
aws configservice describe-conformance-pack-compliance --conformance-pack-name sap-s3-baseline \
  --filters ComplianceType=NON_COMPLIANT --query 'ConformancePackRuleComplianceList[].ConfigRuleName' --output text
```

The summary says `"ConformancePackComplianceStatus": "NON_COMPLIANT"`, and the list names rules such as the versioning or logging rules that your new bucket fails. If the list is empty, wait two minutes and run it again.

## Step 4: Create an aggregator

1. In AWS Config, choose **Aggregators > Create aggregator**.
2. Name: `sap-aggregator`. Source accounts: **Add individual account IDs**, and add your own account ID (shown by `echo $ACCOUNT`).
3. Regions: select **US East (N. Virginia)**, or **Include all current and future AWS Regions**.
4. Choose **Create aggregator**. The status reaches **Succeeded** in a minute or two.

In a real organization you would choose **Add my organization** in the delegated administrator account instead, and the aggregator would collect every member account without each one authorizing it.

## Step 5: Query the inventory

Ask the account's own recorder, then the aggregator, the same question:

```bash
aws configservice select-resource-config --expression \
  "SELECT resourceId, awsRegion, configuration.creationDate WHERE resourceType = 'AWS::S3::Bucket'" \
  --query Results --output text
aws configservice select-aggregate-resource-config --configuration-aggregator-name sap-aggregator --expression \
  "SELECT accountId, awsRegion, resourceId WHERE resourceType = 'AWS::S3::Bucket'" \
  --query Results --output text
```

Both list your buckets as JSON strings, including `sap-conform-...`. The aggregate query adds `accountId`: with an organization aggregator, the same query answers across every account. In the console, **Advanced queries > New query** runs the same SQL-like language and can target the aggregator.

## Step 6: Fix one finding and re-evaluate

```bash
aws s3api put-bucket-versioning --bucket sap-conform-$ACCOUNT --versioning-configuration Status=Enabled
```

In the pack, open the versioning rule (its name contains `s3-bucket-versioning-enabled`) and choose **Actions > Re-evaluate**. After a minute the bucket shows **Compliant** for that rule.

## Check your work

- `sap-s3-baseline` deployed and showed at least one noncompliant rule for your bucket.
- The aggregator `sap-aggregator` returned your buckets with their account ID.
- After you turned on versioning, the versioning rule showed the bucket as compliant.

## Clean up

1. **Conformance packs**: select `sap-s3-baseline` and choose **Actions > Delete** (this deletes its rules).
2. **Aggregators**: delete `sap-aggregator`.
3. Stop recording, unless you want to keep a recorder (it is what costs money):

```bash
aws configservice stop-configuration-recorder --configuration-recorder-name default
aws configservice delete-delivery-channel --delivery-channel-name default
aws configservice delete-configuration-recorder --configuration-recorder-name default
aws s3 rb s3://sap-conform-$ACCOUNT --force
```

If your recorder has another name, find it with `aws configservice describe-configuration-recorders`. Then empty and delete the `config-bucket-...` delivery bucket in the S3 console (**Empty**, then **Delete**).

## Troubleshooting

- **Deployment status `Failed`:** open the pack to read the reason. A common one is that no recorder is running; finish Step 1 first.
- **`NoSuchConfigurationAggregatorException`:** the aggregator name is wrong or it is in another Region; aggregators are Regional resources.
- **The aggregate query returns nothing:** the aggregator collects data in the background; wait five minutes after creating it.
- **Sample template not listed:** search for `S3` in the template list; template names can change slightly over time.
