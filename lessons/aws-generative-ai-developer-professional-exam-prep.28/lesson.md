# Resilient FM integrations: retries, quotas, rate limits and AWS X-Ray

On launch day, your assistant works for the first hour. Then a marketing email goes out, traffic triples, and users see errors. The logs show `ThrottlingException` from Amazon Bedrock, a few model timeouts, and one Lambda function that retried so hard it made things worse. Nothing was broken. The integration simply had no plan for limits. Resilience means knowing your quotas, retrying the right way, rate limiting your own callers, degrading gracefully, and tracing every hop so you can see where time and errors go.

## Know your quotas

Amazon Bedrock applies **service quotas** per account and per Region:

- **Requests per minute** and **tokens per minute** for each model or inference profile on demand.
- Some quotas, such as tokens per day, apply across the account.
- You see them in the **Service Quotas** console under Amazon Bedrock, and request increases there for quotas marked adjustable. Values change by model and Region, so check the current documentation instead of memorising numbers.

Watch the CloudWatch metric `InvocationThrottles` (namespace `AWS/Bedrock`) with `InputTokenCount` and `OutputTokenCount`, so you see the limit coming before users do. Cross-Region inference profiles also help, because they spread requests over several Regions.

## Retry the right way

Retryable errors include throttling (`ThrottlingException`, HTTP 429), `ModelTimeoutException` and `ServiceUnavailableException`. Validation and access errors are not retryable: retrying them only wastes time.

The AWS SDKs have **retry modes**:

| Mode | What it does |
|---|---|
| `standard` | Retries transient errors with **exponential backoff and jitter** (random spread), with a retry quota so a failing service is not flooded |
| `adaptive` | Everything in standard, plus **client-side rate limiting** that slows the client down when it sees throttling |

Exponential backoff means each wait is longer than the last. Jitter adds randomness so a thousand clients that failed together don't all retry at the same moment. Use `adaptive` when one client, such as a batch worker, sends many requests and is often throttled. Keep the total retry time inside your function and API timeouts.

```python
import boto3
from botocore.config import Config

config = Config(retries={"mode": "adaptive", "max_attempts": 5}, read_timeout=60)
client = boto3.client("bedrock-runtime", region_name="us-east-1", config=config)
```

## Rate limit your own callers

If one team or customer can send unlimited traffic, they can use up the shared model quota for everyone. **Amazon API Gateway** protects you:

- **Throttling** settings (a steady rate and a burst) at the stage or method level. Over the limit, callers get HTTP 429.
- **Usage plans** with **API keys** give each client its own rate, burst and a daily, weekly or monthly request quota. This is how you give a premium partner more capacity than a free tier.

Keep the limits you hand out below the Bedrock quota you actually have.

## Degrade gracefully

When the model is slow or throttled, failing outright is rarely the best answer:

- **Serve a cached answer** for common questions.
- **Fall back to a smaller, faster model** that has its own quota.
- **Queue the request** in Amazon SQS and notify the user when it is done.
- Show a clear "busy, try again shortly" message instead of a stack trace.

A **circuit breaker** stops calling a failing dependency for a short time, so retries don't pile up.

## Trace every hop

A request crosses API Gateway, Lambda and Amazon Bedrock. When it is slow, you need to know which hop. **AWS X-Ray** turns on **active tracing** for API Gateway stages and Lambda functions and draws a **service map**: a node per service, coloured by errors and throttles, with latency per hop. For new code, AWS recommends instrumenting with **OpenTelemetry**, for example the AWS Distro for OpenTelemetry, which sends traces to X-Ray and CloudWatch. CloudWatch generative AI observability adds dashboards for model invocations and agents.

## Worked example

The launch-day assistant gets four changes:

1. Lambda uses `adaptive` retries with five attempts and a read timeout that fits inside the function timeout.
2. API Gateway usage plans give each partner app its own rate and daily quota.
3. On a final `ThrottlingException`, the function answers with a smaller model, or queues the request.
4. X-Ray tracing is on. The service map shows the Bedrock node in orange during the spike: throttling, not Lambda code, is the slow hop. A quota increase request goes in through Service Quotas.

```python
from botocore.exceptions import ClientError

def answer(messages, primary_id, fallback_id):
    try:
        return client.converse(modelId=primary_id, messages=messages)
    except ClientError as err:
        if err.response["Error"]["Code"] != "ThrottlingException":
            raise
        return client.converse(modelId=fallback_id, messages=messages)
```

## Try it

1. Open the **Service Quotas** console in us-east-1, choose **AWS services**, then **Amazon Bedrock**.
2. Search for the model you use and read its requests-per-minute and tokens-per-minute quotas, and whether they are adjustable.
3. Open CloudWatch, **Metrics**, **AWS/Bedrock**, and graph `InvocationThrottles` for that model.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- `ThrottlingException` under load: **retries with exponential backoff and jitter** first, then a **quota increase** through Service Quotas, cross-Region inference or queueing.
- "Throttled often, one high-volume client" points to the **adaptive** retry mode.
- "Different limits per customer or team" points to **API Gateway usage plans** with API keys.
- "Find which service in the chain is slow or failing" points to **AWS X-Ray** traces and the service map.
- Don't retry validation or access-denied errors.

## Key terms

- **Exponential backoff**: waits that grow after each failed attempt.
- **Jitter**: random spread added to waits.
- **Adaptive retry mode**: SDK retries plus client-side rate limiting.
- **Usage plan**: API Gateway rate, burst and quota per API key.
- **Service map**: X-Ray's picture of services and their health.
