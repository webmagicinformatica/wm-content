# Cutting cost without cutting quality: routing, cascades, batching and prompt trimming

Finance asks you to halve the helpdesk's model bill. The quickest way is to switch everything to the smallest model and cut the prompt in half. You would hit the target, and a week later support tickets would double. Cost work on LLM features is only done when quality is shown to hold. This page covers the main levers and how to prove each one is safe.

## Right-size the model

The biggest lever is usually the model itself. Prices per token can differ by an order of magnitude or more between small and large models from the same provider. Many requests, such as short FAQ answers, classification or extraction, don't need the largest model.

- Run your eval set against a smaller model, per tag, not just overall.
- Use the large model only for the tags where evals show it is needed.
- Re-check when providers release new small models; the trade-off moves over time.

## Routing and cascades

| Approach | How it works | Trade-off |
|---|---|---|
| **Routing** | Rules or a small classifier send each request to the cheapest model likely to succeed | The router can misjudge; evaluate it as its own component |
| **Cascade** | Try the small model first; escalate to the large model when confidence is low or a check fails | Escalated requests pay twice and wait longer |

A simple router for the helpdesk:

```python
FAQ_TOPICS = {"export", "password", "offline"}

def pick_model(question: str, topic: str) -> str:
    if len(question.split()) <= 12 and topic in FAQ_TOPICS:
        return "qwen2.5:0.5b"   # short FAQ-style question
    return "qwen2.5:1.5b"       # everything else
```

A cascade adds a check after the small model's answer, for example "is the JSON valid?", "does it cite a source?", or a confidence score, and calls the larger model only when the check fails. Track the escalation rate: if most requests escalate, the cascade costs more than calling the large model directly.

## Trim tokens

Every token you add to each request is paid on every request:

- **Shorter system prompts**: remove duplicated rules and long examples the model doesn't need; test each removal with evals.
- **Fewer, smaller retrieved chunks**: three good chunks often beat eight mediocre ones, for both cost and quality.
- **Summarised chat history**: keep the last few turns verbatim and a short summary of the rest, instead of resending everything.
- **`max_tokens` limits** on output, and instructions to answer concisely; output tokens are the expensive ones.

## Caching

Two caches, covered in more depth with caching:

- **prompt caching** for a long, stable prefix: keep the system prompt and fixed content first so the discounted cached rate applies;
- **response caching** for repeated questions, with the model and prompt version in the key.

## Batch APIs

Work that can wait, such as nightly summaries, tagging old tickets or offline evals, can go through a provider's **batch API**: you submit many requests at once and get results later, within a stated window. Major providers often price batch work at around half the normal rate; check your provider's current terms and limits. Batch suits work with no user waiting; never interactive chat.

## Every saving is a change

Each lever changes behaviour, so treat it like any release:

1. Run the eval suite **before and after** and compare pass rate per tag, not only overall.
2. Compare cost per request and latency on the same eval run.
3. Release behind a flag or canary and watch the online quality score.
4. Keep the change only if quality holds; otherwise adjust or revert.

## Worked example

The helpdesk team tries three changes in turn and records them in `docs/cost.md`:

| Change | Cost per request | Eval pass rate |
|---|---|---|
| Baseline (all 1.5B) | 100% | 11/12 |
| Router: short FAQs to 0.5B | about 70% | 11/12 |
| Also cut retrieved chunks from 4 to 2 | about 55% | 9/12 |

The router keeps quality; cutting chunks loses two cases about sharing. They keep the router, revert the chunk change and try trimming the system prompt instead. The numbers are illustrative; yours come from your own eval runs.

## Try it

1. Pick a feature and estimate which share of its requests are simple enough for a small model.
2. Write a routing rule for them and an eval tag to check it.
3. List three ways to trim its input tokens.
4. Decide which of its workloads could use a batch API.

## Common mistakes

- Switching models with no eval run, then finding out from users.
- Looking at the overall pass rate while one tag collapses.
- Cascades that escalate almost everything.
- Cutting retrieved context that the answers depended on.
- Using batch APIs for work someone is waiting for.

## Key terms

- **Routing**: sending each request to a chosen model by rules or a classifier.
- **Cascade**: trying a cheap model first and escalating on failure or low confidence.
- **Prompt trimming**: reducing the tokens sent with each request.
- **Batch API**: asynchronous bulk processing at a lower price, with delayed results.
- **Escalation rate**: the share of cascade requests that need the larger model.
