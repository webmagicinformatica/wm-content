# Lab: Turn on model invocation logging, find your calls in CloudTrail, then clean up the course

**Goal:** Record the prompts and responses sent to Amazon Bedrock in Amazon CloudWatch Logs, and find the matching API calls in AWS CloudTrail. You will see the difference between the two audit trails. You will also find where AWS Artifact lists compliance reports. At the end you delete everything the course labs built.

**Where and cost:** Your own AWS account, in the AWS console in your browser, Region US East (N. Virginia) us-east-1. This takes about 15 minutes.

- The two model calls cost a fraction of a cent in tokens.
- CloudWatch Logs charges a very small amount to store a few log records. Check the current CloudWatch pricing page.
- CloudTrail Event history and AWS Artifact cost nothing to view.

**Before you start:**

- Sign in as your admin user, not the root user.
- Check that the Region picker in the top bar shows **US East (N. Virginia)**.
- Continue with the `helpdesk-agent` files in CloudShell, `helpdesk-guardrail` and the knowledge base from the earlier labs. If you already deleted them, use the chat playground instead.

## Create a log group and turn on invocation logging

1. Open **CloudWatch**. In the left menu, choose **Logs > Log groups**, then **Create log group**.
2. Fill in the form:
   - **Log group name:** `/aws/bedrock/lab-invocations`
   - **Retention setting:** **1 day**

   Leave the other settings as they are and choose **Create**. A short retention period is a good habit, because these logs will contain your prompt text.
3. Open **Amazon Bedrock**. In the left menu, choose **Settings**. It is near the bottom, under the configuration options.
4. Turn on **Model invocation logging**.
5. Under the data types, select **Text** only. Clear **Image**, **Embedding** and **Video** if they are selected.
6. Under **Logging destinations**, choose **CloudWatch Logs only**.
7. Under the CloudWatch Logs settings, fill in:
   - **Log group name:** `/aws/bedrock/lab-invocations`
   - **Service access:** **Create and use a new role**

   Leave any optional field for large data delivery to Amazon S3 empty.
8. Choose **Save settings**. A success message confirms that logging is on.

If the labels on this page differ from the ones above, check the current Amazon Bedrock documentation on model invocation logging. The choices stay the same: text data, a CloudWatch Logs destination, and a role the console creates.

## Make two model calls and find them in CloudWatch Logs

9. In Bedrock, open **Playgrounds > Chat**. Choose **Select model**, then **Amazon > Nova Lite**.
10. Send these two prompts, one after the other:
    - `How do I reset my password?`
    - `What should I do if my VPN won't connect?`

    You can also ask your agent in CloudShell: `source ~/helpdesk-env/bin/activate && cd ~/helpdesk-agent`, set `KB_ID` and `GUARDRAIL_ID` again (from the Knowledge Bases and Guardrails pages; run `sudo dnf install -y python3.11` first if `python` isn't found), then `python agent.py "How do I reset my password?"`. The agent calls Nova Lite through the Converse API (streaming), so each of its model calls appears in the log as well, including the one that asked for the `search_helpdesk` tool.
11. Wait one or two minutes. Then go to **CloudWatch > Logs > Log groups** and choose `/aws/bedrock/lab-invocations`.
12. On the **Log streams** tab, open the newest stream. Expand the newest log events. Each event is a JSON record that includes:
    - the time
    - your identity ARN
    - the `modelId` for Nova Lite
    - the operation, for example a Converse call
    - the input, which contains your question text
    - the output, which contains the model's answer
    - token counts

13. Find the event with your password question and read its response. This is the evidence an auditor would ask for: what was asked, and what the model said.

## Find the same calls in CloudTrail

14. Open **CloudTrail** and choose **Event history** in the left menu.
15. In the filter, choose the lookup attribute **Event source** and enter `bedrock.amazonaws.com`. Set the time range to the last hour.
16. You should see events such as:
    - `PutModelInvocationLoggingConfiguration`, from when you turned on logging
    - model calls such as `Converse`, `ConverseStream` or `InvokeModel`, from the playground or your agent

    Events can take a few minutes to appear.
17. Choose one model-call event. Note the **User name**, the **Event time** and, in the event record, `userIdentity` and `sourceIPAddress`. Notice what is missing: CloudTrail records who called which API, and when, but it does not record your prompt or the model's answer. That is why you need model invocation logging as well.

If you ran your agent, its model calls show up here as `ConverseStream` (or `Converse`) events. Its knowledge base searches (`Retrieve`) are recorded as CloudTrail data events, and Event history shows only management events, so those searches may not appear here. Data events need a trail that is set up to record them. Check the current CloudTrail documentation for Amazon Bedrock if you want to capture them.

## Find the compliance reports in AWS Artifact

18. Open **AWS Artifact** and choose **Reports** in the left menu.
19. In the search box, type `SOC`. You will see the AWS SOC reports listed with their descriptions.
20. Stop here. Don't download a report if the console asks you to accept terms, and don't open **Agreements** to accept anything.

## Optional: AWS CLI fallback

If you have the AWS CLI configured on your own computer, you can check your work from the command line instead:

```bash
aws bedrock get-model-invocation-logging-configuration --region us-east-1
aws cloudtrail lookup-events --region us-east-1 --max-results 5 \
  --lookup-attributes AttributeKey=EventSource,AttributeValue=bedrock.amazonaws.com
```

- The first command prints a `loggingConfig` block that names your log group, with `textDataDeliveryEnabled` set to `true`.
- The second command prints up to five recent Bedrock events, each with an `EventName`, an `EventTime` and a `Username`.

## Check your work

You are done when both of these are true:

- You found your password-reset prompt and the model's response in the `/aws/bedrock/lab-invocations` log group in CloudWatch Logs.
- You found the matching model-call events in CloudTrail Event history, with who made them and when.

## Clean up

This is the last lab, so you delete everything the course labs built. Delete the items in this order, because some resources depend on others.

1. **Turn off logging:** go to **Bedrock > Settings**, turn off **Model invocation logging** and choose **Save settings**.
2. **Delete the log group:** go to **CloudWatch > Logs > Log groups**, select `/aws/bedrock/lab-invocations`, then choose **Actions > Delete log group(s)** and confirm.
3. **Delete the agent:** in **CloudShell**, run `deactivate; rm -rf ~/helpdesk-agent ~/helpdesk-env`.
4. **Delete the guardrail:** go to **Bedrock > Guardrails**, select `helpdesk-guardrail` and choose **Delete**.
5. **Note the vector store:** go to **Bedrock > Knowledge Bases** and open `helpdesk-kb`. Write down the vector store shown in its details, for example the S3 vector bucket name. Deleting the knowledge base does not delete the store.
6. **Delete the knowledge base:** go back to the list, select `helpdesk-kb` and choose **Delete**.
7. **Delete the vector store:**
   - **S3 Vectors:** go to **S3 > Vector buckets** and open the bucket you noted. Delete its vector indexes first, then delete the vector bucket.
   - **OpenSearch Serverless:** if you used it instead, go to **Amazon OpenSearch Service > Serverless > Collections** and delete the collection. It bills by the hour while it exists.
8. **Delete your S3 buckets:** go to **S3 > General purpose buckets**. For each bucket you created for the labs, such as `helpdesk-docs-...` and, if you didn't delete it in the evaluation lab, `aif-eval-lab-...`, choose **Empty**, confirm, and then choose **Delete**.
9. **Optional, delete the service roles:** in **IAM > Roles**, you can delete the service roles the console created for the knowledge base, the evaluation job and logging. Their names usually start with `AmazonBedrock`. These roles cost nothing, so deleting them only keeps the account tidy.
10. **Check the leftovers from earlier labs.** Each earlier lab had its own clean-up, but make sure nothing was missed:
    - **Bedrock > Prompt management:** delete `ticket-classifier` if it is still there.
    - **IAM:** delete the role `bedrock-nova-micro-only` and the policy `bedrock-nova-micro-invoke` if they are still there.
    - **Amazon SageMaker AI > Domains:** if you created a domain in the SageMaker AI tour lab, delete its apps and then the domain.
    - **Bedrock > Evaluations:** the `helpdesk-qa-eval` job record costs nothing; delete it if the console offers that option.
11. **Keep or delete the budget:** you can keep the budget in **Billing and Cost Management > Budgets** at no cost, or delete it there.
12. **Check your bill:** a day or two later, open **Billing and Cost Management > Bills** (or Cost Explorer) and confirm that no Bedrock, OpenSearch, SageMaker AI or S3 charges are still growing.

With the AWS CLI on your own computer, steps 1 and 2 are:

```bash
aws bedrock delete-model-invocation-logging-configuration --region us-east-1
aws logs delete-log-group --log-group-name /aws/bedrock/lab-invocations --region us-east-1
```

Neither command prints output when it succeeds.
