# Extracting entities, topics, summaries and JSON with generative prompting

A bike shop's support inbox gets two hundred emails a day. Someone reads each one, decides whether it is a complaint, a product question or a warranty claim, notes the products and the order number, and writes a one-line summary for the ticket. A generative model can do all of that in one call and hand back the same JSON fields every time, so your code can route the email without a person reading it first.

## One prompt, many outputs

You don't need one call for entities, another for topics and a third for the summary. Ask for everything at once and describe the answer with a **JSON schema**. With **structured outputs** in strict mode, the model's reply must match the schema: every required field is present, no extra fields appear, and each value has the type you declared.

A schema for support emails might hold:

- `category`: a string with an **enum**, a fixed list such as `complaint`, `product_question`, `warranty`, `other`;
- `entities`: an **array** of objects, each with a `type` (from its own enum, such as `person`, `product`, `order_id`) and the `text` as it appears in the email;
- `topics`: an array of short strings;
- `summary`: a string whose description says "English, at most 30 words";
- `order_id`: a string or `null`.

Enums matter because code routes on them. A model left free might write "Complaint", "complaint (angry)" or "customer complaint"; an enum gives you exactly one spelling. For length, put the limit in the field description and check it in code: check the current documentation for which schema keywords strict mode enforces.

## Calling the model

With the project's OpenAI client and the Responses API, the schema goes in the `text` format:

```python
SCHEMA = {"type": "json_schema", "name": "email_fields", "strict": True, "schema": {
    "type": "object", "additionalProperties": False,
    "required": ["category", "entities", "topics", "summary", "order_id"],
    "properties": {
        "category": {"type": "string", "enum": ["complaint", "product_question", "warranty", "other"]},
        "entities": {"type": "array", "items": {"type": "object", "additionalProperties": False,
            "required": ["type", "text"],
            "properties": {"type": {"type": "string", "enum": ["person", "product", "order_id"]},
                           "text": {"type": "string"}}}},
        "topics": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string", "description": "English, at most 30 words"},
        "order_id": {"type": ["string", "null"]}}}}

response = openai.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions="Extract fields from a customer email. Use only what the email says. "
                 "Copy entity text exactly. Use null when a value is not in the email.",
    input=email_text,
    text={"format": SCHEMA})
fields = json.loads(response.output_text)
```

In strict mode every property is listed in `required`; a field that may be missing gets the type `["string", "null"]`. If your deployment is a reasoning model such as gpt-5.4-mini, you tune it with **reasoning effort**, not temperature.

## Grounding: make values checkable

A schema guarantees the shape, not the truth. Two rules make the values checkable:

- **Quote spans from the source.** Ask for entity `text` copied exactly from the email. Your code can then test `entity["text"] in email_text` and flag anything that isn't there.
- **Null instead of a guess.** Tell the model to return `null` when a value is missing. An invented order number is worse than an empty one, because nobody notices it.

## Azure Language or a generative model?

| Need | Better fit |
|---|---|
| Standard entities (people, places, organisations) at high volume, the same result every run | **Azure Language** named entity recognition |
| PII detection and redaction with character offsets and confidence scores | **Azure Language** PII detection |
| Domain fields: product names, warranty status, a custom category, a summary | **Generative prompting** with a schema |
| Several outputs from one read of the text | **Generative prompting** |

Many pipelines use both: Azure Language redacts personal data first, then the model extracts business fields from the redacted text.

## Batch for volume

When results aren't needed right away, such as a nightly run over yesterday's emails, send the requests to a **Batch** deployment. Batch costs less than a standard deployment and returns results within a target turnaround window instead of in seconds. Every request in the batch uses the same schema. Check the current pricing page for the discount and the documentation for the turnaround target.

## Evaluate with a labelled sample

Before you trust the fields, label a sample by hand: fifty emails with the correct category, entities and order number. Run the extractor and score **each field** separately:

- **Precision**: of the values the model returned, how many were correct;
- **Recall**: of the values that should have been found, how many the model returned.

A low precision on `order_id` means invented numbers; a low recall on `entities` means missed products. Fix the instructions or the schema, then run the same sample again.

## Worked example

Priya writes: "My new Trailblazer 500 arrived with a scratched frame and the rear derailleur doesn't shift. Order A1003." The result:

```json
{"category": "complaint",
 "entities": [{"type": "product", "text": "Trailblazer 500"}, {"type": "order_id", "text": "A1003"}],
 "topics": ["damaged frame", "gear shifting"],
 "summary": "New Trailblazer 500 arrived with a scratched frame and a rear derailleur that does not shift.",
 "order_id": "A1003"}
```

Both entity texts appear in the email, the category comes from the enum, and the summary is under 30 words. A second email with no order number gets `"order_id": null`.

## Try it

1. In Cloud Shell, activate your Python environment with `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` set.
2. Save the schema and call above as a script and run it on two or three sample emails you write yourself.
3. Add a check that every entity's `text` appears in its email, and print any that don't.
4. Remove the order number from one email and confirm the result is `null`.
5. Nothing new was created in Azure; delete the script if you don't need it.

## Exam tips

- "Same field names and allowed values every time" points to **structured outputs** with a JSON schema and **enums**.
- "Custom, domain-specific fields from free text" points to **generative prompting**; "standard entities or PII with offsets and confidence scores" points to **Azure Language**.
- "Stop the model inventing missing values" points to **null** fields and grounding instructions.
- "Process many documents cheaply, results not urgent" points to the **Batch** deployment type.
- "Measure extraction quality" points to a labelled sample with **precision and recall per field**.

## Key terms

- **Structured outputs**: a mode where the model's reply must match a JSON schema you supply.
- **Enum**: a fixed list of allowed values for a field.
- **Grounding**: tying each value to evidence in the source text.
- **Precision**: the share of returned values that are correct.
- **Recall**: the share of expected values that were returned.
