# Cutting Amazon Bedrock cost and latency: prompt caching, prompt routing and latency-optimized inference

A legal assistant answers questions about a 40-page policy document. Every question sends the whole document again, so every call pays for thousands of input tokens the model has already read a minute ago, and waits while it reads them again. Amazon Bedrock has built-in features for exactly this kind of waste: **prompt caching**, **Intelligent Prompt Routing**, **latency-optimized inference** and the choice of **service tier** or **batch**. Each is a setting, not a rebuild.

## Prompt caching: pay once for a long, repeated prefix

Many requests start with the same long content: a system prompt, a reference document, a set of tool definitions, a few-shot example block. With prompt caching, Bedrock stores the processed prefix and reuses it on later requests.

- You mark the end of the stable part with a **cache checkpoint**: a `cachePoint` block in the Converse API, placed in `system`, in `messages` or after `tools`.
- The first request **writes** the cache. Later requests with the **identical prefix** **read** it.
- **Cache reads** are billed at a much lower rate than normal input tokens and return faster, because the model skips re-processing that part. **Cache writes** can cost somewhat more than normal input on some models.
- The cache has a **time to live (TTL)** of 5 minutes by default, and the timer resets on every hit. Some recent models offer a longer TTL option, such as one hour.
- Each model has a **minimum number of tokens** per checkpoint and a limit on checkpoints per request. Check the current prompt caching documentation for supported models and values.

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
policy_text = open("policy.txt").read()

response = client.converse(
    modelId="<inference-profile-id>",
    system=[{"text": policy_text}, {"cachePoint": {"type": "default"}}],
    messages=[{"role": "user", "content": [{"text": "How many leave days do new staff get?"}]}],
)
u = response["usage"]
print(u["inputTokens"], u.get("cacheWriteInputTokens", 0), u.get("cacheReadInputTokens", 0))
```

On the first call you see a large `cacheWriteInputTokens`; on the next calls within the TTL, a large `cacheReadInputTokens` and a small `inputTokens` for the question.

## What breaks a cache

The cache matches the prefix **exactly**. Any change before the checkpoint, even one character, a new timestamp or a reordered tool list, means a new cache write.

- Put **stable content first**: system rules, documents, tool definitions.
- Put **variable content last**: the user's question, today's date, retrieved chunks that change per request.
- Don't insert per-request values (request IDs, times) into the system prompt.
- Keep traffic steady enough that hits arrive within the TTL; a cache that expires between rare calls only adds write cost.

Measure the **cache hit share**: cache read tokens divided by all input tokens. That number tells you whether caching is paying off.

## Intelligent Prompt Routing

A **prompt router** sends each request to one of several models in the same family, based on the predicted response quality and cost. You pass the router ARN as the `modelId`. Use a default router or configure one with the models, a fallback model and the quality difference you accept. Easy requests go to the smaller, cheaper model; hard ones to the larger one. The response shows which model answered.

## Latency-optimized inference

For selected models and Regions, you can request **latency-optimized inference** with `performanceConfig={"latency": "optimized"}` in Converse or InvokeModel. It runs the model on infrastructure tuned for faster responses, which helps when **time to first token** and total response time matter, such as in voice or interactive chat. Pricing can differ from standard inference, so check the current pricing page and the list of supported models.

## Service tiers and batch as cost levers

| Option | Cost | Latency | Use for |
|---|---|---|---|
| **Priority** tier | Higher | Served first | Customer-facing paths that must stay fast under load |
| **Standard** tier | Default | Normal | Most interactive work |
| **Flex** tier | Lower | More tolerant of delay | Background enrichment, non-urgent agents |
| **Batch inference** | About half of on-demand for supported models | Hours, asynchronous | Large jobs from Amazon S3 |

Tiers are chosen **per request**, so one application can use Priority for chat and Flex for background jobs. Check the current pricing page for which models support each option.

## Putting it together

A support assistant with a long policy prompt can cache the policy (lower input cost and faster responses), route simple questions to a smaller model (lower cost per request), use latency-optimized inference on its voice channel, and send nightly summaries to batch. Each feature solves a different kind of waste, and each one can be measured in the `usage` block and CloudWatch metrics.

## Exam tips

- "The same long system prompt or document is sent on every request" points to **prompt caching** with a checkpoint after the stable content.
- "Cache hits dropped after a change" means something **before the checkpoint changed**, such as a timestamp in the system prompt.
- "Route between models of one family by predicted quality" points to **Intelligent Prompt Routing**.
- "Time to first token matters on a supported model" points to **latency-optimized inference**.

## Key terms

- **Cache checkpoint**: the `cachePoint` marker that ends the cached prefix.
- **TTL**: how long a cached prefix stays available without a hit.
- **Prompt router**: a Bedrock resource that chooses a model per request.
- **Service tier**: Priority, Standard or Flex, chosen per request for cost and latency.
