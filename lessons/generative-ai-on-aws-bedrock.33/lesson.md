# Scaling and resilience: quotas, throttling, retries and capacity

Ridgeway Gear launches its winter sale. At 9 a.m. traffic triples, and a share of customers see "Something went wrong". The logs are full of `ThrottlingException`. Nothing is broken: the application hit its quota, and it had no plan for that. This page shows how quotas work, how to handle throttling, and which capacity options keep an application working under load.

## Quotas

On `bedrock-runtime`, Amazon Bedrock applies quotas **per model and per Region**, mainly:

- **requests per minute** (RPM), and
- **tokens per minute** (TPM).

You can see your current values, and request increases, in **Service Quotas**. Quota values differ by model and account, so check them rather than assuming.

The `bedrock-mantle` endpoint works differently: it uses **fair-share scheduling** with higher starting limits.

Remember that long prompts use up tokens-per-minute quota fast, so before you ask for a bigger quota, check how many tokens each request really uses. Trimming a prompt is faster than waiting for an increase. A prompt change that doubles the answer length can halve the number of requests you can serve.

## Throttling

When you exceed a quota, Bedrock returns **`ThrottlingException`** (HTTP 429). It means *slow down and try again*, not *this request is wrong*.

The fix is **retries with exponential backoff and jitter**: wait a little, then longer, with some randomness so many clients don't retry at the same instant. You don't need to write this yourself: the AWS SDKs do it. In boto3, choose the **standard** or **adaptive** retry mode; adaptive also slows the client down when it sees throttling, which helps everyone sharing the quota. The worst response is a tight loop that retries instantly: it sends even more requests into a quota that is already full.

## Worked example: retries and a fallback model

```python
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

cfg = Config(retries={"max_attempts": 6, "mode": "adaptive"})
client = boto3.client("bedrock-runtime", region_name="us-east-1", config=cfg)

def ask(messages):
    for model in ["us.amazon.nova-2-lite-v1:0", "us.amazon.nova-lite-v1:0"]:
        try:
            return client.converse(modelId=model, messages=messages,
                                   inferenceConfig={"maxTokens": 400})
        except ClientError as e:
            if e.response["Error"]["Code"] != "ThrottlingException":
                raise
    raise RuntimeError("All models are throttled; queue the request and try later.")

reply = ask([{"role": "user", "content": [{"text": "Do you ship to Canada?"}]}])
print("".join(b["text"] for b in reply["output"]["message"]["content"] if "text" in b))
```

What it does:

1. The SDK retries each call up to six attempts with backoff, in adaptive mode.
2. If the main model is still throttled, `ask` falls back to a second model that your evaluation has approved.
3. Other errors are raised, not hidden.
4. `maxTokens` caps each answer, which protects the tokens-per-minute quota.

Retries handle a short burst; during a long peak, the second approved model keeps customers answered.

## Cross-Region inference profiles

A **cross-Region inference profile** (`us.` or `global.`) spreads requests across several Regions, which gives more headroom at peak. The model ID in the code above already uses the `us.` profile. A `global.` profile gives the most capacity, with the data-residency trade-off covered with inference options.

## Design for limits

- **Cap `maxTokens`** to what an answer needs.
- **Queue non-urgent work** and run it with **batch inference** or the **Flex** tier.
- **Cache answers** to repeated questions ("what are your store hours?") in your application.
- **Fall back** to another approved model when one is throttled.

Each of these reduces the load on your quota, so the requests that really need the model get through first.

## Capacity choices

| Option | Fits |
|---|---|
| On-demand (Standard) | Most traffic, with retries |
| Priority tier | Latency-sensitive traffic, at a premium |
| Reserved tier | Steady high volume, with a term |
| Provisioned Throughput | Steady high volume, or custom models; billed by the hour |

## Before launch

**Load-test** with realistic prompts and traffic, a few times the normal peak. Watch **InvocationThrottles**, latency and errors in CloudWatch, and keep a throttle alarm after launch. A load test also tells you whether your fallback really works, which is better learned before the sale than during it.

## Try it

1. Open Service Quotas in the console, choose Amazon Bedrock, and find the tokens-per-minute quota for one Nova model in us-east-1.
2. Save the worked example as `resilient.py` in CloudShell and run it with `python3 resilient.py`.
3. Nothing is created, so there is nothing to clean up.

## Common mistakes

- Catching `ThrottlingException` and failing immediately instead of retrying with backoff.
- Retrying in a tight loop with no backoff, which makes throttling worse.
- Requesting quota increases without first capping tokens and using a cross-Region profile.
- A fallback model nobody has evaluated.

## Key terms

- **Quota**: a limit on requests or tokens per minute, per model and Region.
- **ThrottlingException**: the HTTP 429 error returned when you exceed a quota.
- **Exponential backoff with jitter**: waiting longer after each retry, with randomness.
- **Adaptive retry mode**: a boto3 mode that also slows the client when throttled.
- **Fair-share scheduling**: how `bedrock-mantle` shares capacity between callers.
