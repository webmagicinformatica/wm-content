# Lab: Turn on invocation logging and query it

**Goal**: turn on Amazon Bedrock model invocation logging to CloudWatch Logs, make five model calls, find them with CloudWatch Logs Insights, graph them in CloudWatch metrics, and create a throttling alarm.

**Where and cost**: your own AWS account: the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 20 minutes. Five short model calls and a few kilobytes of logs cost a fraction of a cent. One CloudWatch alarm may be inside the free tier; check the current CloudWatch pricing page. You delete everything at the end.

## Before you start

1. Sign in to the AWS console with a user or role that can change Amazon Bedrock settings, CloudWatch and IAM roles, and select **US East (N. Virginia)** in the Region menu.
2. Open **Amazon Bedrock > Model catalog**, choose a low-cost text model (for example **Amazon Nova 2 Lite**), and copy its **US cross-Region inference profile ID** (it starts with `us.`). If you pick an Anthropic model for the first time, submit the one-time use case form when the console asks.

## 1. Turn on model invocation logging

1. Open **CloudWatch > Logs > Log groups** and choose **Create log group**. **Log group name**: `/genai-lab/bedrock-invocations`. **Retention setting**: `1 day`. Choose **Create**.
2. Open **Amazon Bedrock**. In the left menu, choose **Settings** (near the bottom).
3. Turn on **Model invocation logging**.
4. Under the data types, select **Text** only.
5. Under logging destinations, choose **CloudWatch Logs only**.
6. **Log group name**: `/genai-lab/bedrock-invocations`.
7. For the authorization method, choose the option to **create and use a new role**. Note the role name the console shows; you delete it at the end.
8. Choose **Save settings**. A green banner confirms the change.

From now on, every model call in this account and Region is logged, including its prompt and answer. That is why the lab turns it off again at the end.

## 2. Make five Converse calls

1. Open **AWS CloudShell** from the console toolbar and check that the Region shown is us-east-1.
2. Set your model ID (paste the inference profile ID you copied):

```bash
export MODEL_ID="<inference-profile-id>"
```

3. Make four calls with different prompts:

```bash
for p in "Name three AWS Regions in Europe." \
         "Explain prompt caching in two sentences." \
         "Write a haiku about log files." \
         "List four CloudWatch metric names for Amazon Bedrock."; do
  aws bedrock-runtime converse --region us-east-1 --model-id "$MODEL_ID" \
    --messages "[{\"role\":\"user\",\"content\":[{\"text\":\"$p\"}]}]" \
    --query 'usage' --output json
done
```

   Each call prints a small JSON object with `inputTokens`, `outputTokens` and `totalTokens`.

4. Make a fifth call with a very small answer limit:

```bash
aws bedrock-runtime converse --region us-east-1 --model-id "$MODEL_ID" \
  --messages '[{"role":"user","content":[{"text":"Describe the history of cloud computing in detail."}]}]' \
  --inference-config '{"maxTokens": 10}' \
  --query '{stop: stopReason, usage: usage}' --output json
```

   Expect `"stop": "max_tokens"` and an `outputTokens` value of 10: the answer was cut off at the limit.

If a call fails with `AccessDeniedException`, your identity needs `bedrock:InvokeModel` on the model and inference profile; if it fails with a validation error about the model, check the ID you pasted.

## 3. Query the calls in Logs Insights

1. Wait about a minute, then open **CloudWatch > Logs > Logs Insights**.
2. In **Select log groups**, choose `/genai-lab/bedrock-invocations`.
3. Set the time range to **1h** and replace the query with:

```
fields @timestamp, modelId, input.inputTokenCount, output.outputTokenCount
| sort @timestamp desc
| limit 20
```

4. Choose **Run query**. You see five rows, one per call, with the model or inference profile ID and the token counts. The last call shows an output token count of 10.
5. Expand one row (the arrow at its left) to see the full log entry: the caller's identity, the operation, and the prompt and answer under `input` and `output`.

Optional: total the tokens by caller:

```
stats count(*) as calls, sum(input.inputTokenCount) as tokens_in, sum(output.outputTokenCount) as tokens_out by identity.arn
```

## 4. Graph the runtime metrics

1. Open **CloudWatch > Metrics > All metrics**.
2. On the **Browse** tab, choose **AWS/Bedrock**, then the dimension group that lists metrics by model (**ModelId**).
3. Select **Invocations**, **InputTokenCount** and **OutputTokenCount** for the ID you called.
4. Open the **Graphed metrics** tab. Set **Statistic** to `Sum` and **Period** to `1 minute` for each line, and set the time range to **1h**.

The graph shows your five invocations and their token counts within a few minutes of the calls.

## 5. Create a throttling alarm

1. Open **CloudWatch > Alarms > All alarms** and choose **Create alarm**, then **Select metric**.
2. Choose **AWS/Bedrock**, the **ModelId** group, and **InvocationThrottles** for your ID. Choose **Select metric**.
3. **Statistic**: `Sum`. **Period**: `5 minutes`.
4. **Threshold type**: `Static`. **Whenever InvocationThrottles is...**: `Greater` than `0`. Choose **Next**.
5. On **Configure actions**, choose **Remove** to delete the notification, so the alarm has no action. Choose **Next**.
6. **Alarm name**: `genai-lab-bedrock-throttles`. Choose **Next**, then **Create alarm**.

The alarm appears with state **OK** or **Insufficient data**, because nothing was throttled.

If **InvocationThrottles** is not listed (a metric appears only after it has data), create the alarm from CloudShell instead:

```bash
aws cloudwatch put-metric-alarm --region us-east-1 \
  --alarm-name genai-lab-bedrock-throttles \
  --namespace AWS/Bedrock --metric-name InvocationThrottles \
  --dimensions Name=ModelId,Value="$MODEL_ID" \
  --statistic Sum --period 300 --evaluation-periods 1 \
  --threshold 0 --comparison-operator GreaterThanThreshold
```

The command prints nothing when it succeeds.

## Check your work

- Logs Insights lists your five calls with their input and output token counts.
- The CloudWatch metrics graph shows the invocations and token counts for your model.
- The alarm `genai-lab-bedrock-throttles` exists under **CloudWatch > Alarms**.

## Clean up

1. **Amazon Bedrock > Settings**: turn off **Model invocation logging** and choose **Save settings**.
2. **CloudWatch > Logs > Log groups**: select `/genai-lab/bedrock-invocations`, then **Actions > Delete log group(s)**.
3. **CloudWatch > Alarms**: select `genai-lab-bedrock-throttles`, then **Actions > Delete**.
4. **IAM > Roles**: search for the role name you noted in step 1 (the role Bedrock created for logging), open it, check that it trusts `bedrock.amazonaws.com`, and choose **Delete**.

Or, for the first three, from CloudShell:

```bash
aws bedrock delete-model-invocation-logging-configuration --region us-east-1
aws logs delete-log-group --region us-east-1 --log-group-name /genai-lab/bedrock-invocations
aws cloudwatch delete-alarms --region us-east-1 --alarm-names genai-lab-bedrock-throttles
```
