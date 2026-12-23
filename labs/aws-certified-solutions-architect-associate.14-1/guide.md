# Lab: Tag resources for cost allocation and explore your costs

**Goal:** activate a `project` cost allocation tag, tag two resources with it, explore last month's costs in AWS Cost Explorer and save a report, read the Savings Plans recommendations, and opt in to AWS Compute Optimizer.

**Where and cost:** your own AWS account, in the AWS console (with AWS CloudShell as a fallback), Region us-east-1. About 15 minutes. Cost: nothing. Cost Explorer's console and Compute Optimizer's default recommendations are free, and tags cost nothing.

**Before you start:** sign in with your admin identity in a standalone account, or in the management account if your account belongs to AWS Organizations (only that account can activate cost allocation tags). Switch the console to **US East (N. Virginia) us-east-1**. If Cost Explorer has never been opened in this account, its data can take up to a day to appear the first time.

## Part 1: Tag two resources with project=saa-lab

Tag keys appear on the cost allocation tags page only after they are used on a resource, so tag first.

1. Open **Amazon S3 > Buckets** and choose a bucket from an earlier lab. If you have none, choose **Create bucket**, **Bucket name:** `saa-lab-cost-<your initials>-<a number>`, keep the defaults and choose **Create bucket**.
2. Open the bucket's **Properties** tab, scroll to **Tags** and choose **Edit**. Choose **Add new tag**: **Key:** `project`, **Value:** `saa-lab`. Choose **Save changes**.
3. Open **AWS Lambda > Functions** and choose a function from an earlier lab. If you have none, choose **Create function**, **Author from scratch**, **Function name:** `saa-lab-cost-fn`, **Runtime:** a current Python runtime, then **Create function**.
4. In the function, open **Configuration > Tags > Manage tags**. Choose **Add new tag**: **Key:** `project`, **Value:** `saa-lab`. Choose **Save**.

CLI fallback in CloudShell (replace the names with yours). Note that `put-bucket-tagging` replaces all existing tags on the bucket, so include any tags it already has:

```bash
aws s3api put-bucket-tagging --bucket saa-lab-cost-xy-1234 \
  --tagging 'TagSet=[{Key=project,Value=saa-lab}]'
FN_ARN=$(aws lambda get-function --function-name saa-lab-cost-fn --query Configuration.FunctionArn --output text)
aws lambda tag-resource --resource "$FN_ARN" --tags project=saa-lab
aws lambda list-tags --resource "$FN_ARN"
```

The last command prints `{"Tags": {"project": "saa-lab"}}`.

## Part 2: Activate the project tag

5. Open **Billing and Cost Management** (search for it in the console search bar) and choose **Cost allocation tags** in the left menu.
6. Open the **User-defined cost allocation tags** tab and search for `project`. If it isn't listed yet, wait: new tag keys can take up to 24 hours to appear. Carry on with Parts 3 to 5 and come back.
7. Select the `project` tag key and choose **Activate**, then confirm. Its **Status** changes to **Active**.

From now on, costs of resources tagged `project` can be grouped by that tag. To apply it to earlier months, the management account can choose **Backfill tags** (up to 12 months).

## Part 3: Explore costs in Cost Explorer and save a report

8. In **Billing and Cost Management**, choose **Cost Explorer**.
9. In the **Report parameters** panel on the right, set **Date range** to the last full month (choose **Past 1 month**, or pick the month's first and last days). Set **Granularity** to **Monthly**.
10. Set **Group by > Dimension** to **Service**. The chart and the table below it show your costs by service, such as Amazon S3, AWS Lambda or Tax.
11. Change **Group by > Dimension** to **Region** and look at which Regions your costs came from. Most should be us-east-1; a **global** entry covers services that aren't tied to one Region.
12. Change **Group by > Dimension** back to **Service**.
13. Choose **Save to report library** (or **Save as** on a saved report). **Report name:** `saa-lab-by-service`. Choose **Save report**.
14. Choose **Reports** in the Cost Explorer menu (the report library) and check that `saa-lab-by-service` is listed. Open it: it shows costs by service for the date range you chose.

Once the `project` tag is active, you can also set **Group by > Tag > project** to see the `saa-lab` resources together.

## Part 4: Read the Savings Plans recommendations

15. In **Billing and Cost Management**, choose **Savings Plans > Recommendations**.
16. Set **Savings Plans type:** Compute Savings Plans, **Savings Plans term:** 1 year, **Payment option:** No upfront, **Based on the past:** 30 days.
17. Read the result. A lab account with little steady compute usually shows no recommendation, or a very small hourly commitment, because Savings Plans only pay off for steady, ongoing usage. Don't purchase anything.

## Part 5: Opt in to AWS Compute Optimizer

18. Open **AWS Compute Optimizer** and choose **Get started**.
19. Under **Opt in**, choose **Only this account** (or the organization option, if you are in the management account and want it for all accounts), then **Opt in**.
20. The **Dashboard** opens. It says recommendations are not ready yet: Compute Optimizer needs some hours of utilization data (and more history for better recommendations) before it can suggest right-sized EC2 instances, Auto Scaling groups, EBS volumes or Lambda functions.

CLI fallback:

```bash
aws compute-optimizer update-enrollment-status --status Active
aws compute-optimizer get-enrollment-status
```

The second command prints `"status": "Active"`.

## Check your work

- **Cost allocation tags** shows the `project` key with status **Active** (or, if it hasn't appeared yet, it is applied to both resources and you will activate it once it is listed).
- The Cost Explorer report library lists `saa-lab-by-service`, showing your costs by service.
- AWS Compute Optimizer shows the account as opted in.

## Clean up

Nothing here costs money, and the next labs don't need these settings.

1. If you created the `saa-lab-cost-...` bucket or the `saa-lab-cost-fn` function only for this lab, delete them: empty and delete the bucket in **S3**, and choose **Actions > Delete** on the function in **Lambda** (also delete its log group `/aws/lambda/saa-lab-cost-fn` in **CloudWatch > Log groups** if it exists), and delete the IAM role `saa-lab-cost-fn-role-...` (and its `AWSLambdaBasicExecutionRole-...` policy) in **IAM**.
2. If you like, remove the `project` tag from resources you kept, and delete the `saa-lab-by-service` report from the report library.
3. You can leave the tag active and stay opted in to Compute Optimizer; both are free. To opt out, run `aws compute-optimizer update-enrollment-status --status Inactive`.
