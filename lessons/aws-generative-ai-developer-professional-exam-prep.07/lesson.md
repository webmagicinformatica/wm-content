# Inference parameters: temperature, top-p, top-k, max tokens and stop sequences

You ask a model to classify a support ticket as billing, shipping or technical. Run the same ticket ten times and you get "billing" eight times and "payment issue" twice. Later, a marketing team asks the same model for slogan ideas and gets almost the same three slogans every time. Neither prompt is wrong. The **inference parameters** are set for the wrong job. These few numbers control how random, how long and where the output stops, and they are cheap to change.

## How a model picks the next token

A language model writes one token at a time. For each step it gives every possible next token a probability, then **samples** one. The parameters change that sampling step:

- **Temperature** reshapes the probabilities. Low values (close to 0) make the most likely token win almost every time, so answers are focused and repeatable. Higher values flatten the distribution, so less likely tokens get picked more often and answers vary more.
- **Top-p** (nucleus sampling) keeps only the smallest set of tokens whose probabilities add up to p. With top-p 0.9 the model ignores the unlikely tail that makes up the last 10 percent.
- **Top-k** keeps only the k most likely tokens, for example the top 50.

Top-p and top-k both shrink the list of candidates; temperature changes how the model chooses from it. Tune **one of temperature or top-p at a time**, otherwise you can't tell which change helped. Many providers recommend adjusting only one of the two.

## Length and stopping

- **maxTokens** caps how many tokens the model may generate. It protects your cost and latency, because output tokens are usually the most expensive part of a call. If the model reaches the cap, the response has `stopReason` set to `max_tokens` and the answer is **cut off**, often mid-sentence or with incomplete JSON. Check `stopReason` in code before you trust the output.
- **Stop sequences** are strings that end generation as soon as the model produces one, for example `</answer>` or `END`. The `stopReason` is then `stop_sequence`. They are useful when you ask for a delimited answer and don't want anything after the marker.
- A normal finish shows `end_turn`.

## Choosing values for the job

| Use case | Temperature | Notes |
|---|---|---|
| Extraction, classification, SQL or code generation | 0 to 0.2 | You want the same answer every time |
| Question answering over documents (RAG) | Low | Stay close to the retrieved context |
| Summaries, rewriting, chat | Moderate | Some variety, still on topic |
| Brainstorming, slogans, stories | Higher | Variety is the goal |

Even at temperature 0, outputs are not always byte-for-byte identical, so don't build logic that depends on exact repeats. For machine-readable output, combine a low temperature with **structured outputs** (a JSON schema) rather than relying on temperature alone.

## Parameters in the Converse API

The Converse API puts the common parameters in `inferenceConfig`: `maxTokens`, `temperature`, `topP` and `stopSequences`. Parameters that only some models support, such as top-k or reasoning settings, go in **`additionalModelRequestFields`** in the provider's own format. Field names differ by provider; for Anthropic Claude models, top-k is `top_k`. Check the model's parameter page in the Amazon Bedrock documentation.

## Worked example

A ticket classifier needs one short, repeatable label:

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")

response = client.converse(
    modelId="<inference-profile-id>",
    messages=[{"role": "user", "content": [{"text": "Classify this ticket as billing, shipping or technical. Reply with one word.\n\nTicket: I was charged twice for my order."}]}],
    inferenceConfig={"maxTokens": 10, "temperature": 0, "stopSequences": ["\n"]},
)

print(response["output"]["message"]["content"][0]["text"])
print(response["stopReason"], response["usage"])
```

Temperature 0 keeps the label stable, `maxTokens` of 10 keeps the call cheap, and the newline stop sequence stops the model from adding an explanation. If you see `stopReason` `max_tokens` on a longer task, raise the limit or ask for a shorter answer; don't just retry.

For a model that supports it, top-k is added like this (Anthropic Claude format):

```python
additionalModelRequestFields={"top_k": 50}
```

Some models reject certain combinations, for example custom sampling values while extended reasoning is turned on. Read the model's parameter page before you combine settings.

## Testing parameter changes

Treat a parameter change like a code change. Build an **evaluation set** of real inputs with expected outputs, run the old and new settings against it, and compare accuracy, format errors, output tokens and latency. In production, an **A/B test** sends a share of traffic to the new settings and compares user-facing metrics. Store parameters in configuration (for example AWS AppConfig) or in a managed prompt, so you can change them without a deployment and roll back quickly.

## Try it

1. Open **Amazon Bedrock** in the console and choose a playground (chat or text) with a low-cost model such as Amazon Nova 2 Lite.
2. Ask: `Suggest three names for a tea shop.` Send it three times at temperature 0, then three times at temperature 1, and compare.
3. Set the maximum length to a very small number and send a longer question. Notice the cut-off answer.
4. Clean up: playground chats create no resources, so there is nothing to delete.

## Exam tips

- "Responses are inconsistent for a classification or extraction task" points to **lowering temperature**, not to a bigger model.
- "Answers end mid-sentence" or "JSON is incomplete" points to **maxTokens**: check for `stopReason` `max_tokens`.
- Top-k and reasoning settings are model-specific, so they go in **additionalModelRequestFields**, not in `inferenceConfig`.
- Cutting output length with **maxTokens** and stop sequences lowers cost and latency, because output tokens cost more than input tokens.
- Validate parameter changes with an **evaluation set** or an A/B test before rolling them out.

## Key terms

- **Temperature**: how random token selection is; low is focused, high is varied.
- **Top-p (nucleus sampling)**: sample only from the tokens that make up the top p of probability.
- **Top-k**: sample only from the k most likely tokens.
- **maxTokens**: the cap on generated tokens.
- **Stop sequence**: a string that ends generation when produced.
- **stopReason**: why the model stopped, such as `end_turn`, `max_tokens` or `stop_sequence`.
