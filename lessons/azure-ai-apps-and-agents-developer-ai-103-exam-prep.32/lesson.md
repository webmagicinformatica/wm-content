# Sentiment, tone, safety issues and sensitive content: detecting them in text

A support ticket arrives: "This is the third time I've written. The E-Ride 2 battery died again and nobody answers. Call me on +34 912 345 678 today." Before anyone replies, your system should know four things: is the customer unhappy, is it urgent, is anything harmful, and is there personal data that must not be logged? Each question has a detector, and together they form a pipeline.

## Four detectors

| Question | Detector | Output |
|---|---|---|
| How does the customer feel? | Sentiment, from a model with a schema or Azure Language | positive, neutral, negative or mixed, with aspects |
| How urgent or angry is it? | Tone and intent, from a model with a schema | a tone label and a routing decision |
| Is anything harmful? | **Azure AI Content Safety** | a severity per harm category; Prompt Shields for attacks |
| Is there personal data? | **Azure Language** PII detection | entities with categories and redacted text |

## Sentiment and opinion mining

**Sentiment** is the overall feeling of a text. **Opinion mining**, also called aspect-based sentiment, goes further: it ties feelings to specific things. "Love the frame, hate the brakes" is mixed overall, positive about the frame and negative about the brakes.

You have two options:

- **A generative model with a JSON schema**: an `overall` field with an enum (`positive`, `neutral`, `negative`, `mixed`), an `aspects` array of `{target, sentiment}` objects, and a `tone` field. You can add any field your business needs in the same call.
- **Azure Language sentiment analysis**, with opinion mining switched on. It is a **legacy capability**: still supported for existing apps, but not recommended for new work. New apps usually use a generative model for sentiment.

## Tone and intent for routing

Sentiment says how someone feels; **tone** says how they are writing: frustrated, urgent, polite, confused. Tone and **intent** (cancel, complain, ask, praise) drive routing. A simple rule set:

- tone `frustrated` or `urgent`, or intent `cancel` -> a person, at high priority;
- negative sentiment with a polite tone -> normal queue;

Put the allowed tone values in an enum so the routing code can match them exactly.

## Safety issues with Azure AI Content Safety

**Azure AI Content Safety** analyses text for four harm categories: **hate**, **sexual**, **violence** and **self-harm**. For each category it returns a **severity level**: higher means more severe. By default the text API reports a trimmed scale of 0, 2, 4 and 6; check the current documentation for the full scale. You decide the threshold for each category, for example block at 4 and send 2 to review.

```python
from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions

safety = ContentSafetyClient(endpoint=os.environ["AI_ENDPOINT"], credential=DefaultAzureCredential())
result = safety.analyze_text(AnalyzeTextOptions(text=ticket))
for item in result.categories_analysis:
    print(item.category, item.severity)
```

**Prompt Shields** is a separate check for attacks: **user prompt attacks**, where someone tries to make a model ignore its rules, and **indirect attacks**, where instructions hide in a document or email the model reads. In Microsoft Foundry, guardrails apply the same Content Safety models to a deployment's inputs and outputs automatically; call the API yourself when you need to check text outside a model call, such as a ticket before it is stored.

## Sensitive content with Azure Language PII detection

**PII** (personally identifiable information) is data that identifies a person. Azure Language's PII detection finds it and returns:

- **entities**, each with a **category** such as `Person`, `PhoneNumber`, `Email` or an ID number type, and a **confidence score** from 0 to 1;
- **redacted text**, with each entity replaced by asterisks.

```python
result = language.recognize_pii_entities([ticket], language="en")[0]
print(result.redacted_text)
for e in result.entities:
    print(e.text, e.category, round(e.confidence_score, 2))
```

You can limit detection to the categories you care about, and for your own identifiers, such as a membership number, check the current documentation for defining custom PII categories. Note what is not personal data: an order number usually stays.

## Combine them in a pipeline

Order matters. **Redact first**, then send the redacted text to logs, analytics, the chat model or other systems. That way personal data never spreads beyond the step that needs it. A typical order:

1. Content Safety and Prompt Shields on the raw text (block or flag).
2. PII redaction.
3. Sentiment, tone and intent with the model, on the redacted text.
4. Route, and log only the redacted text and the labels.

## Thresholds and human review

Every detector can be wrong. Use the scores:

- PII entities below a confidence threshold, say 0.8, go to a review list instead of being trusted either way.
- Content Safety severities just under your block level go to a person rather than straight through.
- A model's tone label can carry its own short reason field, so reviewers see why it said "urgent".

## Worked example

The E-Ride ticket goes through the pipeline. Content Safety returns severity 0 in all four categories. PII detection finds the phone number (`PhoneNumber`, high confidence) and redacts it. The model returns `overall: negative`, aspect `battery: negative`, tone `frustrated`, intent `complain`. The router sends it to a person at high priority, and the log holds only the redacted text, with the phone number replaced by asterisks, and the labels.

## Try it

1. In Cloud Shell, with `AI_ENDPOINT` set to your Foundry resource's `cognitiveservices.azure.com` endpoint, install `azure-ai-textanalytics` and `azure-ai-contentsafety`.
2. Run PII detection on a ticket you write with an invented name and phone number, and print the redacted text and categories.
3. Run Content Safety on the same text and print each category's severity.
4. Ask your chat deployment for sentiment, aspects and tone with a JSON schema.
5. Nothing new was created in Azure; delete your scripts if you don't need them.

## Exam tips

- "Severity levels for hate, sexual, violence and self-harm" points to **Azure AI Content Safety**.
- "Jailbreak attempts or instructions hidden in documents" points to **Prompt Shields**.
- "Replace names and phone numbers before logging" points to **Azure Language PII detection** and its **redacted text**.
- Azure Language sentiment analysis is a **legacy capability**; new apps often use a generative model with a schema.
- Low-confidence results go to **human review**, not straight into decisions.

## Key terms

- **Sentiment**: the overall feeling of a text.
- **Opinion mining**: sentiment tied to specific aspects or targets.
- **Severity level**: Content Safety's measure of how harmful text is in a category.
- **Prompt Shields**: detection of user prompt attacks and indirect attacks.
- **PII**: personally identifiable information.
- **Redacted text**: the input with detected entities replaced by asterisks.
