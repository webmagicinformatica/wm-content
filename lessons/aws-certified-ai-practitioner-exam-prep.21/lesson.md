# Inference parameters: temperature, top-p, top-k, maximum length and stop sequences

You ask a model the same question three times and get three different answers. A teammate asks the same model the same question and gets the same answer every time. The model and the prompt are identical. What differs is a small set of settings called **inference parameters**.

## What inference parameters are

An inference parameter is a setting you send with each request to a model. It changes how the model writes this one answer. It does not retrain the model, change its weights or add knowledge. If a model lacks facts about your business, no parameter fixes that. You need retrieval or customisation for that, which we cover when we look at RAG and fine-tuning.

Inference parameters control two things:

- **How the model picks each token**: temperature, top-p and top-k.
- **How long it writes and where it stops**: maximum output tokens and stop sequences.

## How a model picks the next token

A language model writes one token at a time. A token is a small piece of text, often part of a word. At each step the model gives every possible next token a probability, a score for how likely it is to come next. The sampling settings decide how the model chooses from those scores.

### Temperature

- **Low temperature**: the model sticks to the most likely tokens. Answers are focused, consistent and repeatable. Use it for factual answers, classification and data extraction.
- **High temperature**: less likely tokens get more of a chance. Answers are more varied and creative, and also more likely to drift off track or include mistakes.

Even at a temperature of zero, some models can still vary slightly between runs. The allowed range differs by model, so check the model's parameter documentation.

### Top-p and top-k

Both remove the long tail of unlikely tokens before the model picks.

- **Top-p** (also called nucleus sampling) sets a probability budget. The model picks only from the smallest group of tokens whose probabilities add up to that value, for example 0.9.
- **Top-k** keeps only the k most likely tokens, for example the top 50, and ignores the rest.

Many providers suggest that you adjust temperature or top-p, not both at once, so you can see the effect of each change. Not every model supports top-k. In the Amazon Bedrock Converse API, temperature, top-p, maximum tokens and stop sequences are common settings, and top-k is a model-specific field when a model supports it. Check the current documentation for each model.

## Controlling length and where the answer stops

### Maximum output tokens

The **maximum output tokens** setting (also shown as maximum length or response length) caps how many tokens the model may write in one answer.

- Output tokens are billed, so a sensible cap limits the most a single call can cost and keeps replies quick.
- The model does not plan its answer around the cap. If the cap is too low, the answer simply stops mid-sentence. The response reports why it stopped (in the Converse API, the stop reason is `max_tokens`).
- To get shorter answers that are still complete, ask for brevity in the prompt. Use the cap as a safety limit.

**Input length** matters too. A longer prompt costs more, takes longer to process, and has to fit together with the answer inside the model's context window.

### Stop sequences

A **stop sequence** is a marker string, such as `END`. When the model produces it, generation stops at that point. This is useful when you want output to end at a known place, for example right after a block of JSON.

## Typical starting settings

These are illustrative starting points, not rules. Test them on your own prompts.

| Use case | Temperature | Maximum output tokens | Stop sequence |
|---|---|---|---|
| Help-desk support bot | Low (for example 0.2) | Moderate (for example 400) | Not needed |
| Brainstorm of ideas | High (for example 0.9) | Larger (for example 600) | Not needed |
| JSON extractor | Zero | Modest (for example 300) | A marker such as `END` |

## Worked example

The AWS CLI can call a model through the Converse API with the settings in `--inference-config`. This needs the AWS CLI installed and configured on your computer, with access to Amazon Nova Micro in us-east-1.

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id amazon.nova-micro-v1:0 \
  --messages '[{"role":"user","content":[{"text":"Explain in a paragraph why strong passwords matter."}]}]' \
  --inference-config '{"temperature":0.2,"maxTokens":30}'
```

The reply is JSON. The answer text is under `output.message.content`. Because the cap is only 30 tokens, the paragraph stops part way, and `stopReason` is `max_tokens`. The `usage` section shows `inputTokens` and `outputTokens`, which drive the cost. Change `maxTokens` to 300 and run it again: the stop reason becomes `end_turn` and the answer is complete. If the call says the model needs an inference profile, use the profile ID shown in the Bedrock model catalog for Nova Micro.

## Try it

This uses the Amazon Bedrock playground and costs only a few tokens (a fraction of a cent; check the current Amazon Bedrock pricing page).

1. Sign in to the AWS console, set the Region to US East (N. Virginia) us-east-1 and open Amazon Bedrock.
2. Open the chat playground (menu names can change; check the current Bedrock documentation) and select Amazon Nova Lite. Request model access first if the console asks.
3. Set temperature to 0 and send "Write a one-line tagline for a bakery" three times. Note how similar the answers are.
4. Raise temperature to its highest value and send the same prompt three times. Compare the variety.
5. Set the maximum length to about 30 tokens and ask for a paragraph on password safety. See the answer stop mid-sentence.
6. Write down the settings you would use for a factual support answer and for a brainstorm.
7. Clean up: nothing to clean up. Playground chats create no resources.

## Exam tips

- Words such as "consistent", "factual" or "same answer every time" point to a **lower temperature**. "Creative" or "varied" points to a higher one.
- Answers that end mid-sentence mean the **maximum output tokens** setting is too low.
- Lowering maximum output tokens caps cost and length, but it does not make the model concise. Ask for brevity in the prompt.
- Inference parameters change one answer at request time. They don't add knowledge or retrain the model; for new knowledge, think RAG or fine-tuning.
- Longer input and output both raise cost and latency under token-based pricing.

## Key terms

- **Inference parameter**: a setting sent with a request that shapes how the model generates that answer.
- **Temperature**: controls how much randomness goes into picking each token.
- **Top-p**: limits choices to the smallest group of tokens whose probabilities add up to a set value.
- **Top-k**: limits choices to the k most likely tokens.
- **Maximum output tokens**: the most tokens the model may write in one answer.
- **Stop sequence**: a marker string that ends generation when the model writes it.
- **Stop reason**: the field in a response that says why the model stopped, for example it finished or hit the token cap.
