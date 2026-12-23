# AI cost and reliability: Provisioned Throughput and token consumption

A support agent works well in testing. On launch morning, a third of its model calls fail with HTTP 429, "resource exhausted", and the agent stalls. A week later, the bill shows that every request sent the full chat history and a long policy document. Both problems come from the same place: how you buy model capacity and how many tokens you send.

## Two ways to pay for model capacity

| | Pay-as-you-go | Provisioned Throughput |
|---|---|---|
| Capacity | Shared with other customers | Reserved for you, for one model in one region |
| Cost | Per token used | A fixed price for a fixed term |
| At peak | Requests can be refused with **429** errors | Steady, up to the throughput you bought |
| Best for | Spiky, experimental or low-volume use | Production agents with steady, known traffic |

**Pay-as-you-go** is the default for Gemini models on Google Cloud. You pay per input and output token, and capacity is shared. When demand is high, some requests are refused with a 429 error. Clients must retry with exponential backoff, which adds latency.

**Provisioned Throughput** reserves capacity for a model in a region for a fixed term. You buy it in units of throughput (generative AI scale units) and pay for the term whether you use it fully or not. In return, you get predictable latency and a predictable bill. This is what the exam guide means by Provisioned Throughput for **agent reliability** and to **control costs**.

## Sizing it, and what happens to overflow

To size Provisioned Throughput you estimate:

1. The peak number of requests per second the agent sends to the model.
2. The average input and output tokens per request.
3. The model and region, because throughput per unit differs between models.

The console has an estimator that turns these into a number of units. Check the current documentation for the terms, the units and how each model counts tokens.

Traffic above what you bought does not simply fail. By default, it **spills over** to pay-as-you-go and is billed per token, with the same risk of 429 errors. You can also choose, per request, to use only the provisioned capacity or only pay-as-you-go, with a request header described in the documentation. A common pattern is to buy Provisioned Throughput for the steady baseline and let peaks spill over.

## Measuring tokens

Every response reports what it used. The `usageMetadata` part of a response looks like this:

```json
"usageMetadata": {
  "promptTokenCount": 5200,
  "candidatesTokenCount": 310,
  "cachedContentTokenCount": 4096,
  "totalTokenCount": 5510
}
```

- **Input (prompt) tokens**: the instructions, history, documents and tool results you sent.
- **Output (candidate) tokens**: what the model wrote. They usually cost more per token than input.
- **Cached tokens**: the part of the input served from a context cache, charged at a lower rate.

Record these per request in your traces or as metrics, so you can see tokens per request, per agent step and per user journey. In this example, most of the input came from the cache.

## Using fewer tokens

- **Shorter prompts and context**: send only the history and documents the step needs. Summarise long conversations instead of resending them.
- **Context caching**: put the long, unchanging part of the prompt, such as a policy document or tool descriptions, first. Repeated prefixes can be cached, and cached tokens cost less. Check the documentation for implicit and explicit caching.
- **Smaller models for simple steps**: classification, routing or extraction rarely need the largest model.
- **Limit the output**: ask for short answers and set a maximum number of output tokens.
- **Batch prediction**: send work that isn't urgent, such as nightly summaries, as a batch job, which is priced lower than online requests.

## Budgets and alerts for AI spend

- Create a **budget** filtered to the AI services and projects, with thresholds and a Pub/Sub notification.
- Alert in Cloud Monitoring on token use or 429 errors per model, so a runaway agent loop is caught in minutes, not at the end of the month.
- Label projects or resources per agent or team, so cost reports show who used what.

## Worked example

The support agent from the opening sends about the same number of requests all day.

1. The team measures peak requests per second and tokens per request from its traces.
2. It buys Provisioned Throughput for that baseline, in the region the agent runs in. The 429 errors stop, and latency becomes steady.
3. It moves the policy document to the start of the prompt so it can be cached, and sends only the last few turns of the chat.
4. Input tokens per request fall, and cached tokens make up most of the rest.
5. A budget alert and a token-rate alert watch for surprises.

## Try it

1. Open **Billing > Reports** for your lab project and filter **Services** to the AI services you use, if any.
2. In your own agent code, log the `usageMetadata` of one response and note the three token counts.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Production agent fails with 429 errors at peak" or "needs predictable latency" points to **Provisioned Throughput**.
- "Spiky, low or experimental traffic" points to **pay-as-you-go**; a fixed term would be wasted.
- Overflow above Provisioned Throughput spills over to pay-as-you-go by default.
- To cut token cost, look for **context caching**, shorter context, smaller models for simple steps and **batch prediction**.
- AI spend still needs **budgets and alerts**, like any other service.

## Key terms

- **Token**: a small piece of text that models read and write; the unit of model pricing.
- **Pay-as-you-go**: per-token billing on shared capacity.
- **Provisioned Throughput**: reserved model capacity for a fixed term and price.
- **429 error**: "resource exhausted"; the request was refused because capacity was not available.
- **Spillover**: traffic above Provisioned Throughput served and billed as pay-as-you-go.
- **Context caching**: reusing a repeated prompt prefix at a lower token price.
