# Monitoring Amazon Bedrock: model invocation logging, CloudWatch metrics and GenAI observability

A support assistant has run quietly for weeks. Then on Monday morning users report slow answers, and the monthly bill shows a jump in token spend. Which model slowed down? Which application sent the extra tokens? Was anything throttled? On Amazon Bedrock you answer these questions with four tools that work together: **model invocation logging**, **Amazon CloudWatch metrics and alarms**, **CloudWatch generative AI observability** and **AWS CloudTrail**.

## Model invocation logging: the full record of each call

Model invocation logging records the request and response of every model call in your account and Region: the prompt, the answer, the model ID, the caller's identity and the token counts.

- It is **off by default**. You turn it on once per Region in **Amazon Bedrock > Settings** (or with the API).
- Destinations: **Amazon S3**, **Amazon CloudWatch Logs**, or **both**. With CloudWatch Logs you can name an S3 bucket for large payloads; data too large for a log event is delivered there.
- You choose which data types to include: **text**, **image** and **embedding** data.
- Bedrock needs permission to write: for CloudWatch Logs you give it a service role, and an S3 bucket needs a bucket policy that allows Bedrock to write.

```bash
aws bedrock put-model-invocation-logging-configuration --region us-east-1 --logging-config '{
  "cloudWatchConfig": {"logGroupName": "/bedrock/invocations",
                       "roleArn": "arn:aws:iam::111122223333:role/BedrockLoggingRole"},
  "textDataDeliveryEnabled": true,
  "imageDataDeliveryEnabled": false,
  "embeddingDataDeliveryEnabled": false
}'
```

Logged prompts can contain personal or confidential data. Treat the log group or bucket like production data: encrypt it with an AWS KMS key, restrict who can read it, set a retention period, and consider a CloudWatch Logs data protection policy to mask sensitive values.

## CloudWatch runtime metrics

Bedrock publishes metrics to CloudWatch in the **AWS/Bedrock** namespace with no setup. You can view them per model with the **ModelId** dimension.

| Metric | What it tells you |
|---|---|
| `Invocations` | Number of successful requests |
| `InvocationLatency` | Time from request to complete response |
| `InvocationClientErrors` | Errors caused by the request (bad input, missing permission) |
| `InvocationServerErrors` | Errors on the service side |
| `InvocationThrottles` | Requests rejected because a quota was reached |
| `InputTokenCount` / `OutputTokenCount` | Tokens in and out, the main driver of cost |

Metrics are counts and timings, not content. They tell you that something changed; the invocation logs tell you what was sent.

## Alarms and anomaly detection

Turn the metrics into alarms that someone acts on:

- **Throttles**: alarm when `InvocationThrottles` is above zero for a few periods. The usual fixes are retries with backoff, a cross-Region inference profile or a quota increase.
- **Error rate**: use metric math, for example server errors divided by invocations, so the alarm scales with traffic.
- **Latency**: alarm on a high percentile such as p90 of `InvocationLatency`, not the average, which hides slow outliers.
- **Token spikes**: a sudden rise in `OutputTokenCount` can mean a prompt change, a loop in an agent or abuse.

Traffic changes by hour and day, so fixed thresholds are hard to set. **CloudWatch anomaly detection** learns a metric's normal pattern and draws an expected band; an alarm fires when the value leaves the band.

```bash
aws cloudwatch put-metric-alarm --alarm-name bedrock-throttles \
  --namespace AWS/Bedrock --metric-name InvocationThrottles \
  --dimensions Name=ModelId,Value=<model-id> \
  --statistic Sum --period 300 --evaluation-periods 1 \
  --threshold 0 --comparison-operator GreaterThanThreshold
```

## Worked example: who used the tokens

Back to the Monday problem. The `OutputTokenCount` graph shows the jump started at 09:00. To find the caller, open **CloudWatch Logs Insights**, select the invocation log group and run:

```
fields @timestamp, identity.arn, modelId, input.inputTokenCount, output.outputTokenCount
| stats sum(input.inputTokenCount) as tokens_in, sum(output.outputTokenCount) as tokens_out, count(*) as calls by identity.arn, modelId
| sort tokens_out desc
| limit 10
```

One role, used by a new batch summarisation job, sent most of the tokens. Sorting single calls by `input.inputTokenCount` then shows its largest prompts, which are usually also the slowest. The latency graph for that model rose at the same time, so you have the cause, the caller and the evidence in minutes.

## CloudWatch generative AI observability

Metrics and logs show single model calls. Modern applications chain many calls: an agent plans, calls tools, retrieves documents and calls the model again. **CloudWatch generative AI observability** adds ready-made dashboards for model invocations and for agents, including agents on **Amazon Bedrock AgentCore**. Applications and frameworks such as Strands Agents, LangGraph and CrewAI send **OpenTelemetry** traces, so you can follow one request through every step, with the latency, token use and errors of each.

## CloudTrail versus invocation logs

**AWS CloudTrail** records API activity: who called which Bedrock API, when, from where, and whether it was allowed. It does not hold the prompt and the answer. Use CloudTrail for audit and security questions ("who changed the guardrail?", "who called this model?") and invocation logs for content questions ("what was asked?"). Model calls (`InvokeModel`, `Converse` and their streaming forms) are management events, recorded by default; knowledge base retrieval, agent and flow invocations and guardrail evaluations are data events that you turn on in a trail.

## Try it

1. In **Amazon Bedrock > Settings**, turn on model invocation logging to a new CloudWatch Logs log group, with text data.
2. Make two or three model calls in the Bedrock playground.
3. In **CloudWatch > Logs Insights**, run the query above against the log group.
4. In **CloudWatch > Metrics > AWS/Bedrock**, graph `Invocations` and `OutputTokenCount` by model.
5. Clean up: turn off invocation logging and delete the log group and the role it created.

## Exam tips

- "Record the prompts and responses" means **model invocation logging**, which must be turned on. CloudTrail does not store content.
- Throttling shows up as **InvocationThrottles**; cost questions point to **InputTokenCount** and **OutputTokenCount** by model.
- Seasonal or unpredictable traffic with alarms that fire too often: choose **CloudWatch anomaly detection** over fixed thresholds.
- "Tokens per team or per caller" is a **Logs Insights** query over invocation logs, grouped by identity.
- Tracing agents and multi-step chains: **CloudWatch generative AI observability** with OpenTelemetry traces.

## Key terms

- **Model invocation logging**: an opt-in record of each model request and response, delivered to S3 and/or CloudWatch Logs.
- **AWS/Bedrock namespace**: where Bedrock's runtime metrics appear in CloudWatch.
- **Anomaly detection**: a CloudWatch model of a metric's expected range, used for alarms.
- **CloudWatch Logs Insights**: a query language for searching and aggregating log data.
- **OpenTelemetry**: an open standard for traces, metrics and logs from applications.
