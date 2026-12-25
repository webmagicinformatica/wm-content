# Lab: Cut Amazon Bedrock cost and latency with prompt caching and a smaller model

## Goal

Measure two of the biggest levers on generative AI cost from CloudShell: **prompt caching** for a long, repeated system prompt, and **right-sizing the model** for a simple task. You read the token counts and latency that the Converse API returns and turn them into a design decision.

## Where and cost

- Your own AWS account: AWS CloudShell in us-east-1.
- About 25 minutes.
- Cost: under US$0.01. About ten calls to Amazon Nova Micro and Amazon Nova Lite with a prompt of about 2,000 tokens; these are among the lowest-priced models on Bedrock. Nothing is left running.

## Before you start

- Watch the lesson "Cutting Amazon Bedrock cost and latency: prompt caching, prompt routing and latency-optimized inference".
- Sign in as your admin identity in **us-east-1** and open CloudShell.
- Amazon Nova models in us-east-1 are called through the `us.` cross-Region inference profiles used below. If a call says the model is not available, check **Amazon Bedrock > Model catalog** for the current Nova IDs.

## Step 1: Build a long, fixed system prompt

A support assistant usually carries a long policy text on every call. Generate one of about 2,000 tokens, and mark the end of it with a cache checkpoint:

```bash
POLICY=$(for i in $(seq 1 60); do
  printf 'Rule %d: when a customer asks about order type %d, check the order date, confirm the delivery address, offer the standard refund window and record the case number in the ticket. ' $i $i
done)
jq -n --arg t "$POLICY" '[{text: ("You are a support assistant. Follow these rules exactly. " + $t)}, {cachePoint: {type: "default"}}]' > system-cached.json
jq -n --arg t "$POLICY" '[{text: ("You are a support assistant. Follow these rules exactly. " + $t)}]' > system-plain.json
cat > msg.json <<'JSON'
[{"role":"user","content":[{"text":"Which rule applies to order type 17? Answer in one sentence."}]}]
JSON
```

The `cachePoint` block says: cache everything before this point. Amazon Nova models need at least about 1,000 tokens before a checkpoint, which is why the prompt is long.

## Step 2: Call without caching

```bash
call() { aws bedrock-runtime converse --model-id $1 --system file://$2 --messages file://msg.json \
  --inference-config maxTokens=80 \
  --query '{in:usage.inputTokens,out:usage.outputTokens,cacheRead:usage.cacheReadInputTokens,cacheWrite:usage.cacheWriteInputTokens,ms:metrics.latencyMs}' --output json; }
call us.amazon.nova-micro-v1:0 system-plain.json
call us.amazon.nova-micro-v1:0 system-plain.json
```

Both calls show `in` around 2,000 and `cacheRead` and `cacheWrite` as `null` or 0. You pay full input price for the whole policy every time.

## Step 3: Call with a cache checkpoint

```bash
for n in 1 2 3; do call us.amazon.nova-micro-v1:0 system-cached.json; sleep 2; done
```

- The first call shows `cacheWrite` around 2,000 and a small `in`: the prefix was written to the cache.
- The next calls show `cacheRead` around 2,000 and a small `in`: the prefix was read from the cache, which is billed at a fraction of the normal input rate and usually returns faster (compare `ms`).

If a later call shows another `cacheWrite` instead of a `cacheRead`, the request reached a different server or Region of the inference profile; run it again. A cache hit is never guaranteed, and the cache expires after 5 minutes without a hit. Total input tokens are `in + cacheRead + cacheWrite`.

## Step 4: Compare models for the same task

```bash
call us.amazon.nova-lite-v1:0 system-cached.json
call us.amazon.nova-lite-v1:0 system-cached.json
```

Run the same question through Nova Lite and compare its answer and latency with Nova Micro's. For a lookup like this, both answer correctly. Open the **Amazon Bedrock pricing** page and compare the input, output and cache-read prices of the two models: the smaller model costs a fraction per token, so paying for the larger one only makes sense where quality needs it. **Intelligent prompt routing** applies the same idea per request: a router sends each prompt to the cheaper or the stronger model of one family based on predicted quality.

## Step 5: Work out the saving

Fill in, with the prices from the pricing page (per million tokens):

- Without caching, 10,000 calls a day × 2,000 policy tokens = 20 million input tokens a day at the input price.
- With caching and a high hit rate, those tokens are mostly billed at the cache-read price, plus a few cache writes.
- Write down which change saves more for this workload, caching or the smaller model, and whether they combine.

## Check your work

- Without a checkpoint, every call paid for about 2,000 input tokens.
- With a checkpoint, later calls showed about 2,000 `cacheRead` tokens and few normal input tokens.
- You compared Nova Micro and Nova Lite on the same task and estimated a daily saving.

## Clean up

Nothing to delete: these were on-demand calls. Remove the files with `rm system-*.json msg.json` if you like.

## Troubleshooting

- **`ValidationException: ... cachePoint`:** the model does not support explicit caching; use a model from the prompt caching table in the Bedrock User Guide.
- **`cacheWrite` stays 0:** the text before the checkpoint is too short for the model's minimum; increase `seq 1 60` to `seq 1 90`.
- **`AccessDeniedException`:** your identity needs `bedrock:InvokeModel` on the inference profile and the underlying models.
- **`jq: command not found`:** run the lab in CloudShell, which includes `jq`.
