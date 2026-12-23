# Token economics: estimating, tracking and cutting tokens

Your internal assistant is a success: usage triples in a month. Then the bill arrives, and it has grown faster than usage. When you look at one request, the user's question is 30 tokens, but the request sends 6,000: a long system prompt, the whole chat history, ten retrieved chunks and every tool definition, every time. On Amazon Bedrock you pay per input and output token, so every token you send without a reason is money spent without a reason.

## Where the tokens go

A typical request to a RAG assistant or agent contains:

| Part | Why it grows |
|---|---|
| **System prompt** | Rules and examples added over time, rarely removed |
| **Conversation history** | Sent again on every turn, because the Converse API is stateless |
| **Retrieved context** | Too many chunks, or chunks that are too large |
| **Tool definitions** | Every tool's name, description and schema, even when the turn needs none |
| **Output** | Long answers, repeated preambles, no length limit |

Input tokens usually dominate in RAG and chat. Output tokens usually cost more per token than input tokens, so long answers matter too; check the current Amazon Bedrock pricing page for your model.

## Estimate before, measure after

- **Before a call**: estimate from samples. Send a few typical requests, read `usage.inputTokens`, and work out tokens per part. Use the estimate to reject inputs that would overflow the context window, and to forecast cost: requests per day x tokens per request x price per token.
- **After a call**: every Converse response has a `usage` block with `inputTokens`, `outputTokens` and `totalTokens` (plus cache read and write counts when prompt caching is on). Log it with the request ID, user and feature.
- **In aggregate**: CloudWatch publishes `InputTokenCount` and `OutputTokenCount` in the `AWS/Bedrock` namespace per model ID, and model invocation logs record usage per call for Logs Insights queries.

```python
response = client.converse(modelId=MODEL_ID, messages=messages, system=system,
                           inferenceConfig={"maxTokens": 400})
usage = response["usage"]
cloudwatch.put_metric_data(
    Namespace="GenAI/Costs",
    MetricData=[
        {"MetricName": "InputTokens", "Value": usage["inputTokens"],
         "Dimensions": [{"Name": "Feature", "Value": "policy-qa"}]},
        {"MetricName": "OutputTokens", "Value": usage["outputTokens"],
         "Dimensions": [{"Name": "Feature", "Value": "policy-qa"}]},
    ],
)
```

## Cost per request and per user

Total spend is not enough to manage. Track **cost per request**, **cost per user** and **cost per feature**, so you can see which feature or customer drives growth, and trim there first. Save a baseline of tokens per request and a quality score before any change, and compare every change with it. For attribution across teams:

- Create **application inference profiles** for each team or application and attach **cost allocation tags**; their usage then appears separately in AWS Cost Explorer and the Cost and Usage Report.
- Add custom metric dimensions (feature, tenant) as in the example above.

## Cutting tokens without hurting quality

- **Context window optimisation**: retrieve more candidates, rerank, and send only the best few chunks; use smaller chunks; drop chunks below a relevance score.
- **History management**: keep the last few turns and a short summary of older ones, instead of the full transcript.
- **Prompt compression**: remove repeated rules, long examples the model no longer needs, and polite filler. Test every cut against your evaluation set.
- **Tool pruning**: send only the tools relevant to the current step.
- **Response size controls**: set `maxTokens`, and ask for a format ("three bullets, no introduction").

## Worked example: 6,000 tokens down to 2,000

| Part | Before | Change | After |
|---|---|---|---|
| System prompt | 1,500 | Removed duplicate rules and two of four examples | 600 |
| History | 2,000 | Last two turns plus a summary | 500 |
| Retrieved context | 2,000 (10 chunks) | Rerank and keep the best four | 800 |
| Tool definitions | 500 (8 tools) | Send only the 2 relevant tools | 100 |
| **Total input** | **6,000** | | **2,000** |

Input tokens fall by two thirds. The team re-ran its evaluation set after each change and kept only the cuts that did not lower answer quality. Fewer, better chunks often improve answers, because the model has less irrelevant text to ignore.

## Try it

1. In AWS CloudShell, call `aws bedrock-runtime converse` with a low-cost model and a short question; note `inputTokens`.
2. Add a long system prompt with `--system '[{"text": "..."}]'` and call again; compare `inputTokens`.
3. Add `--inference-config maxTokens=50` and compare `outputTokens`.
4. Nothing to clean up: the calls cost a fraction of a cent.

## Exam tips

- "Cost grows faster than usage in a RAG app" points to **retrieved context and history**: fewer, better chunks and summarised history.
- "Attribute Bedrock cost to teams" points to **application inference profiles with cost allocation tags**.
- `stopReason` `max_tokens` means `maxTokens` cut the answer; raise it or ask for a shorter format.
- Token metrics per model are `InputTokenCount` and `OutputTokenCount` in **CloudWatch**.

## Key terms

- **Token**: the unit of text a model reads and writes, and the unit of on-demand pricing.
- **Context window**: the maximum number of tokens a model can take in one request.
- **Prompt compression**: shortening a prompt while keeping its effect.
- **Application inference profile**: your own profile for a model, used to track and tag usage.
