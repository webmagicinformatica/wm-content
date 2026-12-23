# Holistic GenAI observability: traces, dashboards and business metrics

A customer writes to complain: the support assistant told her that her warranty had expired, and it had not. The operations dashboard shows nothing wrong. Latency is normal, errors are near zero, no throttling. Every technical signal is green, yet the product failed a customer. Holistic observability means you can find that one conversation, see exactly what happened inside it, and also see how often it happens and what it costs the business.

## The five signals

A generative AI application needs more than the usual metrics. Collect five kinds of signal and link them with a shared request or conversation ID:

| Signal | Examples | Where it lives |
|---|---|---|
| Operational metrics | latency, errors, throttles, tokens | Amazon CloudWatch metrics |
| Traces | each step of one request, with timings | AWS X-Ray or OpenTelemetry, viewed in CloudWatch |
| Logs | prompts, retrieved sources, answers | CloudWatch Logs, model invocation logs |
| Cost | tokens and dollars per request, per feature, per tenant | custom metrics, AWS Cost Explorer with tags |
| User feedback | thumbs up or down, escalations, complaints | custom metrics and logs |

The ID is what turns five separate tools into one story.

## Tracing a request end to end

A single question can pass through **Amazon API Gateway**, an **AWS Lambda** function, a knowledge base retrieval, the model on **Amazon Bedrock**, and one or more tools. A **trace** records each step as a **span** with a start time, a duration and attributes. Laid out as a waterfall, it shows where the time went and which step failed.

- **AWS X-Ray** traces API Gateway and Lambda with little setup, and the AWS SDK calls inside your function appear as subsegments.
- **OpenTelemetry** is the open standard. The AWS Distro for OpenTelemetry (ADOT) and agent frameworks such as Strands Agents emit OpenTelemetry spans, and CloudWatch generative AI observability shows them for agents and model calls, including agents on Amazon Bedrock AgentCore.
- Add useful **attributes** to your spans: prompt template version, model ID, number of retrieved chunks, guardrail result, token counts. Never put secrets in attributes, and be careful with personal data.

## Custom business metrics

The default metrics measure the platform. The business cares about outcomes. Publish your own **custom CloudWatch metrics** from the application, for example with the `PutMetricData` API or the CloudWatch embedded metric format in your Lambda logs:

- **AnswerAccepted**: the user clicked thumbs up or did not ask again.
- **EscalatedToHuman**: the assistant handed the case to an agent.
- **TimeSavedMinutes**: an estimate per resolved case.
- **CostPerConversation**: the tokens of every call in the conversation multiplied by the model's price, which you keep in configuration.

```python
import boto3

cw = boto3.client("cloudwatch")
cw.put_metric_data(
    Namespace="SupportAssistant",
    MetricData=[
        {"MetricName": "EscalatedToHuman", "Value": 1, "Unit": "Count",
         "Dimensions": [{"Name": "Feature", "Value": "warranty"}]},
        {"MetricName": "CostPerConversation", "Value": 0.042, "Unit": "None"},
    ],
)
```

Keep dimensions few and low in variety (feature, tenant tier), never a user ID: every unique combination of dimensions is a separate metric that you pay for.

## Dashboards for each audience

One dashboard rarely serves everyone. Build views from the same data:

- **Operators**: latency percentiles, errors, throttles, token rate, alarms.
- **Product owners**: resolution rate, escalation rate, feedback score, cost per conversation, usage by feature.
- **Compliance**: guardrail interventions, blocked topics, data access, retention of logs.

Use **Amazon CloudWatch dashboards** when your data is in CloudWatch. Choose **Amazon Managed Grafana** when teams already use Grafana or need to combine CloudWatch with other sources, such as Amazon Managed Service for Prometheus or a database, on one screen.

## Worked example: from complaint to cause

The warranty complaint arrives with a conversation ID from the support ticket.

1. Search the application logs in **CloudWatch Logs Insights** for that conversation ID and get the trace ID.
2. Open the **trace**. The waterfall shows API Gateway, Lambda, a retrieval of four chunks, the model call and no tool calls.
3. The span attributes show **prompt version 7** and the **retrieved sources**: an old warranty policy document that was never removed from the knowledge base.
4. The product dashboard shows escalations for warranty questions rising since the day prompt version 7 shipped.

You now have **forensic traceability**: the answer, the prompt version, the sources and the model that produced it, plus the business impact. The fixes are clear: remove the stale document, add a freshness check, and add warranty questions to your test set.

## Tracking patterns over time

Beyond single incidents, look for patterns in **user interactions** (top intents, repeated rephrasing, abandoned sessions) and in **model behaviour** (answer length, refusal rate, tool use per request). A change in these patterns is often the first sign of a problem that no error metric shows.

## Exam tips

- "Find which service in the chain is slow" points to **distributed tracing** with X-Ray or OpenTelemetry, not more logging.
- "Measure business impact" means **custom CloudWatch metrics** published by the application, such as escalation rate or cost per conversation.
- Combining CloudWatch with other data sources in shared dashboards points to **Amazon Managed Grafana**.
- Auditing a single bad answer requires a shared ID linking the **trace, prompt version and retrieved sources**.

## Key terms

- **Trace and span**: the record of one request, and one timed step inside it.
- **Custom metric**: a metric your application publishes to CloudWatch.
- **Forensic traceability**: being able to reconstruct exactly how one answer was produced.
- **OpenTelemetry**: the open standard for traces, metrics and logs.
