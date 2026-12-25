# Running costs in production: caching, per-user limits and model routing

The first monthly bill for your assistant arrives, and it is higher than the whole pilot cost. Nobody can say which feature, which users or which prompts spent the money. Cost control in production starts with measuring, then pulls a few well-known levers.

## Know your unit cost

A total bill tells you little. A **unit cost** tells you whether the product makes sense:

- **cost per request**: tokens in and out times the model's prices, plus embeddings and tool calls;
- **cost per active user** per day or month;
- **cost per resolved ticket** (or per document processed, per task completed): the number the business cares about.

You get these from your own usage log: one line per model call with the request id, user, feature, model, input and output tokens, and latency. Prices come from the provider's current pricing page; keep them in one table in your code and update it when they change.

## Caching layers

| Layer | What it reuses | Good for |
|---|---|---|
| **Provider prompt caching** | the processed form of a stable prompt prefix (system prompt, tool definitions, a long document) | long, repeated prefixes; cached input tokens are billed at a lower rate by providers that offer it (check the pricing page) |
| **Response caching** | the whole answer to the same (or normalised) question | FAQs and repeated questions; key the cache on the question, the prompt version and the model |
| **Embedding cache** | vectors for text you have already embedded | re-indexing unchanged documents |

To benefit from prompt caching, put stable content **first** and changing content (the user's question, retrieved chunks) **last**. Expire response caches when the source documents or the prompt change, and never share a cached answer across users when it contains personal data.

## Per-user and per-tenant limits

One script, one heavy user or one runaway loop can spend a day's budget in an hour. Enforce limits in code:

- requests per minute and **tokens per day** for each user, and for each tenant (customer organisation);
- a **friendly message** when a limit is hit ("You've reached today's limit. It resets at midnight."), with HTTP status 429;
- higher limits for **paid tiers**, so heavy users can pay for what they use.

## Model routing and cascades

Many questions are easy. **Routing** sends each request to the cheapest model that can handle it: a small fast model for classification, extraction and simple answers, a larger model only for hard reasoning. A **cascade** tries the small model first and escalates when a check fails (low confidence, failed validation, an "I don't know").

Routing changes quality, so check every routing rule with your **evaluation set** before and after: a cheaper answer that is wrong costs more in support time than it saved.

## Batch and off-peak work

Not everything needs an answer in two seconds. Nightly summaries, re-indexing, evaluation runs and bulk classification can go through a provider's **batch API**, where offered, usually at a lower price with results within hours, or run off-peak on your own capacity.

## Review costs weekly

Once a week, look at:

- **top users, features and prompts by spend**;
- cost per request and per resolved ticket compared with last week;
- cache hit rates and how often the router escalates.

Set **budget alerts** in your cloud and provider accounts, and an alert on cost per hour in your own monitoring.

## Worked example

A support assistant logs every call. The weekly review shows one feature, "summarise the whole conversation", sends the full history on every turn. The team:

1. moves the long, stable system prompt and tool list to the start of the prompt so the provider can cache it;
2. caches answers to the 50 most common questions for a day, keyed by prompt version;
3. adds a daily token limit per user with a friendly message;
4. routes simple order-status questions to a small model, after checking the evaluation set shows no drop in accuracy.

Each change is measured on its own, so the team knows which lever helped and by how much.

## Try it

1. Take a usage log (or create a few lines by hand) with user, feature, model and token counts.
2. Write a small script that multiplies tokens by an illustrative price table and prints cost per request, per user and per day.
3. Sort users by spend and find the top three.
4. Nothing to clean up beyond the files you created.

## Common mistakes

- Looking only at the total bill, never at unit cost.
- Putting the user's question before the system prompt, which defeats prefix caching.
- Routing to a cheaper model without running the evaluation set.
- Limits written in the prompt ("answer briefly") instead of enforced in code.

## Key terms

- **Unit cost**: cost per request, user or completed outcome.
- **Prompt caching**: the provider reusing the processed prefix of a prompt.
- **Cascade**: trying a small model first and escalating when needed.
- **Batch API**: asynchronous processing of many requests, usually at a lower price.
