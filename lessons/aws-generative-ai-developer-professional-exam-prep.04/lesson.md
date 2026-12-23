# Selecting a foundation model: benchmarks, capabilities, limits and a test set

A team picks the model at the top of a public leaderboard for a ticket classifier. It works, but each ticket costs far more than it should, answers take seconds, and a smaller model would have scored almost the same on their own tickets. Choosing a foundation model is a requirements exercise: what the model can do, what limits it has, how it performs on **your** task, and what it costs at **your** volume.

## Capability analysis

Start by listing what the use case needs, then keep only the models that have it:

- **Modalities**: text only, or also images, documents, audio or video as input; text, image or speech as output.
- **Context window**: how many tokens of prompt, history and retrieved documents the model can read at once.
- **Tool use**: can it ask your application to call functions?
- **Structured output**: can it return JSON that matches a schema?
- **Reasoning**: does it offer an extended reasoning mode for multi-step problems?
- **Languages**: quality in the languages your users write in.

## Limitation evaluation

Capabilities say what is possible; limits say what will hurt in production:

| Limit | Why it matters |
|---|---|
| Region availability | The model must be offered in the Regions your data may be processed in |
| Quotas | Requests and tokens per minute cap your throughput |
| Maximum output length | Long reports may be cut off |
| Latency | Large models are usually slower to the first token and in total |
| Knowledge cutoff | The model knows nothing after its training date; use retrieval for current facts |
| Licensing and data terms | Each provider's terms apply; check them for your use |

Region availability, quotas and model lists change often, so check the current Amazon Bedrock documentation for the model you choose.

## Public benchmarks vs your own test set

Public benchmarks and leaderboards measure general skills on public questions. They are useful to build a shortlist, but they do not know your documents, your formats or your users. Some benchmark questions may also have leaked into training data.

The decision should come from **your own evaluation set**: real examples from your use case, each with an expected answer or the key facts a good answer must contain. A few dozen examples are enough to see big differences; more give confidence. Include edge cases, such as empty input, mixed languages and requests the model should refuse. Run every candidate on the same set with the same prompt, and score them with a rubric, human reviewers or an LLM-as-a-judge evaluation in Amazon Bedrock.

Because the Converse API uses one request shape for every model, running the same test set against several models is mostly a matter of changing the model ID.

## Price-to-performance

The question is not "which model is best?" but "which model is good enough for this task at the lowest total cost?" Work out the **cost per 1,000 requests** at your real token mix: average input tokens and output tokens per request, multiplied by each model's per-token prices. Then compare that with the quality score on your test set and the latency you measured.

Smaller models are often the right choice for simple, high-volume tasks such as classification, extraction and short summaries. Keep larger models for tasks where your test set shows they make a real difference.

## Model families on Amazon Bedrock

Amazon Bedrock offers models from several providers through one API, for example Anthropic Claude, Amazon Nova (such as Amazon Nova 2 Lite), Meta Llama, Mistral AI, DeepSeek, Qwen and OpenAI gpt-oss. Families usually come in several sizes, so you can trade quality for speed and cost inside one family. The list changes as models are added and retired; check the model catalog.

## The model lifecycle

Every Bedrock model moves through three states:

- **Active**: fully supported.
- **Legacy**: marked for retirement. It keeps working for existing users for a period (at least six months before end of life), but you should plan a move; new users may not get access.
- **End-of-Life**: no longer available; calls fail.

That is why you pin the model ID or version you tested, keep your evaluation set, and re-run it on a new version before you switch.

## Worked example

A support team needs a ticket classifier: 1,500 input tokens and 300 output tokens per ticket. Using made-up prices for the arithmetic only, a small model at $0.10 per million input tokens and $0.40 per million output tokens, and a large one at $3 and $15:

```python
def cost_per_1000(in_tokens, out_tokens, in_price_per_m, out_price_per_m):
    return 1000 * (in_tokens * in_price_per_m + out_tokens * out_price_per_m) / 1_000_000

print(cost_per_1000(1500, 300, 0.10, 0.40))   # small model: 0.27
print(cost_per_1000(1500, 300, 3.00, 15.00))  # large model: 9.0
```

On their own test set of 100 tickets, the small model labels 94 correctly and the large one 96, and the small one answers faster. For this task, the small model wins on price-to-performance.

## Try it

1. Open **Amazon Bedrock > Model catalog** in us-east-1 and filter by a capability you need, such as image input.
2. Open two candidate models and note their context window, Regions and lifecycle status.
3. Write five real test prompts for a task you know, with the answer you expect.
4. Run them on both models in the Bedrock chat playground and compare.
5. Clean up: nothing was created.

## Exam tips

- "Choose a model for a specific use case" means checking capabilities and limits first, then testing on your own data; a leaderboard alone is never the answer.
- For simple, high-volume tasks, a **smaller model** that meets the quality bar is usually the most cost-effective choice.
- A **Legacy** model still works for now but needs a migration plan; re-test the replacement with your evaluation set.
- If a question needs current facts, a newer model is not the fix; retrieval is.

## Key terms

- **Context window**: the maximum tokens a model can read in one request.
- **Knowledge cutoff**: the date after which the model has no training data.
- **Evaluation set**: your own examples with expected answers, used to compare models.
- **Price-to-performance**: quality achieved per unit of cost at your token mix.
- **Legacy**: a lifecycle state for models marked for retirement.
