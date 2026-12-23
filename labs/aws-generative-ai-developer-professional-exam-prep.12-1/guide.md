# Lab: Measure prompt caching savings

**Goal**: add a cache checkpoint after a long system prompt, call the Converse API several times, and measure how many input tokens are read from the cache and how latency changes. Then break the cache on purpose and see it written again.

**Where and cost**: your own AWS account, AWS CloudShell, Region US East (N. Virginia) us-east-1. About 15 minutes (plus an optional 6-minute wait). A handful of calls with a few thousand input tokens and short answers costs a few cents at most; cache reads are billed below normal input tokens. Check the current Amazon Bedrock pricing page for your model.

## Before you start

1. Open **Amazon Bedrock > Model catalog** (or the prompt caching page of the Amazon Bedrock documentation) and pick a low-cost text model that **supports prompt caching**, such as a Claude Haiku model or an Amazon Nova model listed there. Note its **minimum tokens per cache checkpoint**: the policy in this lab is several thousand tokens, which is above the minimum for the listed models.
2. Copy the model's **US cross-Region inference profile ID**. If you choose an Anthropic model for the first time, submit the one-time use case form when the console asks.

## 1. Create a long system prompt

1. Open **AWS CloudShell** from the console toolbar and make sure the Region is us-east-1.
2. Generate an illustrative policy of a few thousand words:

```bash
mkdir -p ~/cache-lab && cd ~/cache-lab
python3 - <<'PY'
rules = [f"Rule {i}: Staff in team {i} may claim travel costs up to the limit their manager sets, "
         f"must submit receipts within {i % 20 + 5} days, and must book economy class unless a manager "
         f"approves an exception in writing." for i in range(1, 121)]
open("policy.txt", "w").write("Example Corp travel and expense policy.\n" + "\n".join(rules))
PY
wc -w policy.txt
```

   `wc` reports about 4,300 words.

## 2. Add a cache checkpoint and call three times

1. Create the script (replace the model ID):

```bash
cat > cache_test.py <<'PY'
import os, time
import boto3

MODEL_ID = "<inference-profile-id>"
client = boto3.client("bedrock-runtime", region_name="us-east-1")
policy = open("policy.txt").read()
if os.environ.get("CHANGE_POLICY"):
    policy = policy.replace("Example Corp", "Example Corporation", 1)

questions = [
    "How many days does team 7 have to submit receipts?",
    "Can team 12 book business class?",
    "Who sets the travel limit for team 3?",
]
totals = {"input": 0, "write": 0, "read": 0}
for q in questions:
    start = time.perf_counter()
    r = client.converse(
        modelId=MODEL_ID,
        system=[{"text": policy}, {"cachePoint": {"type": "default"}}],
        messages=[{"role": "user", "content": [{"text": q}]}],
        inferenceConfig={"maxTokens": 80, "temperature": 0},
    )
    ms = (time.perf_counter() - start) * 1000
    u = r["usage"]
    w, rd = u.get("cacheWriteInputTokens", 0), u.get("cacheReadInputTokens", 0)
    totals["input"] += u["inputTokens"]; totals["write"] += w; totals["read"] += rd
    print(f"input={u['inputTokens']:>5} write={w:>5} read={rd:>5} {ms:>6.0f} ms  {q}")

all_input = totals["input"] + totals["write"] + totals["read"]
print(f"Share of input tokens read from cache: {totals['read'] / all_input:.0%}")
PY
python3 cache_test.py
```

2. Read the three lines:
   - **Call 1**: a large `write` (the policy) and `read=0`. The cache was written.
   - **Calls 2 and 3**: `write=0` and a large `read`; `input` is only the short question. Latency is usually lower than on call 1.
   - The last line shows the share of input tokens read from the cache, roughly two thirds for three calls.

The cache point is the `{"cachePoint": {"type": "default"}}` block right after the policy text. Everything before it is the cached prefix; the question comes after it, so changing the question doesn't break the cache.

## 3. Break the cache

Choose one:

- **Change the prefix**: run `CHANGE_POLICY=1 python3 cache_test.py`. One word before the checkpoint differs, so call 1 shows a new `write`, and calls 2 and 3 read the new cache.
- **Let it expire**: wait more than 5 minutes (the default time to live), then run `python3 cache_test.py` again. Call 1 writes the cache again.

## 4. Work out the savings

With your numbers, compare:

- **Without caching**: every call would send the full policy as normal input tokens.
- **With caching**: one write, then cheap reads.

For example, with a 6,000-token policy and three calls, about 12,000 of the 18,000 policy tokens are cache reads. Multiply reads, writes and normal input by your model's prices from the pricing page to see the cost difference. More calls within the time to live mean a bigger saving.

If `write` and `read` stay at 0 on every call, the model may not support prompt caching, or the prefix is below its minimum tokens per checkpoint. Check the prompt caching documentation and try a listed model.

## Check your work

- The first call shows **cache write tokens**.
- The next calls show **cache read tokens** and usually **lower latency**.
- Changing the system text (or waiting past the time to live) causes a **new write**.

## Clean up

Nothing in AWS was created. Delete the lab folder if you like:

```bash
rm -rf ~/cache-lab
```
