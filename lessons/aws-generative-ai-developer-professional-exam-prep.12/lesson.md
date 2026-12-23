# Formatting and improving input: request JSON, conversation turns and cleaner text

A customer email arrives as HTML with a three-paragraph legal footer, a quoted reply chain, smart quotes, a date written as 03/04/26 and an order total in "Rs. 1,450/-". You paste all of it into a prompt. The model gets the date wrong, wastes tokens on the footer and sometimes answers the quoted email instead of the new one. Two things fix this: send the request in the **exact format the model expects**, and **clean the input** before it gets there.

## Model-specific request formats

The same question can be sent in three different shapes on AWS:

- **Converse API** (Amazon Bedrock): one format for every supported model. `messages` is a list of turns, each with a `role` and a list of `content` blocks; `system` and `inferenceConfig` are separate fields.
- **InvokeModel** (Amazon Bedrock): the body is the **provider's native JSON**, and it differs by provider. An Anthropic Claude body has `anthropic_version`, `max_tokens` and `messages`; an Amazon Nova body has its own schema. Send a Claude body to a Nova model and you get a `ValidationException`.
- **SageMaker AI endpoints**: the payload is whatever the **container** expects. Many LLM containers take `{"inputs": "...", "parameters": {"max_new_tokens": 200}}`, and some accept a chat-style `messages` list. Always set `ContentType` to match, usually `application/json`.

```json
{
  "anthropic_version": "bedrock-2023-05-31",
  "max_tokens": 300,
  "system": "You are a support assistant.",
  "messages": [{"role": "user", "content": [{"type": "text", "text": "Where is my order?"}]}]
}
```

If you switch models often, prefer Converse: your code stays the same and only the model ID changes.

## Conversation formatting

Chat models are trained on a strict turn structure, and the Converse API enforces it:

- **Roles alternate**: `user`, `assistant`, `user`, and so on. The conversation starts with a `user` turn. Two `user` turns in a row cause an error with many models, so merge them into one turn with several content blocks.
- **The system prompt is not a turn.** Put instructions, persona and rules in the `system` field, not in a fake first message.
- **History is your job.** The API is stateless: to continue a conversation, send the earlier turns again, including the assistant's replies.
- **Images and documents** go in `user` turns as content blocks, next to the text that refers to them.

## Cleaning input with AWS Lambda

A small **AWS Lambda** function in front of the model can normalise text:

- **Whitespace and markup**: strip HTML tags, collapse repeated spaces and blank lines.
- **Encodings**: decode to UTF-8 and apply Unicode normalisation, so the same character always has the same bytes.
- **Boilerplate**: remove signatures, legal footers and quoted reply chains.
- **Units and dates**: convert "Rs. 1,450/-" to `1450 INR` and "03/04/26" to an ISO date such as `2026-04-03`, using the sender's locale. Ambiguous dates are a real source of wrong answers.

## Extracting entities with Amazon Comprehend

**Amazon Comprehend** can run before the prompt:

- `DetectDominantLanguage` routes the message to the right prompt or translation step.
- `DetectEntities` finds names, places, dates, quantities and organisations.
- `DetectKeyPhrases` gives the main talking points.

You can pass the entities to the model as structured context ("Customer: Priya Sharma; City: Pune; Amount: 1450 INR"), which makes extraction more reliable and gives your code fields to check the model's answer against.

## A small model as a pre-processor

For messy input that rules can't fix, such as a long, rambling transcript, call a **small, cheap Bedrock model** first to summarise or reformat it into a fixed structure. Then send the clean version to the main model. The extra call costs a little, but the main call gets fewer, better tokens.

## Why cleaner input pays

- **Lower cost**: you pay per input token, and footers, HTML and reply chains can be most of an email.
- **More consistent answers**: the same facts always arrive in the same shape.
- **Better caching**: identical, normalised prefixes are more likely to hit a cache.
- **Easier debugging**: logs show exactly what the model saw.

## Worked example

```python
import re
import unicodedata
import boto3

comprehend = boto3.client("comprehend", region_name="us-east-1")
bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")

raw = "<p>Hi team,&nbsp; my order of Rs. 1,450/- placed 03/04/26 hasn't arrived.</p><p>-- Sent from my phone</p>"

text = re.sub(r"<[^>]+>", " ", raw).replace("&nbsp;", " ")
text = text.split("-- Sent from")[0]
text = unicodedata.normalize("NFC", re.sub(r"\s+", " ", text)).strip()

entities = comprehend.detect_entities(Text=text, LanguageCode="en")["Entities"]
facts = "; ".join(f"{e['Type']}: {e['Text']}" for e in entities)

response = bedrock.converse(
    modelId="<inference-profile-id>",
    system=[{"text": "You are a support assistant. Dates in the facts are day/month/year."}],
    messages=[{"role": "user", "content": [{"text": f"Facts: {facts}\n\nCustomer message: {text}"}]}],
    inferenceConfig={"maxTokens": 300, "temperature": 0.2},
)
print(response["output"]["message"]["content"][0]["text"])
```

The HTML, the signature and extra spaces are gone before the call, Comprehend adds the date and quantity as facts, and the system prompt removes the date ambiguity.

## Try it

1. Open **Amazon Comprehend** in the console and choose **Real-time analysis**.
2. Paste a made-up customer email with a name, a city, a date and an amount, and choose **Analyze**.
3. Look at the **Entities** and **Key phrases** tabs: these are the facts you would pass to the model.
4. Clean up: real-time analysis creates no resources, so there is nothing to delete.

## Exam tips

- `ValidationException` after switching models with **InvokeModel** points to the wrong provider-native body; **Converse** avoids it.
- Conversation errors often come from two **user** turns in a row or a missing first user turn.
- Instructions belong in the **system** field, and the API is stateless: you resend history.
- "Extract entities or detect the language before prompting" points to **Amazon Comprehend**.
- "Reduce input tokens and improve consistency" points to **normalising and stripping boilerplate** before the call.

## Key terms

- **Provider-native body**: the model-specific JSON that InvokeModel expects.
- **Turn**: one message in a conversation, with the role user or assistant.
- **System prompt**: instructions sent in the separate system field.
- **Normalisation**: making text consistent: whitespace, encoding, units and dates.
- **Entity**: a named item in text, such as a person, place, date or quantity.
