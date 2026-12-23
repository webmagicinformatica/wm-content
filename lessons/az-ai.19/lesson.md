# Quotas, rate limits and scaling: TPM, RPM, 429s and provisioned throughput

A support app works fine all week. On Monday morning a marketing email goes out, traffic triples, and a quarter of the requests fail with **429 Too Many Requests**. The deployment simply ran out of its share of capacity. Knowing how quota works, how to handle a 429 and which way to scale turns that Monday into a non-event.

## How quota works

In Microsoft Foundry, quota for a model is granted **per subscription, per region and per model**, and it is measured in **tokens per minute (TPM)**.

- You **split** that quota across your deployments. You might give most of it to production and a little to a test deployment. The total can't exceed what the region grants.
- **Requests per minute (RPM)** are not set separately. They are **derived from the TPM** you give a deployment, so a deployment with more TPM also accepts more requests. Check the current documentation for the exact ratio for each model.
- Each deployment enforces its own limits. One busy deployment can be throttled while another deployment of the same model is idle.

You see and manage quota in the Foundry portal under **Manage > Quota**. It shows, per model and region, how much quota you have, how much your deployments use, and a way to **request more** when you need it.

## What a 429 means

A **429 Too Many Requests** response means a deployment has hit its TPM or RPM limit for the current window. It is not a crash and it is not permanent. The response usually carries a **retry-after** header that says how long to wait.

Good client behaviour:

1. **Read retry-after** and wait at least that long.
2. If there is no header, use **exponential backoff**: wait 1 second, then 2, then 4, and so on.
3. Add **jitter**, a small random extra delay, so a thousand clients don't all retry at the same moment.
4. Give up after a few attempts and show a helpful message, or queue the work for later.

The `openai` package already retries some errors for you and lets you set `max_retries` on the client. For full control, catch the error yourself:

```python
import random
import time
from openai import RateLimitError

def ask(client, model, prompt, attempts=5):
    for attempt in range(attempts):
        try:
            return client.responses.create(model=model, input=prompt)
        except RateLimitError as err:
            wait = err.response.headers.get("retry-after")
            delay = float(wait) if wait else 2 ** attempt
            time.sleep(delay + random.uniform(0, 1))
    raise RuntimeError("Still rate limited after retries")
```

Retrying only smooths short bursts. If you see 429s all day, you need more capacity, not more retries.

## Agents multiply calls

A chat app makes roughly one model call per user turn. An **agent** does not. One user question can trigger a planning call, two tool calls, a retrieval, and a final answer call, each with the growing conversation as input. So:

- size quota for the agent's **steps**, not just its turns;
- measure tokens per turn in testing, then multiply by expected turns per minute;
- cap the number of steps and tool calls, so one confused conversation can't eat the whole quota.

## The scaling ladder

When load grows, climb one rung at a time:

| Rung | What you do | When it fits |
|---|---|---|
| Raise capacity | Give the deployment more TPM from your quota, or request more quota | Steady growth within one region |
| More deployments | Spread load across several deployments or regions behind your app or a gateway | One deployment or region is the bottleneck |
| Global or Data Zone types | Use **Global Standard** or **Data Zone Standard**, which route requests across many data centres | You want higher default throughput and can accept routing within the zone or globally |
| Provisioned throughput | Buy **provisioned throughput units (PTUs)**: reserved capacity with predictable latency | High, steady, predictable volume |
| Spillover | Add a **spillover deployment** so traffic over your PTUs flows to a standard deployment | Provisioned plus occasional bursts |

Provisioned capacity is billed whether you use it or not, so it suits a workload that is busy all day, not one that peaks once a week. With **spillover**, requests that exceed the provisioned capacity go to a pay-per-token deployment instead of failing. In the Azure CLI, `az cognitiveservices account deployment create` has a `--spillover-deployment-name` parameter for this.

## Batch for big offline jobs

Not everything needs an answer in seconds. A **Batch** deployment takes a file of many requests, processes them asynchronously with a target turnaround of 24 hours, and costs less than standard calls. It uses its own quota, so a large overnight job does not steal capacity from your live app.

## A worked example

A team runs an agent that averages four model calls per user turn. Testing shows about 3,000 tokens per call. At peak they expect 20 turns a minute:

- 20 turns x 4 calls x 3,000 tokens = 240,000 tokens per minute at peak.
- That is the TPM to plan for, not the 60,000 a one-call chat app would need.
- They give the production deployment that capacity, keep retry logic with backoff for short spikes, and move nightly report generation to Batch.

## Try it

1. In the Microsoft Foundry portal, open **Manage > Quota** and find a model you use. Note your quota and how much is allocated.
2. Open one of your deployments and look at its TPM setting.
3. Lower a test deployment's TPM to a small value and send several quick requests from the playground or a script until you see a 429.
4. Run the `ask` function above against that deployment and watch it wait and retry.
5. Clean up: set the deployment's TPM back, or delete the test deployment.

## Exam tips

- Quota is **per subscription, region and model**, in TPM; RPM follows from TPM.
- A **429** means a limit was hit: respect **retry-after**, back off exponentially, add jitter.
- "Predictable latency for steady high volume" points to **provisioned throughput (PTUs)**; "handle bursts above PTUs" points to **spillover**.
- "Large offline job at lower cost" points to **Batch**.
- For agents, plan quota for **every step and tool call**, not one call per turn.

## Key terms

- **TPM**: tokens per minute, the unit of model quota.
- **RPM**: requests per minute, derived from a deployment's TPM.
- **429 Too Many Requests**: the response when a deployment hits its rate limit.
- **Exponential backoff with jitter**: waiting longer after each failure, plus a small random delay.
- **PTU**: provisioned throughput unit, reserved model capacity billed whether used or not.
- **Spillover deployment**: a standard deployment that takes traffic above a provisioned deployment's capacity.
