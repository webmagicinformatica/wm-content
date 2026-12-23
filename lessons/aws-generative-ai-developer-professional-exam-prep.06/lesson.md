# Resilient GenAI: cross-Region inference, fallbacks and circuit breakers

At 9 a.m. on a sale day, a shopping assistant's error rate jumps. Logs fill with `ThrottlingException`, retries pile up, and the retries themselves make the throttling worse. The model is fine; the design is not. Resilience for generative AI means expecting limited capacity and planning what happens when a model, a Region or a dependency is slow or unavailable.

## What goes wrong

- **ThrottlingException**: you exceeded a quota, such as requests per minute or tokens per minute for a model, or shared capacity is busy.
- **ServiceUnavailableException** and model timeouts: the service or model cannot serve the request right now.
- **Quotas**: Amazon Bedrock applies per-model, per-Region quotas for requests and tokens per minute (and tokens per day at account level). Long prompts use up a tokens-per-minute quota faster than you expect. Check current values in Service Quotas and request increases there.

## Cross-Region inference

A **cross-Region inference profile** lets Amazon Bedrock send your request to another Region when the source Region is busy, with no change to your code apart from the model ID.

| Profile | Example prefix | Where requests can go |
|---|---|---|
| Geographic | `us.`, `eu.`, `apac.` | Regions inside that geography, so data stays in it |
| Global | `global.` | Any supported commercial Region, usually at a lower price |

Cross-Region inference also gives access to models that are not offered in your source Region. Choose a geographic profile when data residency rules apply, and a global one when they do not and you want the most capacity.

Two traps: the IAM policy must allow the **inference profile** and the **underlying model in every destination Region** the profile can use, and an SCP that denies other Regions (for example with `aws:RequestedRegion`) can block the routed requests. Check the current documentation for the exact resource ARNs.

## Retries with backoff and jitter

Retry throttling and transient errors, but slowly: **exponential backoff** doubles the wait after each failure, and **jitter** adds randomness so thousands of clients do not retry at the same instant. The AWS SDKs do this for you:

- **standard** retry mode: backoff with jitter and a retry quota.
- **adaptive** retry mode: standard plus client-side rate limiting that slows down when throttled.

```python
import boto3
from botocore.config import Config

bedrock = boto3.client(
    "bedrock-runtime",
    region_name="us-east-1",
    config=Config(retries={"mode": "adaptive", "max_attempts": 5}),
)
```

Never retry validation or access errors; they will fail every time.

## Fallback chains and graceful degradation

When retries are exhausted, fall back in order:

1. The same model through a **cross-Region profile**, or a **second model** that passed your tests.
2. A **cached answer** for common questions, or a simpler, rule-based reply.
3. A polite **degraded mode**: "The assistant is busy; your request is queued and you'll get an email."

```python
from botocore.exceptions import ClientError

def answer(messages, model_ids):
    for model_id in model_ids:
        try:
            r = bedrock.converse(modelId=model_id, messages=messages)
            return r["output"]["message"]["content"][0]["text"], model_id
        except ClientError as e:
            if e.response["Error"]["Code"] not in ("ThrottlingException", "ServiceUnavailableException", "ModelTimeoutException"):
                raise
    return "The assistant is busy right now. Please try again in a few minutes.", None
```

## The circuit breaker pattern

Retrying a dependency that is clearly down wastes time and adds load. A **circuit breaker** stops calling it for a while:

- **Closed**: calls flow normally; failures are counted.
- **Open**: after too many failures, calls go straight to the fallback, with no attempt on the failing dependency.
- **Half-open**: after a cool-down, one trial call is allowed. Success closes the circuit; failure opens it again.

On AWS, **AWS Step Functions** orchestrates this with a state store in **Amazon DynamoDB**: the workflow reads the circuit state, a Choice state skips the model call when the circuit is open, a Catch on the model call records the failure and opens the circuit with an expiry time, and a success resets the count. Step Functions can call Amazon Bedrock directly or through a Lambda function.

## Your own endpoints across Regions

If you host a model yourself on **Amazon SageMaker AI**, deploy endpoints in two Regions and use **Amazon Route 53** failover routing with health checks, so traffic moves to the healthy Region.

## Worked example

The shopping assistant now uses the `us.` profile of its model (US data only), the adaptive retry mode with five attempts, and a fallback to a smaller model. A Step Functions circuit breaker opens after repeated failures and serves cached answers for the top questions, and a CloudWatch alarm on `InvocationThrottles` warns the team. On the next sale day, error rates stay low while some answers come from the smaller model.

## Try it

1. In **Amazon Bedrock**, open the cross-Region inference page in us-east-1 and compare a `us.` and a `global.` profile for the same model: note the destination Regions.
2. In CloudShell, create a client with the adaptive retry configuration above and make one Converse call with each profile ID.
3. Open **Service Quotas > Amazon Bedrock** and search for the tokens-per-minute quota of that model.
4. Clean up: nothing was created.

## Exam tips

- A model with limited regional availability or capacity points to **Amazon Bedrock cross-Region inference**; residency rules mean a **geographic** profile.
- `AccessDeniedException` only on routed requests often means IAM or an SCP does not allow the destination Regions.
- `ThrottlingException` calls for **exponential backoff with jitter** (SDK standard or adaptive mode), not tight retry loops.
- "Stop calling a failing model and recover automatically" points to a **Step Functions circuit breaker** with DynamoDB state.

## Key terms

- **Cross-Region inference profile**: a model ID that routes requests across Regions in a geography or globally.
- **Exponential backoff with jitter**: growing, randomised waits between retries.
- **Graceful degradation**: a reduced but useful service when a dependency fails.
- **Circuit breaker**: a pattern that stops calls to a failing dependency, then tests recovery.
