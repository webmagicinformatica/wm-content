# Cut your LLM bill: prompt caching, batch APIs and token budgets

The support assistant works, and the finance team has questions. Each request sends a long system prompt, the tool definitions, five retrieved help pages and the whole conversation so far, and most of that text is identical from one call to the next. You are paying, every time, to send the same words again.

Cutting the bill is not about one trick. It is about knowing where the tokens go, then using the right tool for each part: prompt caching, batch processing, token budgets and model routing, each measured before and after.

## Where the tokens go

A typical request is built from stacked blocks:

| Block | Changes how often | Typical size |
|---|---|---|
| System prompt (instructions) | Rarely | Medium to large |
| Tool definitions | Rarely | Medium |
| Retrieved documents | Per question | Large |
| Conversation history | Grows every turn | Grows without limit |
| The user's question | Every call | Small |
| The answer (output) | Every call | Small to medium, at a higher price per token |

Everything except the answer is input, and all of it is sent again on every call.

## Prompt caching

Providers can **cache the processed form of a prompt prefix**, the stable beginning of the prompt, and reuse it on the next call that starts with exactly the same text. Cached input is billed at a large discount and is processed faster, which also lowers time to first token.

To benefit:

- **Put the stable part first**: instructions, tool definitions, long reference text. Put the parts that change (retrieved passages for this question, the latest message) at the end.
- **Keep the prefix byte-for-byte identical**: a timestamp or a user name near the top of the system prompt breaks the cache on every call.
- **Know your provider's rules**: some cache automatically above a minimum prompt length; others need you to mark **cache breakpoints** in the request. Writing to the cache can cost more than normal input with some providers (Anthropic charges extra for cache writes, for example), and cache lifetimes range from minutes to hours depending on the provider and the options you choose. Check the provider's current caching documentation and pricing page.
- **Not the same as a response cache**: prompt caching still calls the model and only bills the reused prefix at a discount. A response cache in your own code returns a stored answer with no model call at all, which is cheaper still but risks stale answers and must never mix one user's data into another user's cache key.

## Batch APIs

Many providers offer a **batch API**: you upload many requests in one file, and they are processed within a window of hours instead of seconds, typically at a large discount (often around half price; check the provider's pricing page).

Batch is right for work nobody is waiting for:

- running your **evaluation set** after a change;
- **backfills**, such as classifying last year's tickets;
- **nightly jobs**, such as summarising the day's conversations.

It is wrong for anything a user is waiting on.

## Token budgets

Fewer tokens is the most direct saving:

- **Cap `max_tokens`** on every call, and ask for concise output ("at most 4 sentences"). Output tokens usually cost several times more than input.
- **Trim history**: keep the last few turns verbatim and replace older ones with a short summary.
- **Retrieve fewer, smaller chunks**: four relevant passages beat ten loosely related ones, for both cost and quality.
- **Shorten the system prompt**: remove rules that never change the output, as long as your tests still pass.

## Model routing

Not every request needs a large model. **Route** easy requests (a greeting, a simple FAQ, a classification) to a small, cheap model and send hard ones (a multi-step complaint, a policy question) to a large model. The router can be a rule, a small classifier, or the small model itself deciding whether to escalate. Check quality with your evaluation set before and after you turn routing on.

## Measure the effect

Change one thing at a time, and compare before and after:

- **cache hit rate** (the share of input tokens served from the cache; many APIs report cached tokens in the `usage` block);
- **input and output tokens per request**;
- **cost per request** and **latency**;
- **quality** on the same evaluation set.

## Worked example: reordering one prompt

The Copilot's prompt was built as: today's date and the customer's name, then the instructions, then the tool definitions, then the retrieved passages, then the question. Because the date and name came first, no two calls shared a prefix, and the cache never hit.

The fix: instructions and tool definitions first (identical for every customer), then retrieved passages, then the customer's name, date and question at the end. After the change, the logs show a high share of input tokens served from the cache on most calls, lower cost per request and a shorter time to first token, with the evaluation scores unchanged.

## Try it

1. Take any prompt you use and draw it as blocks, as in the table above.
2. Mark each block as stable or changing.
3. Reorder it so every stable block comes first, and move anything that varies per user or per call (dates, names, ids) to the end.
4. If your provider reports cached tokens in `usage`, send the same prompt twice and compare the counts. Nothing to clean up.

## Common mistakes

- A timestamp or request id at the top of the system prompt, which defeats caching.
- Using a batch API for user-facing requests.
- Cutting the prompt or switching to a smaller model without running the evaluation set.
- Sending the whole conversation history forever.
- Changing several things at once, so you can't tell which one saved money.

## Key terms

- **Prompt caching**: reusing the processed form of an identical prompt prefix at a lower price.
- **Cache breakpoint**: a marker some APIs use to say where the cacheable prefix ends.
- **Batch API**: an endpoint that processes many requests within hours at a discount.
- **Model routing**: sending each request to the cheapest model that handles it well.
- **Cache hit rate**: the share of input tokens served from the cache.
