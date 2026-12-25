# Lab: Hit a rate limit on purpose, handle 429s with retries and read your quota

**Goal:** see how quota and rate limits shape a model workload: create a deployment with a tiny tokens-per-minute (TPM) limit, send requests until it returns `429 Too Many Requests`, read the rate-limit headers, handle the 429s with backoff, and check your quota and the cost footprint.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Microsoft Foundry portal. About 30 minutes. About 30 very short requests cost well under a cent; requests rejected with 429 aren't billed.

**Before you start:** have `rg-ai103-labs`, your Foundry resource (`ai103-xx-foundry`: use your own name) and the `~/ai103` virtual environment with `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` exported. Run `source ~/ai103/bin/activate && mkdir -p ~/limits && cd ~/limits`.

## 1. Create a deployment with a tiny limit

```bash
RG=rg-ai103-labs
AI=ai103-xx-foundry
VERSION=$(az cognitiveservices account deployment show -g $RG -n $AI --deployment-name $MODEL_DEPLOYMENT \
  --query properties.model.version -o tsv)
MODEL=$(az cognitiveservices account deployment show -g $RG -n $AI --deployment-name $MODEL_DEPLOYMENT \
  --query properties.model.name -o tsv)
az cognitiveservices account deployment create -g $RG -n $AI --deployment-name chat-tiny \
  --model-name $MODEL --model-version "$VERSION" --model-format OpenAI \
  --sku-name GlobalStandard --sku-capacity 1
az cognitiveservices account deployment show -g $RG -n $AI --deployment-name chat-tiny \
  --query "properties.rateLimits" -o table
```

Capacity `1` means 1,000 tokens per minute. The last command lists the limits derived from it: a token limit and a request limit per time window (the request limit depends on the model).

## 2. Send requests until you're throttled

The OpenAI client normally retries 429s for you. Turn that off to see the raw responses:

```bash
cat > burst.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
import openai as oai

with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    client = project.get_openai_client().with_options(max_retries=0)
    for i in range(1, 21):
        try:
            raw = client.responses.with_raw_response.create(
                model="chat-tiny", input="Write one sentence about bicycles.", max_output_tokens=200)
            r = raw.parse()
            print(i, "OK  tokens:", r.usage.total_tokens,
                  "remaining-tokens:", raw.headers.get("x-ratelimit-remaining-tokens"),
                  "remaining-requests:", raw.headers.get("x-ratelimit-remaining-requests"))
        except oai.RateLimitError as e:
            print(i, "429 retry-after:", e.response.headers.get("retry-after"), "s")
PY
python burst.py
```

Expected: the first few calls print `OK` with the remaining token and request counts falling, then `429` lines with a `retry-after` value in seconds. Which limit you hit first (tokens or requests) depends on the model. The headers are how a client knows how close it is to the limit before it's throttled.

## 3. Handle the 429s

Now let the client retry with exponential backoff, honouring `retry-after`:

```bash
cat > steady.py <<'PY'
import os, time
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    client = project.get_openai_client().with_options(max_retries=6)
    start = time.time()
    for i in range(1, 9):
        r = client.responses.create(model="chat-tiny", input="Write one sentence about bicycles.", max_output_tokens=200)
        print(f"{i} OK after {time.time() - start:.0f}s, tokens {r.usage.total_tokens}")
PY
python steady.py
```

Expected: all eight calls succeed, but some take much longer because the client waited and retried. No request fails, and none is billed twice. This is the trade-off: retries protect correctness, but the real fix for sustained 429s is more capacity, fewer tokens per request (shorter prompts, a lower `max_output_tokens`) or spreading load across deployments.

## 4. Read your quota and usage

1. In Cloud Shell, list how much of your quota your deployments use in this region:

   ```bash
   LOC=$(az cognitiveservices account show -g $RG -n $AI --query location -o tsv)
   az cognitiveservices usage list -l $LOC --query "[?contains(name.value, '$MODEL')].{name:name.value, used:currentValue, limit:limit}" -o table
   ```

   Each row is a quota (for example the Global Standard TPM for your model) with how much your deployments have taken and the limit for the subscription in this region. Creating deployments takes from it; idle Global Standard deployments don't cost money, but they hold quota.
2. In the Foundry portal, open your project and find **Quota** (under **Management center** or **Operate**, depending on the layout). Find your model and deployment type, and see the same numbers with the option to **Request quota increase**.
3. In the Azure portal, open the Foundry resource > **Monitoring > Metrics** and chart **Azure OpenAI Requests** (or **Model Requests**) split by **StatusCode** for the last 30 minutes. The 429s from step 2 appear next to the 200s.

## 5. Think about the cost footprint

Answer these for your own app:

- **Pay per token or reserve capacity?** Standard and Global Standard bill per token with shared capacity; **provisioned throughput** (PTU) reserves capacity for predictable latency at a fixed hourly price. Spiky or low traffic suits per-token; steady high traffic may suit PTU.
- **Which levers cut tokens?** A smaller model for simple tasks, shorter system prompts, `max_output_tokens`, caching repeated answers, and batch deployments (asynchronous, lower price) for work that can wait.

## Check your work

- `burst.py` printed several `OK` lines with falling remaining counts, then at least one `429` with a `retry-after` value.
- `steady.py` completed all eight calls.
- You found your model's quota in the CLI or portal and saw the 429s in the metrics chart.

## Clean up

```bash
az cognitiveservices account deployment delete -g $RG -n $AI --deployment-name chat-tiny
```

Keep your main deployments and the virtual environment for the later labs.

## Troubleshooting

- **No 429 at all:** your model has a higher request allowance than expected. Run `burst.py` twice in a row, or raise the loop to 40 requests.
- **`InsufficientQuota` when creating `chat-tiny`:** your quota for this model is used up by other deployments. Lower another deployment's capacity in the portal, or delete the deployment from the deployment lab if it still exists.
- **`az cognitiveservices usage list` prints nothing:** remove the `--query` to see all rows, and look for your model's name in a different form (for example with dots replaced by dashes).
