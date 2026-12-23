# Lab: A CloudWatch Synthetics canary with an alarm

## Goal

Monitor a URL from the outside with a CloudWatch Synthetics canary, alarm on its success rate, and watch the alarm fire when the URL breaks.

## Where and cost

- Your own AWS account: the AWS console in us-east-1.
- About 25 minutes, plus waiting for runs.
- Cost: about US$0.0012 per canary run, plus a little S3 storage and one standard alarm (prorated). A few runs cost cents at most.

## Before you start

Sign in as your admin identity in **us-east-1**. Use a URL you are allowed to test, such as `https://aws.amazon.com`.

## Step 1: Create the canary

1. Open **CloudWatch > Application Signals > Synthetics Canaries** (or **Synthetics Canaries** in older menus) and choose **Create canary**.
2. Choose **Use a blueprint**, then **Heartbeat monitoring**.
3. Name: `sap-canary`. Application or endpoint URL: `https://aws.amazon.com`. Keep **Take screenshots** selected.
4. Runtime version: the newest one offered.
5. Schedule: **Run continuously**, every `15` minutes.
6. Data retention: `7` days for both successful and failed runs.
7. Data storage: let the console create a new S3 location. Access permissions: **Create a new role**.
8. Choose **Create canary**. It starts its first run within a few minutes.

## Step 2: Read a run

After the first run shows **Passed**, open the canary and the run:

- **Screenshots**: the page as the headless browser saw it.
- **HAR file**: each request with its status code and timing.
- **Logs**: the step-by-step log of the script.

The canary records metrics such as `SuccessPercent` and `Duration` under the `CloudWatchSynthetics` namespace.

## Step 3: Create the alarm

1. **CloudWatch > Alarms > Create alarm > Select metric > CloudWatchSynthetics > By canary name**, and choose `SuccessPercent` for `sap-canary`.
2. Statistic **Average**, period **15 minutes**. Condition: **Lower than** `90`, **1 out of 1** datapoints.
3. Missing data: **Treat missing data as missing**.
4. Skip notifications, or send to an SNS topic you already have. Name `sap-canary-failing`. Create it.

The alarm shows **OK** (or **Insufficient data** until the next run).

## Step 4: Break the URL

1. Open the canary, choose **Actions > Edit**, and change the URL to a made-up path such as `https://aws.amazon.com/this-page-does-not-exist-sap`. Save.
2. To avoid waiting, choose **Actions > Stop** and then **Start** to trigger a run now.
3. The run shows **Failed** with a 404 in the HAR file, and after the metric arrives the alarm moves to **In alarm**.

This is how a canary catches an outage your users would see, even when every internal metric looks healthy.

## Check your work

- The canary shows passing runs with screenshots.
- A later run fails.
- The alarm `sap-canary-failing` moved to **In alarm**.

## Clean up

1. Open the canary, choose **Actions > Stop**, then **Actions > Delete**. When asked, choose to also delete the associated Lambda function and layer.
2. Delete the alarm `sap-canary-failing`.
3. Empty and delete the artifacts bucket (its name starts with `cw-syn-results-`).
4. IAM: delete the role the console created (its name starts with `CloudWatchSyntheticsRole-sap-canary`) and its policy.
5. Delete the canary's log group in CloudWatch Logs (its name starts with `/aws/lambda/cwsyn-sap-canary`).
