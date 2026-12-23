# Lab: Turn on invocation logging, tag costs with an application inference profile and set an alarm

**Goal:** Make Bedrock usage visible: log every model call to CloudWatch Logs, route the help desk's calls through a tagged application inference profile so their cost can be traced, read the Bedrock metrics, and alarm on throttling.

**Where and cost:** Your own AWS account, in the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 25 minutes. A few log entries, three model calls and one alarm cost cents; a CloudWatch alarm has a small monthly charge while it exists (see the CloudWatch pricing page), so the final lab deletes it.

## Before you start

You need `converse_basic.py` from the Converse lab in your CloudShell home folder. It reads the model from the `MODEL_ID` environment variable, so it can call the new profile without changes.

## Step 1: Turn on model invocation logging

1. Open **CloudShell** and create the log group:

   ```bash
   aws logs create-log-group --log-group-name /bedrock/ridgeway --region us-east-1
   aws logs put-retention-policy --log-group-name /bedrock/ridgeway --retention-in-days 7
   ```

2. In the console, open **Amazon Bedrock** and choose **Settings** in the left menu (at the bottom).
3. Turn on **Model invocation logging** and fill in:
   - **Data types:** **Text** only
   - **Logging destinations:** **CloudWatch Logs only**
   - **Log group name:** `/bedrock/ridgeway`
   - **Service access:** **Create and use a new role**
4. Choose **Save settings**. The console creates an IAM role for Bedrock to write the logs; note its name, because the final lab deletes it. From now on, every model call in this account and Region is logged, with its prompt and response. In a real company, decide first who may read these logs, because they can contain customer details.

## Step 2: Create a tagged application inference profile

1. In CloudShell, create `make_profile.py`:

   ```python
   import boto3

   region = "us-east-1"
   account = boto3.client("sts").get_caller_identity()["Account"]
   bedrock = boto3.client("bedrock", region_name=region)

   source = f"arn:aws:bedrock:{region}:{account}:inference-profile/us.amazon.nova-2-lite-v1:0"
   response = bedrock.create_inference_profile(
       inferenceProfileName="ridgeway-desk",
       description="Help desk calls to Nova 2 Lite",
       modelSource={"copyFrom": source},
       tags=[{"key": "project", "value": "ridgeway"}],
   )
   print(response["inferenceProfileArn"])
   ```

2. Run `python3 make_profile.py` and copy the ARN it prints. It looks like `arn:aws:bedrock:us-east-1:111122223333:application-inference-profile/a1b2c3d4e5f6`.
3. Check the tag:

   ```bash
   aws bedrock list-tags-for-resource --resource-arn <your-profile-arn>
   ```

An application inference profile is your own named route to a model. Calls through it carry its tags into billing, so you can see what one application or team spends.

## Step 3: Call the model through the profile

1. Point the script at the profile and run it three times:

   ```bash
   export MODEL_ID=<your-profile-arn>
   for i in 1 2 3; do python3 converse_basic.py; done
   ```

2. Each run prints answers and usage as before. Nothing in the code changed except the model ID.

## Step 4: Read the logs and metrics

1. In the console, open **CloudWatch > Log groups > /bedrock/ridgeway**. Open the newest log stream and expand an entry. You should see the `modelId` (your profile ARN), the `input` with the messages you sent, the `output` with the reply, and the token counts.
2. Open **CloudWatch > Metrics > All metrics > Bedrock**. Choose the metrics by model ID and select **Invocations**, **InputTokenCount** and **OutputTokenCount** for your profile or for Nova 2 Lite. Set the period to 1 minute and the time range to the last hour. Your calls appear as small bars. Metrics can take a few minutes to show.

## Step 5: Create an alarm on throttling

1. In **CloudWatch**, choose **Alarms > All alarms > Create alarm > Select metric**.
2. Choose **Bedrock**, then **Across all model IDs** (or the model ID view, picking your profile), select **InvocationThrottles** and choose **Select metric**.
3. Set **Statistic** to **Sum**, **Period** to **5 minutes**, condition **Greater than** `0`. Under **Additional configuration**, set **Missing data treatment** to **Treat missing data as good**.
4. Choose **Next**. For notification, choose **Create new topic**, name it `ridgeway-alerts`, and add your email, or choose **Remove** to skip notifications in this lab.
5. Name the alarm `ridgeway-throttles` and choose **Create alarm**. It shows **OK** or **Insufficient data**, which is fine: there have been no throttles.
6. Optional: in **Billing and Cost Management > Cost allocation tags**, find the `project` tag under **User-defined cost allocation tags** and choose **Activate**. It can take up to 24 hours to appear in Cost Explorer.

## Check your work

- The `/bedrock/ridgeway` log group holds entries for your three calls, showing the profile ARN.
- `list-tags-for-resource` shows `project` = `ridgeway` on the profile.
- The Bedrock metrics show your invocations and token counts.
- The `ridgeway-throttles` alarm exists.

## Clean up

Leave everything for the final lab, which deletes it, or remove it now: turn off **Model invocation logging** in **Bedrock > Settings**, delete the alarm in **CloudWatch > Alarms**, delete the log group with `aws logs delete-log-group --log-group-name /bedrock/ridgeway`, and delete the profile with `aws bedrock delete-inference-profile --inference-profile-identifier <your-profile-arn>`. Run `unset MODEL_ID` so the scripts go back to the default model.
