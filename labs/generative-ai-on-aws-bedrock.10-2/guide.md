# Lab: Review your costs and clean up every course resource

**Goal:** See what the labs cost, then delete every resource they created, so your account is left with only the budget, MFA and your CloudShell files.

**Where and cost:** Your own AWS account, in the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 15 minutes. This lab removes costs rather than adding them.

## Before you start

- Work in us-east-1. Check the Region in the top bar before each deletion.
- If you skipped a lab, skip the matching deletion: there is nothing to remove.

## Step 1: Review what the labs cost

1. Open **Billing and Cost Management** and choose **Bills**. Select the current month (and last month, if the course spanned two) and expand **Amazon Bedrock** and **Amazon Bedrock AgentCore**, plus S3 and CloudWatch.
2. For a breakdown, open **Cost Explorer**, set **Service** to Amazon Bedrock, and group by **Usage type**. You will see token usage by model, such as Nova 2 Lite input and output tokens.
3. Write down the total, and which lab cost the most. For most learners the whole course costs a few US dollars or less. Costs can take up to 24 hours to appear.

## Step 2: Delete the knowledge base and its storage

1. In **Amazon Bedrock > Knowledge Bases**, select `ridgeway-help`. Under **Data source**, select the S3 data source and choose **Delete**. Then choose **Delete** for the knowledge base and confirm.
2. On the customer-managed path, also open **Amazon S3 > Vector buckets**, select the vector bucket the quick create made, delete its index, then the vector bucket.
3. In **CloudShell**, empty and delete the document and evaluation buckets:

   ```bash
   ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
   aws s3 rb s3://ridgeway-help-$ACCOUNT --force
   aws s3 rb s3://ridgeway-eval-$ACCOUNT --force
   ```

## Step 3: Delete the guardrail, prompt, profile, alarm and logs

1. **Guardrails:** select `ridgeway-guard` and choose **Delete**.
2. **Prompt Management:** select `ridgeway-reply` and choose **Delete**.
3. **Application inference profile:** in CloudShell, find and delete it:

   ```bash
   aws bedrock list-inference-profiles --type-equals APPLICATION --query 'inferenceProfileSummaries[].inferenceProfileArn'
   aws bedrock delete-inference-profile --inference-profile-identifier <arn-from-the-list>
   ```

4. **Invocation logging:** in **Bedrock > Settings**, turn off **Model invocation logging** and choose **Save settings**.
5. **Alarm and logs:** in **CloudWatch > Alarms**, delete `ridgeway-throttles`. Then delete the log group:

   ```bash
   aws logs delete-log-group --log-group-name /bedrock/ridgeway
   ```

   If you created the `ridgeway-alerts` topic, delete it in **Amazon SNS > Topics**.

## Step 4: Confirm the agent is gone

1. If you didn't tear down the harness in its lab, run this in the project folder:

   ```bash
   cd ~/RidgewayDesk && agentcore remove all --yes && agentcore deploy --yes
   ```

2. Open **Amazon Bedrock AgentCore** in the console and check that **Harnesses** and **Runtimes** list nothing.
3. Open **CloudFormation > Stacks**. The `CDKToolkit` stack was created by the first `agentcore deploy`. Delete it only if nothing else in your account uses AWS CDK. If you aren't sure, keep it: it costs almost nothing. Before deleting, empty its staging bucket (named `cdk-...-assets-...`) in S3, or the stack deletion fails.

## Step 5: Check for anything that bills by the hour

1. In **Amazon Bedrock**, open **Provisioned Throughput** and check that the list is empty.
2. Open **Marketplace deployments** (under the model catalog) and check that no endpoint is listed.
3. In **Amazon OpenSearch Service > Serverless > Collections**, check there is no collection left from a knowledge base.
4. Keep the `bedrock-labs` budget. It costs nothing and keeps watching the account.

## Check your work

- Your cost review is written down: the total and the most expensive lab.
- Knowledge Bases, Guardrails, Prompt Management, application inference profiles, Provisioned Throughput and AgentCore show no course resources.
- The `ridgeway-help-...` and `ridgeway-eval-...` buckets and the `/bedrock/ridgeway` log group are gone.
- Only the budget, MFA and your CloudShell files remain.

## Clean up

This lab is the clean-up. Afterwards, AWS Budgets keeps watching the account at no cost. You can delete your CloudShell files too, with **Actions > Delete** in CloudShell, or keep the scripts as a reference.
