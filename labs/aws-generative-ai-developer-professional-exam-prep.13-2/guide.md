# Lab: A CloudWatch dashboard and alarm for Amazon Bedrock, with a business metric

**Goal:** generate some Amazon Bedrock traffic, find the built-in `AWS/Bedrock` metrics (invocations, latency, tokens, errors, throttles), add your own business metric (estimated cost per feature), put them on one Amazon CloudWatch dashboard, and set an alarm that fires on client errors.

**Where and cost:** your own AWS account, in AWS CloudShell and the CloudWatch console, Region US East (N. Virginia) `us-east-1`. About 25 minutes. About 25 short calls on a low-cost model cost a fraction of a cent. CloudWatch's free allowance covers 3 dashboards, 10 alarms and 10 custom metrics, so the monitoring is free unless you already use those; outside it, a dashboard is US$3 a month and an alarm US$0.10 a month, prorated. Delete the dashboard and alarm at the end.

**Before you start:**

- Have the **US cross-Region inference profile ID** of your low-cost text model from the first lab, and its price per 1,000 input and output tokens from the Amazon Bedrock pricing page.
- Sign in as your admin identity and open **AWS CloudShell** in `us-east-1`.

## 1. Generate traffic and a business metric

Create `traffic.py` with `nano traffic.py`, paste, set the two prices to your model's, and save:

```python
import os
import time

import boto3
from botocore.exceptions import ClientError

rt = boto3.client("bedrock-runtime", region_name="us-east-1")
cw = boto3.client("cloudwatch", region_name="us-east-1")
MODEL_ID = os.environ["MODEL_ID"]
PRICE_IN, PRICE_OUT = 0.0003, 0.0025     # example US$ per 1,000 tokens: replace with your model's prices

FEATURES = {
    "summarise": "Summarise in one sentence: our office moves to Building C on 3 March; desks are packed on 28 February.",
    "classify": "Is this ticket about billing, delivery or account? 'My card was charged twice.' Reply with one word.",
}

for i in range(10):
    for feature, prompt in FEATURES.items():
        r = rt.converse(modelId=MODEL_ID, messages=[{"role": "user", "content": [{"text": prompt}]}],
                        inferenceConfig={"maxTokens": 80})
        u = r["usage"]
        cost = u["inputTokens"] / 1000 * PRICE_IN + u["outputTokens"] / 1000 * PRICE_OUT
        cw.put_metric_data(Namespace="GenAILab/App", MetricData=[
            {"MetricName": "EstimatedCostUSD", "Dimensions": [{"Name": "Feature", "Value": feature}],
             "Value": cost, "Unit": "None"},
            {"MetricName": "LatencyMs", "Dimensions": [{"Name": "Feature", "Value": feature}],
             "Value": r["metrics"]["latencyMs"], "Unit": "Milliseconds"}])
    print(f"round {i + 1}: {feature} {u['inputTokens']}+{u['outputTokens']} tokens, ${cost:.7f}")
    time.sleep(3)

# Three deliberate client errors (temperature must be between 0 and 1).
for _ in range(3):
    try:
        rt.converse(modelId=MODEL_ID, messages=[{"role": "user", "content": [{"text": "hi"}]}],
                    inferenceConfig={"temperature": 5})
    except ClientError as e:
        print("client error:", e.response["Error"]["Code"])
        cw.put_metric_data(Namespace="GenAILab/App", MetricData=[
            {"MetricName": "ClientErrors", "Value": 1, "Unit": "Count"}])
```

Run it:

```bash
export MODEL_ID="<inference-profile-id>"
python3 traffic.py
```

Ten rounds with token counts and an estimated cost, then three `ValidationException` lines.

Bedrock tells you **tokens and latency**; only your application knows **which feature, customer or team** a call was for. That's why you add business metrics like `EstimatedCostUSD` by `Feature` yourself.

## 2. Find the Bedrock metrics

1. Open **CloudWatch**, then **Metrics**, **All metrics**, and choose **Bedrock**, then **By Model Id** (metrics appear within a few minutes).
2. Find the rows for your model or inference profile ID and select **Invocations**, **InvocationLatency**, **InputTokenCount**, **OutputTokenCount** and **InvocationClientErrors**. On the **Graphed metrics** tab, set the statistic to **Sum** for the counts and **p90** for latency, and the period to **1 minute**.
3. Note the exact **ModelId** value shown; you need it in step 3.

You also get `InvocationThrottles` and `InvocationServerErrors`: throttles are the first sign you need more quota, cross-Region inference or a queue.

## 3. Build the dashboard

```bash
MID="<ModelId value from step 2>"
cat > dash.json <<EOF2
{"widgets": [
 {"type":"metric","x":0,"y":0,"width":12,"height":6,"properties":{"title":"Invocations and errors","region":"us-east-1","stat":"Sum","period":60,
  "metrics":[["AWS/Bedrock","Invocations","ModelId","$MID"],[".","InvocationClientErrors",".","."],[".","InvocationServerErrors",".","."],[".","InvocationThrottles",".","."]]}},
 {"type":"metric","x":12,"y":0,"width":12,"height":6,"properties":{"title":"Latency p50 / p90 (ms)","region":"us-east-1","period":60,
  "metrics":[["AWS/Bedrock","InvocationLatency","ModelId","$MID",{"stat":"p50"}],["...",{"stat":"p90"}]]}},
 {"type":"metric","x":0,"y":6,"width":12,"height":6,"properties":{"title":"Tokens","region":"us-east-1","stat":"Sum","period":60,
  "metrics":[["AWS/Bedrock","InputTokenCount","ModelId","$MID"],[".","OutputTokenCount",".","."]]}},
 {"type":"metric","x":12,"y":6,"width":12,"height":6,"properties":{"title":"Estimated cost by feature (US$)","region":"us-east-1","stat":"Sum","period":300,
  "metrics":[["GenAILab/App","EstimatedCostUSD","Feature","summarise"],["...","classify"]]}}
]}
EOF2
aws cloudwatch put-dashboard --dashboard-name genai-lab --dashboard-body file://dash.json --query DashboardValidationMessages
```

Output: `[]` (no validation problems). Open **CloudWatch**, **Dashboards**, `genai-lab`, and set the time range to **1h**. One page now answers "is it up, is it fast, how much does it use, and what does each feature cost?"

In the dashboard JSON, `"."` repeats the value from the line above, and `"..."` repeats all of it, so the p90 line is the same metric with another statistic.

## 4. Alarm on client errors

```bash
aws cloudwatch put-metric-alarm --alarm-name genai-lab-client-errors \
  --namespace AWS/Bedrock --metric-name InvocationClientErrors --dimensions Name=ModelId,Value="$MID" \
  --statistic Sum --period 60 --evaluation-periods 1 --threshold 1 \
  --comparison-operator GreaterThanOrEqualToThreshold --treat-missing-data notBreaching
sleep 90
python3 -c "
import boto3, os
from botocore.exceptions import ClientError
rt = boto3.client('bedrock-runtime', region_name='us-east-1')
for _ in range(3):
    try: rt.converse(modelId=os.environ['MODEL_ID'], messages=[{'role':'user','content':[{'text':'hi'}]}], inferenceConfig={'temperature': 5})
    except ClientError as e: print(e.response['Error']['Code'])
"
sleep 120
aws cloudwatch describe-alarms --alarm-names genai-lab-client-errors --query 'MetricAlarms[0].[StateValue,StateReason]' --output text
```

The state is `ALARM`, with a reason saying a data point was greater than or equal to the threshold. Client errors usually mean a bad deployment (a wrong parameter, a removed model, missing permissions), so in production this alarm would notify the on-call team through Amazon SNS. If it still says `INSUFFICIENT_DATA` or `OK`, wait two minutes and run the last command again: metrics can arrive a little late.

Add the alarm to the dashboard if you like: open the dashboard, **Add widget**, **Alarm status**.

## Check your work

- The `genai-lab` dashboard shows invocations, p50 and p90 latency, tokens and the estimated cost for both features.
- The alarm `genai-lab-client-errors` went to `ALARM` after the deliberate errors.

## Clean up

```bash
aws cloudwatch delete-alarms --alarm-names genai-lab-client-errors
aws cloudwatch delete-dashboards --dashboard-names genai-lab
rm -f traffic.py dash.json
```

Custom metrics can't be deleted; they stop showing after 15 months without data and cost nothing once you stop sending them.

## Troubleshooting

- **No Bedrock metrics**: wait 5 minutes after the traffic, check the Region is `us-east-1`, and look for the ID you called with (the inference profile ID).
- **Empty dashboard widgets**: `MID` doesn't match the **ModelId** in the metrics exactly; copy it again and rerun `put-dashboard`.
- **The alarm stays `OK`**: check that `MID` is the same ID as `MODEL_ID`, and graph `InvocationClientErrors` in the console to see whether the errors were counted. Requests rejected by validation may not always appear in the Bedrock metric. `traffic.py` also counts its own errors in `GenAILab/App` `ClientErrors`; create the same alarm on that metric instead (`--namespace GenAILab/App --metric-name ClientErrors`, no `--dimensions`) and run `python3 traffic.py` again.
