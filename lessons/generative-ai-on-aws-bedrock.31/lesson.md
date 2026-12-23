# Monitoring Bedrock: invocation logging, CloudWatch metrics and CloudTrail

On a Tuesday afternoon, Ridgeway Gear customers report that the assistant is slow and sometimes says "please try again". Is the model throttling? Did someone change the guardrail? Did one customer send a huge prompt? Without monitoring you can only guess. With it, you open three places: the invocation logs, the CloudWatch metrics and CloudTrail.

## Model invocation logging

**Model invocation logging** records full requests and responses for model calls: the prompt, the response, the model ID, token counts and metadata. It is **off by default**. You turn it on per Region in Amazon Bedrock > Settings, and send logs to:

- **Amazon CloudWatch Logs** (easy to search and alert on), and/or
- **Amazon S3** (cheap long-term storage and analysis).

You can choose which data types to include, for example text only.

**Treat these logs as sensitive data.** They contain your customers' prompts, which can include names, emails and order details. A log group full of customer messages deserves the same care as a customer database. Restrict who can read the log group or bucket, encrypt them (a customer managed KMS key if you need control), and set a retention period.

The same setting from the CLI:

```bash
aws bedrock put-model-invocation-logging-configuration --logging-config '{
  "cloudWatchConfig": {"logGroupName": "/bedrock/ridgeway",
    "roleArn": "arn:aws:iam::111122223333:role/BedrockLoggingRole"},
  "textDataDeliveryEnabled": true}'
```

The role ARN is a placeholder for a role that lets Bedrock write to the log group.

## CloudWatch metrics

Bedrock publishes metrics in the `AWS/Bedrock` namespace, per model:

| Metric | What it tells you |
|---|---|
| Invocations | How many calls |
| InvocationLatency | How long calls take |
| InputTokenCount, OutputTokenCount | Token use, and so cost |
| InvocationThrottles | Calls rejected for exceeding quotas |
| InvocationClientErrors | Bad requests from your side (4xx), such as an unsupported parameter |
| InvocationServerErrors | Errors on the service side (5xx); worth retrying, and reporting if they persist |

The Bedrock console also has a usage dashboard with account-wide usage.

## Alarms and dashboards

Useful alarms:

- **Throttles**: InvocationThrottles above 0 for 5 minutes.
- **Error rate**: client or server errors rising.
- **Token spikes**: OutputTokenCount far above normal, which can mean a loop or a prompt change.

A throttle alarm from the CLI:

```bash
aws cloudwatch put-metric-alarm --alarm-name ridgeway-bedrock-throttles \
  --namespace AWS/Bedrock --metric-name InvocationThrottles \
  --dimensions Name=ModelId,Value=us.amazon.nova-2-lite-v1:0 \
  --statistic Sum --period 300 --evaluation-periods 1 \
  --threshold 0 --comparison-operator GreaterThanThreshold
```

Build a **dashboard** with token use per application (application inference profiles make this easier, covered with cost control), latency and throttles.

## CloudTrail

**AWS CloudTrail** records API calls: who created or changed a guardrail, a knowledge base or an agent, when and from where. These **management events** are recorded by default. **Inference calls** can be recorded as **data events**, which you turn on in a trail.

CloudTrail answers "who changed what"; invocation logs answer "what was said". Used together with the metrics, they turn a vague complaint into a timeline: what changed, when, and what it did to your traffic.

## Agents and knowledge bases

- **Agents**: AgentCore Observability traces every step (model calls, tool calls, memory) in CloudWatch.
- **Knowledge bases**: managed knowledge bases send retrieval traces and metrics too.

## Worked example: the slow Tuesday

1. The **dashboard** shows InvocationThrottles rising at 14:00 and InvocationLatency climbing with it.
2. **OutputTokenCount** doubled at the same time.
3. **CloudTrail** shows a new prompt version deployed at 13:55.
4. The **invocation logs** show the new prompt asks for "a detailed explanation", so answers got much longer, using more tokens and hitting the tokens-per-minute quota.
5. The team rolls back the prompt version; throttles stop. The throttle alarm now catches this within five minutes.

No single tool told the whole story: metrics showed what happened, CloudTrail showed when and who, and the logs showed why.

## Try it

1. In Amazon Bedrock > Settings (us-east-1), turn on model invocation logging to a new log group `/bedrock/test`, text only.
2. Make one call from the Workbench or CloudShell, then find the log entry in CloudWatch Logs.
3. Open CloudWatch > Metrics > AWS/Bedrock and find Invocations for the model you called.
4. Clean up: turn off invocation logging and delete the log group, unless you are keeping them for the labs.

## Common mistakes

- Leaving invocation logs readable by everyone with console access.
- No retention period, so sensitive logs pile up forever.
- Watching errors but not throttles or token counts.
- Expecting CloudTrail to show prompts: it shows API activity, not content.

## Key terms

- **Model invocation logging**: full request and response logs for model calls, off by default.
- **InvocationThrottles**: the metric for calls rejected by quotas.
- **Management event**: a CloudTrail record of a configuration change.
- **Data event**: a CloudTrail record of a data-plane call, such as inference.
