# Bedrock pricing and cost control: tokens, service tiers, batch, caching and routing

Ridgeway Gear's finance lead asks a fair question: "What will the assistant cost per month, and how do we keep it there?" You can't answer with a feeling, and you shouldn't answer with a price you remember from a blog post, because prices change. You can answer with a method: count tokens, look up today's prices, and know which levers cut the total.

## What you pay for

- **Input and output tokens**, priced per model. Output tokens usually cost more than input tokens.
- **Feature charges**: guardrail text units checked, knowledge base storage and retrievals, AgentCore usage, customisation jobs and Provisioned Throughput hours.

Always use the **current Amazon Bedrock pricing page** for the numbers. This page teaches the shape of the cost, not the prices.

## Estimating a workload

```
monthly cost ≈ requests per day × days
               × (input tokens × input price + output tokens × output price)
```

Two things people forget:

- The **system prompt** is input on every call.
- In a chat, the **whole history** is sent again on every turn, so input grows with each turn.

A small script turns your counts into monthly token totals; you then multiply by today's prices:

```python
requests_per_day = 2000
system_prompt_tokens = 600
avg_history_tokens = 900      # earlier turns resent each call
avg_question_tokens = 60
avg_answer_tokens = 180

input_per_call = system_prompt_tokens + avg_history_tokens + avg_question_tokens
monthly_input = requests_per_day * 30 * input_per_call
monthly_output = requests_per_day * 30 * avg_answer_tokens
print(f"input tokens/month:  {monthly_input:,}")
print(f"output tokens/month: {monthly_output:,}")
```

The numbers are illustrative. Measure your own averages from the `usage` field of real responses or from CloudWatch token metrics.

## Service tiers

On supported models you choose a **service tier** per request:

| Tier | What it is | Use for |
|---|---|---|
| Standard | Pay as you go | Most traffic |
| Priority | Faster, at a premium | Latency-sensitive customer chats |
| Flex | Cheaper, for work that can wait | Background summaries, tagging |
| Reserved | Dedicated throughput with a term | Steady, predictable high volume |

## Batch inference

**Batch inference** runs a large JSONL file of requests from S3 asynchronously and writes results back to S3, at a **lower price than on-demand**. Use it for jobs nobody waits for: summarising last month's tickets, tagging the product catalogue, generating evaluation answers.

## Prompt caching

Many calls start with the same long prefix: the system prompt, a policy document, tool definitions. With **prompt caching**, that prefix is read from a cache at a **fraction of the normal input price** after the first call. Put stable content first and changing content (the question) last. Minimum prefix sizes and cache lifetimes differ by model: check the model card.

## Routing

**Intelligent prompt routing** sends each request to a cheaper or stronger model in the same family, based on how hard the request looks. Easy questions go to the smaller model, which suits a help desk's mix of easy and hard questions. **Bedrock Gateway and smart routing** entered gated preview in December 2026; check availability before you plan around it.

## Attribution: who spent it

- **Application inference profiles** with **cost allocation tags** (for example `project=ridgeway`) show cost per application in billing.
- **Per-request metadata** helps attribute usage inside one application.
- **AWS Budgets** alerts you as spend grows; **AWS Cost Explorer** shows where it went.

## The cheapest token is the one you don't send

- Shorter system prompts and trimmed history.
- A `maxTokens` cap that fits the answer; it also protects you from the occasional runaway reply.
- Smaller models where evaluation shows they are good enough.

## Worked example: Ridgeway Gear's monthly estimate

With the script above, the assistant uses about 93 million input tokens and 11 million output tokens a month (illustrative). The team then:

1. turns on **prompt caching** for the 600-token system prompt and policy text;
2. trims **history** to the last few turns, cutting input per call;
3. moves nightly ticket summaries to **batch inference**;
4. tests **Nova Micro** for simple order questions and keeps it where evaluation allows;
5. tags everything with an **application inference profile** and sets a **budget**.

Each lever is checked against the pricing page and the evaluation set before it stays: a smaller model that gets order questions wrong costs more in unhappy customers than it saves in tokens.

## Try it

1. Run the estimate script in CloudShell with your own guesses.
2. Open the Amazon Bedrock pricing page and multiply your token totals by today's prices for one model.
3. Change one lever (shorter history, a smaller model) and compare.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Estimating from the question length and forgetting the system prompt and history.
- Using prices from memory or an old article.
- Running urgent and background work on the same tier.
- Putting the changing question before the stable prefix, so caching never hits.

## Key terms

- **Service tier**: Standard, Priority, Flex or Reserved processing for a request.
- **Batch inference**: asynchronous processing of a JSONL file of requests at a lower price.
- **Prompt caching**: reusing a repeated prompt prefix at a reduced input price.
- **Intelligent prompt routing**: sending each request to a cheaper or stronger model in a family.
- **Cost allocation tag**: a tag that groups costs in billing reports.
