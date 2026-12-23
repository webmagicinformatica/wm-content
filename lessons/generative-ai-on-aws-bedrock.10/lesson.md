# Structured outputs: reliable JSON from a model

Ridgeway Gear receives hundreds of customer emails a day, and you want each one sorted automatically: what it is about, how urgent it is, and which order it mentions. You ask a model to "reply in JSON". Most of the time it does. Then one reply starts with "Sure, here is the JSON:", another misspells a field name, and your pipeline crashes at two in the morning. Getting reliable machine-readable output takes a little more than asking nicely.

## Why free text breaks pipelines

People can read prose. Code needs fields. A routing step that sends urgent returns to a human needs `category` and `urgency` as exact values, every time. A single unexpected sentence around the JSON, a missing field, or a new category name the model invented is enough to break it.

## Three ways to get JSON, strongest first

1. **Structured outputs with a JSON schema.** Some models can be given a JSON schema and constrained to produce output that matches it. Examples include Claude models and Amazon Ergo-1.0. In the Converse API the schema goes in the `outputConfig.textFormat` field. Support varies, so check the model card: Nova Lite's and Nova 2 Lite's cards don't list structured outputs, which is why the worked example below uses the next method.
2. **A forced tool call.** Define a tool whose input schema is the shape you want, and set `toolChoice` to that tool. The model must "call" it, and the tool input it produces is your structured data. You never actually run a function. This works on any model that supports tool use and forced tool choice.
3. **Prompting for JSON with an example.** Describe the fields and show one example output. This works on almost any model but is the least reliable.

## Always validate

Whichever method you use, treat the output as untrusted input:

- **Parse** it. If parsing fails, it's not JSON.
- **Check required fields and types.** Is `urgency` present, and is it one of the allowed values?
- **Retry or fall back** on failure: ask again once, then send the email to a human queue.

Never let unchecked model output reach a database or another system.

## Designing a good schema

- **Keep it small and flat.** Three to six fields at one level are far more reliable than deep nesting.
- **Describe each field.** The description is part of the prompt.
- **Use enums for fixed choices**, such as a ticket category, so the model can't invent new values.
- **Allow "not found".** If an email has no order number, let the field be null rather than forcing the model to make one up.

## Worked example: classifying a Ridgeway Gear email

This script uses the forced-tool method with Amazon Nova 2 Lite and validates the result.

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
CATEGORIES = ["return", "shipping", "warranty", "sizing", "other"]
URGENCY = ["low", "medium", "high"]

schema = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": CATEGORIES, "description": "Main topic of the email"},
        "urgency": {"type": "string", "enum": URGENCY, "description": "high if the customer is upset or travelling soon"},
        "order_id": {"type": ["string", "null"], "description": "Order ID like RG-1042, or null if none"},
    },
    "required": ["category", "urgency", "order_id"],
}
tool_config = {
    "tools": [{"toolSpec": {"name": "classify_email", "description": "Record the classification of a customer email.",
                             "inputSchema": {"json": schema}}}],
    "toolChoice": {"tool": {"name": "classify_email"}},
}

email = "My boots from order RG-1042 split at the seam after one hike. I leave for a trek on Friday."
resp = client.converse(
    modelId="us.amazon.nova-2-lite-v1:0",
    messages=[{"role": "user", "content": [{"text": f"Classify this email:\n<email>{email}</email>"}]}],
    toolConfig=tool_config,
    inferenceConfig={"temperature": 0},
)
data = next(b["toolUse"]["input"] for b in resp["output"]["message"]["content"] if "toolUse" in b)

problems = []
if data.get("category") not in CATEGORIES:
    problems.append("category")
if data.get("urgency") not in URGENCY:
    problems.append("urgency")
if "order_id" not in data:
    problems.append("order_id")
print(data if not problems else f"invalid fields: {problems}")
```

For this email you would expect something like `{"category": "warranty", "urgency": "high", "order_id": "RG-1042"}`. The `toolUse` input arrives already parsed as a Python dictionary, so the validation checks values and fields directly. Temperature 0 keeps the classification consistent from run to run.

## Try it

1. Open AWS CloudShell in `us-east-1` and save the script as `classify_email.py`.
2. Run `python3 classify_email.py` and check the three fields.
3. Change the email to one with no order number, such as a sizing question, and confirm `order_id` comes back as null.
4. Add a fourth email of your own that is hard to classify and see whether it lands in `other`.

The calls cost a fraction of a cent and create no resources, so there is nothing to clean up.

## Common mistakes

- Parsing the model's text directly without handling extra words around the JSON.
- Skipping validation because "it worked in testing".
- Using free-text fields for things that should be enums, then getting ten spellings of the same category.
- Designing a deep, nested schema when a flat one would do.
- Forcing a value to exist, so the model invents an order number instead of returning null.

## Key terms

- **Structured output**: model output that follows a defined schema, such as a JSON object with fixed fields.
- **JSON schema**: a standard way to describe the fields, types and allowed values of a JSON object.
- **Forced tool call**: setting `toolChoice` to one tool so the model must return input that matches its schema.
- **Enum**: a fixed list of allowed values for a field.
- **Validation**: checking parsed output before your code uses it.
