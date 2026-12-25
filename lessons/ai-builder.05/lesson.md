# Structured outputs done right: JSON Schema, Pydantic and validation

The support team wants every incoming email sorted: a category, a priority, the order number if there is one, and a one-line summary. You ask the model to "reply in JSON". Most replies are fine. Then one starts with "Sure, here is the JSON:", another leaves out the priority, and a third invents an order number that doesn't exist. Your parser crashes in the middle of the night.

Asking for JSON in the prompt is not enough. Getting reliable machine-readable output takes three layers: a constrained shape, validation, and a plan for what still goes wrong.

## Layer 1: constrain the shape with a JSON Schema

**Structured outputs** let you send a **JSON Schema** with the request, and the model's output is constrained to match it. Most major APIs (OpenAI, Anthropic, Google Gemini) and local servers such as Ollama support this, each with its own parameter name and some limits on which schema features are allowed; check the provider's documentation. In the OpenAI-compatible format it looks like this:

```json
"response_format": {
  "type": "json_schema",
  "json_schema": {"name": "ticket_triage", "strict": true, "schema": {"type": "object", "properties": {}}}
}
```

With a constrained shape, you no longer get prose around the JSON or a missing required field. In strict mode, providers such as OpenAI require every field to be listed as required and `additionalProperties` to be false, so you express "unknown" as a field that is required but nullable, not as an optional field. OpenAI-compatible layers also differ in what they support, structured output included, so check each provider's compatibility notes.

## Define the schema once, in Pydantic

Don't write the JSON Schema by hand. Define a **Pydantic** model and generate the schema from it, so the same class both describes the output to the model and validates it in your code.

```python
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field

class Category(str, Enum):
    returns = "returns"
    delivery = "delivery"
    product = "product"
    account = "account"
    other = "other"

class Priority(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"

class TicketTriage(BaseModel):
    model_config = ConfigDict(extra="forbid")  # additionalProperties: false
    category: Category
    priority: Priority
    order_id: str | None = Field(description="Order id like TM-12345, or null if none is given")
    summary: str = Field(description="One sentence, at most 25 words")

schema = TicketTriage.model_json_schema()
```

Design tips that help the model fill the schema reliably:

- **Enums for fixed choices**: the model can only pick a listed category.
- **Descriptions** on fields: they guide the model like a short instruction.
- **Nullable fields**: allow "unknown" instead of forcing a guess. `order_id: str | None` with no default is required but may be null, which strict mode accepts. A plain `str` field with no null option invites the model to make an order id up.
- **Small and flat**: a few top-level fields beat deep nesting.

## Layer 2: validate anyway

A constrained shape can still carry wrong values. The JSON is valid, but:

- the order id is made up, or in the wrong format;
- a date is in the past;
- the summary is three paragraphs long.

So always parse with Pydantic (`TicketTriage.model_validate_json(text)`), then add **business checks** in code: does the order id match `TM-` and five digits, does the order exist, is the date in range? Code is the final judge, not the model.

## Layer 3: handle the failures that remain

Some failures still get through:

| Failure | Cause | What to do |
|---|---|---|
| Incomplete JSON | The answer hit `max_tokens` | Check the stop reason; raise the limit or shorten the output |
| A refusal | The model declined the request | Detect it and route to a human |
| Valid JSON, wrong values | The model guessed | Business checks |
| Schema not followed | Server without constrained output | Validation catches it |

A simple, effective pattern: **retry once with the validation error in the prompt**, so the model sees exactly what was wrong. If the second answer also fails, fall back to a safe default (for example category `other`, priority `normal`) or send the item to a human, and log the failure.

## Worked example: one email through the pipeline

Email: "My tent arrived with a broken pole. Order TM-4821. I need it for a trip on Saturday."

1. The model returns `{"category": "product", "priority": "high", "order_id": "TM-4821", "summary": "Tent arrived with a broken pole; needed by Saturday."}`
2. Pydantic parses it: the shape and enum are fine.
3. The business check fails: `TM-4821` has four digits, not five.
4. Retry with the message "order_id TM-4821 does not match TM- followed by 5 digits; if the email has no valid order id, use null". The model returns `order_id: null`.
5. The ticket is saved with a note for the agent to ask for the order number. Nothing was invented.

## Try it

1. Install Pydantic and define `TicketTriage` as above.
2. Print `TicketTriage.model_json_schema()` and read it: the enum, the nullable field and the descriptions are all there.
3. Send the schema as `response_format` to a model that supports structured outputs, with the example email.
4. Parse the reply with `model_validate_json`, then write the order-id check. Nothing to clean up.

## Common mistakes

- Relying on "respond in JSON" in the prompt alone.
- Trusting values because the shape is valid.
- Making every field required, which forces the model to guess.
- Retrying forever instead of once, then falling back.
- Ignoring the stop reason and parsing a truncated answer.

## Key terms

- **Structured outputs**: an API feature that constrains output to a supplied JSON Schema.
- **JSON Schema**: a standard way to describe the shape of JSON data.
- **Pydantic**: a Python library that defines data models and validates data against them.
- **Business check**: a rule from your domain that valid-looking data must also pass.
