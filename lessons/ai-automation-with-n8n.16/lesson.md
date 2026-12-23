# Structured output: getting JSON you can use

You ask a model what a customer email is about. It replies: "This looks like a billing question, probably about a refund, and the customer seems quite unhappy." A person can read that. A Switch node can't. It needs a field it can compare, such as `category` = `Billing`, and your data table needs separate values for its columns. Structured output is how you get those fields from a model.

## Why free text is hard to automate

Free text changes shape from one answer to the next. One answer starts with "Category: Billing", the next with "I think this is about billing". The nodes that come after the model need:

- **one field per value**: category, order number, urgency
- **predictable names**: always `order_number`, never `Order No.`
- **allowed values**: `Billing`, not `billing issue` or `Payments`

You get these by asking the model for **JSON**, the format n8n items already use, and by checking that the answer matches the shape you asked for.

## Option 1: an output parser on a chain or agent

The Basic LLM Chain and the AI Agent both have a **Require Specific Output Format** switch. Turn it on and an **Output Parser** connector appears. Plug in the **Structured Output Parser** sub-node, then describe the shape with its **Schema Type**:

| Schema Type | What you give | Good for |
|---|---|---|
| Generate From JSON Example | An example object; n8n uses its field names and types | Quick setups. Every field becomes required |
| Define using JSON Schema | A JSON Schema with types, required fields and allowed values | Exact control |

The parser adds format instructions to the prompt and checks the answer. When the answer fits, the node outputs the fields; when it doesn't, the node reports an error instead of passing bad data on.

## Option 2: the Information Extractor

The **Information Extractor** is a root node built for one job: pulling fields out of text. You give it:

- **Text**: the text to read, usually an expression such as `{{ $json.message }}`
- a chat model on its Model connector
- the fields you want, with a **Schema Type**

With **From Attribute Descriptions**, you list each attribute with a **name**, a **type** (such as string, number or date), a **description** and whether it is **required**. The description is what the model reads, so write it as an instruction: "The customer's order number, such as ORD-1234. Leave empty if the message has none." It can also take a JSON example or a JSON Schema, like the parser.

An option called **System Prompt Template** lets you change the instructions the node sends; n8n adds the format instructions for you.

## Enums: allowed values only

An **enum** is a fixed list of allowed values. For a category, list them in the schema:

```json
{
  "type": "object",
  "properties": {
    "category": { "type": "string", "enum": ["Billing", "Technical", "Sales", "Other"] },
    "order_number": { "type": "string" },
    "urgency": { "type": "string", "enum": ["low", "normal", "high"] }
  },
  "required": ["category", "urgency"]
}
```

Now the model is told the only allowed values, and an answer such as "Refunds" fails the check instead of creating a fifth category your Switch doesn't know. With attribute descriptions, name the allowed values in the description: "One of: positive, neutral, negative."

## What still goes wrong

Structured output reduces mistakes; it doesn't remove them.

- **Missing fields**: the model leaves out a required field.
- **Wrong types**: an amount comes back as text, such as "about 1,200 rupees".
- **Wrapped JSON**: the model writes "Here is the JSON:" before the object, and parsing fails.
- **Invented values**: an order number appears that isn't in the message.

Ways to deal with them:

- Write clear descriptions, keep the temperature low and allow an empty value for optional fields.
- The **Auto-fixing Output Parser** wraps the Structured Output Parser. When parsing fails, it asks a model to repair the answer. That costs an extra call.
- In the node's settings, **Retry On Fail** runs the node again after a failure.

## Always check before you act

Treat parsed fields as a good first draft. Before a node acts on them, add an **If** node that checks what matters:

- `order_number` is not empty before you look up an order
- `category` is one of your four values before you route
- an amount is a number above zero before you record it

Items that fail go to a safe path: a status of `needs_human`, or a message to a person.

## Worked example

A messy email arrives:

> hi team, ordered the blue desk lamp last week (order ORD-4821) and it arrived broken. need a replacement before friday, it's for a client office. - Ravi

The Information Extractor has four attributes: `name` (string), `order_number` (string, optional), `intent` (one of: refund, replacement, question, complaint) and `urgency` (one of: low, normal, high). Its output:

```json
{
  "name": "Ravi",
  "order_number": "ORD-4821",
  "intent": "replacement",
  "urgency": "high"
}
```

An If node checks that `order_number` is not empty, then the workflow looks up the order. A second email with no order number gets an empty `order_number` and goes to a person instead.

## Try it

1. In your `AI sandbox` workflow, add an **Edit Fields** node with one field, `message`, holding the email from the worked example.
2. Add an **Information Extractor**. Set **Text** to `{{ $json.message }}` and connect your chat model.
3. Choose **From Attribute Descriptions** and add the four attributes above, with descriptions.
4. Run it and compare the output with the example. Change the message to remove the order number and run again: `order_number` should be empty.
5. Clean up: delete the Edit Fields node and the Information Extractor, or keep them for practice.

## Common mistakes

- Routing on free text instead of a parsed field.
- Short or vague attribute descriptions, so the model guesses.
- Categories without an enum, so new values appear.
- Making a field required when it is often missing, which pushes the model to invent it.
- Acting on parsed fields without an If check.

## Key terms

- **Structured Output Parser**: a sub-node that tells the model the shape and checks the answer.
- **Information Extractor**: a root node that pulls named attributes out of text.
- **JSON Schema**: a description of fields, types, required fields and allowed values.
- **Enum**: a fixed list of allowed values.
- **Auto-fixing Output Parser**: a sub-node that asks a model to repair an answer that failed parsing.
