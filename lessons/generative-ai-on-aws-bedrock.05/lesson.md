# Inference parameters: temperature, top-p, max tokens, stop sequences and reasoning

You ask the Ridgeway Gear assistant the same return question twice and get two differently worded answers. Another time the answer stops in the middle of a sentence. A third time a refund calculation comes out wrong. None of these is a bug in the model. Each is controlled by an inference parameter, a setting you send with the request. This page shows what each one does, what it costs, and how to choose values on purpose.

## Temperature and top-p: how random the output is

A model writes one token at a time, choosing from a list of likely next tokens.

- **Temperature** changes how adventurous that choice is. Low values (around 0 to 0.3) make the model pick the most likely tokens, so answers are consistent. Higher values (around 0.7 to 1) let less likely tokens through, so answers vary more.
- **Top-p** limits the choice to the smallest set of tokens whose probabilities add up to p. A top-p of 0.9 ignores the long tail of unlikely tokens.

| Task | Suggested starting point |
|---|---|
| Extraction, classification, support answers | Low temperature, for example 0.1 to 0.3 |
| Drafting a friendly reply | Moderate, for example 0.5 |
| Brainstorming product names | Higher, for example 0.8 to 0.9 |

Both settings shape randomness, so change one at a time. If you change both at once, you can't tell which one made the difference.

## Max tokens: how long the answer may be

**Max tokens** caps the length of the output. It protects you from long, expensive answers, because output tokens are part of what you pay for. Set it too low, though, and the answer is cut off. You can detect that in code: the Converse response has `stopReason` set to `max_tokens` instead of `end_turn`.

## Stop sequences: end at a marker

A **stop sequence** is a string that ends the output as soon as the model writes it. For example, if you ask for one answer followed by `###`, a stop sequence of `###` stops generation there, so you don't pay for anything after it. The response's `stopReason` is then `stop_sequence`.

## Reasoning: thinking before answering

Some models can reason, or think step by step, before they write the final answer. On Amazon Nova 2 Lite, reasoning is **off by default**. You turn it on with a reasoning setting and choose an effort level.

- It improves hard, multi-step answers, such as a refund that depends on dates, discounts and shipping.
- It costs more: the reasoning produces extra output tokens and takes more time.

So turn it on for the requests that need it, not for every greeting.

## Where these go in the Converse API

Common settings go in `inferenceConfig`. Model-specific options, such as reasoning, go in `additionalModelRequestFields`.

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")

response = client.converse(
    modelId="us.amazon.nova-2-lite-v1:0",
    messages=[{"role": "user", "content": [{"text": "Summarise our returns policy in two sentences."}]}],
    inferenceConfig={"maxTokens": 300, "temperature": 0.2, "topP": 0.9, "stopSequences": ["###"]},
)
print(response["stopReason"], response["usage"])
print(response["output"]["message"]["content"][0]["text"])
```

To turn on reasoning for a hard question, add the model's reasoning field:

```python
response = client.converse(
    modelId="us.amazon.nova-2-lite-v1:0",
    messages=[{"role": "user", "content": [{"text": "A customer paid 120 dollars, used a 10 percent discount and returns one of two equal items. How much is refunded?"}]}],
    additionalModelRequestFields={"reasoningConfig": {"type": "enabled", "maxReasoningEffort": "medium"}},
)
```

With reasoning on, the answer's content list starts with a `reasoningContent` block (Nova 2 Lite returns its reasoning redacted, but you still pay for those tokens), so read the block that has `text` rather than assuming it is the first one. At the `high` effort level, leave `temperature`, `topP` and `maxTokens` unset, because Nova 2 Lite rejects them there.

Field names and allowed values for model-specific options differ between models and can change, so check the model card and the Nova user guide before you rely on them.

## Measure, don't guess

Pick three to five real prompts, run them with two or three settings, and compare quality, output tokens and latency. Keep the winning values in configuration next to the model ID, so you can change them without editing code. The Bedrock console's Workbench is a quick place to do this before you write any code.

## Try it

1. In the Bedrock Workbench in `us-east-1`, choose Nova 2 Lite.
2. Ask for a short reply to a customer email at temperature 0.1, then at 0.9, and compare.
3. Set max tokens to 50 and watch the answer stop early.
4. Ask the refund question above with reasoning off, then on, and compare the answers and output tokens.

Workbench runs create no resources, so there is nothing to clean up.

## Common mistakes

- Using a high temperature for extraction or classification, then wondering why results vary.
- Changing temperature and top-p together, so you can't tell which helped.
- Setting max tokens so low that answers are cut off, and not checking `stopReason`.
- Turning reasoning on for every request and paying for thinking that simple questions don't need.

## Key terms

- **Temperature**: how much randomness the model uses when picking each token.
- **Top-p**: limits choices to the most likely tokens whose probabilities add up to p.
- **Max tokens**: the cap on output length; hitting it gives `stopReason` `max_tokens`.
- **Stop sequence**: a string that ends generation when the model writes it.
- **Reasoning**: optional step-by-step thinking before the answer, on supported models.
- **inferenceConfig**: the Converse field for common settings.
- **additionalModelRequestFields**: the Converse field for model-specific options.
