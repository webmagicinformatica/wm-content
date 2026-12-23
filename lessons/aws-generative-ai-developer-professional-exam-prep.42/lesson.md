# Cost-effective model selection: tiers, cascades and routing

A support team sends every customer message to its most capable model. Most messages are "Where is my order?" or "How do I reset my password?". The big model answers them perfectly, but so would a model that costs a fraction as much per token. Only a small share of messages, such as a complaint that mixes billing, a refund rule and an angry tone, really need the large model. Paying top price for every request is the most common GenAI cost mistake.

## Cost and capability trade-offs

Larger models are usually better at complex reasoning, long documents and subtle instructions. They are also slower and cost more per token. Smaller models are often good enough for:

- classification and routing ("is this billing, shipping or technical?");
- extraction of fields into JSON;
- short answers from retrieved context;
- rewriting and summarising short texts.

The right question is not "which model is best?" but "which is the cheapest model that meets the quality bar **for this task**?". Answer it with your own evaluation set, not a public leaderboard.

## Tiered usage by query complexity

Decide the tier **before** the main call:

- **Rules**: request type, length, user plan or feature ("contract review always uses the large model").
- **A classifier**: a small model, or a cheap classification prompt, labels each request as simple or complex, and your code picks the model.

Keep the tier map in configuration (for example AWS AppConfig) so you can move a task to a cheaper model without a deployment.

## Model cascading

A **cascade** tries a cheap model first and escalates only when needed:

```python
SMALL = "<small-model-inference-profile-id>"
LARGE = "<large-model-inference-profile-id>"
RULE = "Answer briefly from the context. If you are not sure, reply only UNSURE."

def ask(model_id, question):
    r = client.converse(modelId=model_id, system=[{"text": RULE}],
                        messages=[{"role": "user", "content": [{"text": question}]}],
                        inferenceConfig={"maxTokens": 300, "temperature": 0})
    return r["output"]["message"]["content"][0]["text"], r["stopReason"]

def answer(question):
    text, stop = ask(SMALL, question)
    if stop == "end_turn" and text.strip() != "UNSURE":
        return text
    return ask(LARGE, question)[0]
```

Confidence signals can be a model's own "unsure" answer, a failed schema validation, a low grounding score, or a judge score. Log which model answered each request and watch the **escalation rate**: escalated requests pay for two calls and take longer, so a cascade only saves money when most requests stop at the first step.

## Amazon Bedrock Intelligent Prompt Routing

**Intelligent Prompt Routing** does tiering for you within one model family. You call a **prompt router** ARN as the `modelId` in Converse or InvokeModel. For each request, the router predicts the response quality of each model in the router and sends the request to the cheaper model when it expects similar quality.

- AWS provides **default routers** for some model families; you can also **configure** a router with the models, a fallback model and how much quality difference you accept.
- The response tells you which model answered, so you can log it.
- AWS reports cost savings of up to about 30 percent without losing accuracy on its benchmarks; measure on your own traffic, and check the current documentation for supported models.

| Approach | Who decides | Best when |
|---|---|---|
| **Rules or classifier tiers** | Your code, before the call | Task types are clear |
| **Cascade** | Your code, after a cheap attempt | Most requests are easy, and you can detect a weak answer |
| **Intelligent Prompt Routing** | Amazon Bedrock, per request | Models from one family, with little custom logic |

## Measure price-to-performance

Compare candidate setups on the same evaluation set:

- **quality score per dollar**: average judge or task score divided by cost per 1,000 requests;
- **latency per dollar** for interactive features;
- the share of requests that pass your quality bar.

Illustrative example: a small model scores 0.86 at a relative cost of 1, and a large model scores 0.91 at a relative cost of 10. If 0.85 is your bar, the small model wins; if the task needs 0.9, a cascade that sends only hard cases to the large model may be best.

## Work that can wait

Not every request is interactive. Nightly summaries, document classification and evaluation runs can use **batch inference** (about half the on-demand price for supported models) or the **Flex** service tier, which costs less and tolerates more latency. Check the current pricing page for which models support each option.

## Exam tips

- "Most requests are simple, a few are complex, reduce cost" points to **tiering** or a **cascade** with a small model first.
- "Route between models of one family automatically by predicted quality" points to **Intelligent Prompt Routing**.
- "Overnight processing, no one waiting" points to **batch inference** or the **Flex** tier.
- Choose models by **quality per dollar on your own test set**, not by size or leaderboard rank.

## Key terms

- **Model tiering**: assigning requests to models by complexity.
- **Model cascade**: trying a cheaper model first and escalating on low confidence.
- **Prompt router**: an Amazon Bedrock resource that picks a model per request.
- **Escalation rate**: the share of requests that go to the more expensive model.
