# Structured outputs and function calling with the Responses API

A support app asks a model to read a customer email and return the order number, the product and the customer's mood as JSON. Most of the time it works. Then one reply arrives wrapped in a friendly sentence, another misses a field, and your parser crashes at 2 a.m. Two features of the Responses API solve this kind of problem: **structured outputs**, which make the model's answer match a schema, and **function calling**, which lets the model ask your code to run a function.

## Structured outputs

With structured outputs you give the model a **JSON schema** and turn on **strict mode**. The response is then guaranteed to match the schema: every required field is present, types are right, and there is no extra text around the JSON.

```python
schema = {
    "type": "object",
    "properties": {
        "order_id": {"type": "string"},
        "product": {"type": "string"},
        "mood": {"type": "string", "enum": ["happy", "neutral", "upset"]},
    },
    "required": ["order_id", "product", "mood"],
    "additionalProperties": False,
}
response = client.responses.create(
    model=MODEL_DEPLOYMENT,
    input="Extract the details from this email: ...",
    text={"format": {"type": "json_schema", "name": "ticket", "schema": schema, "strict": True}},
)
ticket = json.loads(response.output_text)
```

The OpenAI Python SDK also has a `responses.parse` helper that takes a Pydantic class and returns a typed object in `output_parsed`. Strict mode has rules of its own: every property must be listed in `required`, and `additionalProperties` must be `false`. Check the documentation for the schema features strict mode supports.

## Function calling

Sometimes the model needs information it can't know, such as the live status of an order. You describe a function in a **tool** definition: a name, a description and JSON schema parameters. The model never runs anything itself. It returns a **`function_call`** item with the function name and arguments, your code runs the function, and you send the result back.

```python
tools = [{
    "type": "function", "name": "get_order_status",
    "description": "Get the delivery status of an order by its order id, for example A1001.",
    "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}},
                   "required": ["order_id"], "additionalProperties": False},
    "strict": True,
}]
response = client.responses.create(model=MODEL_DEPLOYMENT, input="Where is order A1002?", tools=tools)

outputs = []
for item in response.output:
    if item.type == "function_call":
        args = json.loads(item.arguments)
        outputs.append({"type": "function_call_output", "call_id": item.call_id,
                        "output": json.dumps({"status": get_order_status(**args)})})

final = client.responses.create(model=MODEL_DEPLOYMENT, input=outputs, tools=tools,
                                previous_response_id=response.id)
print(final.output_text)
```

The `call_id` links each output to its call. `previous_response_id` gives the second call the context of the first.

## Tool choice and parallel calls

- **`tool_choice="auto"`** (the default): the model decides whether to call a function.
- **`"required"`**: the model must call at least one function.
- **A specific function**: `{"type": "function", "name": "get_order_status"}` forces that one.
- **`"none"`**: no function calls.

A model can return several `function_call` items in one response, for example the status of two orders. Run them all and return all the outputs together. Set `parallel_tool_calls=False` when calls must happen one at a time.

## Writing good tool schemas

The model chooses functions from their names and descriptions, so write them for a reader:

| Do | Avoid |
|---|---|
| A clear verb-noun name: `get_order_status` | Vague names: `process`, `helper` |
| A description that says when to use it, with an example value | An empty description |
| `enum` for fixed values, such as `"standard"` and `"express"` | Free text where only a few values are valid |
| Required fields marked as required | Optional fields the function can't work without |
| Only what the model needs to choose | Secrets, keys or internal hostnames |

## Safety: your code stays in charge

- **Validate the arguments** before acting: check formats, ranges and that the user is allowed to act on that order.
- The model can only call functions you list in `tools`. Never build a "run any function by name" dispatcher from model output.
- For actions that change data or spend money, add a confirmation step or a human approval.

## From app to agent

The same function definitions become an agent's **function tools** in Foundry Agent Service. The loop is the same: the agent returns a `function_call`, your code runs the function and sends back a `function_call_output`.

## Try it

1. Write a schema with three required fields and one `enum`, and call `responses.create` with `text.format` in strict mode on a short email.
2. Parse `output_text` with `json.loads` and print each field.
3. Add the `get_order_status` tool with a small dictionary of fake orders, ask "Where is order A1002?", and print the `function_call` item.
4. Send the `function_call_output` back with `previous_response_id` and read the final answer.
5. Nothing was created in the cloud, so there is nothing to clean up.

## Exam tips

- "The output must always match a JSON schema" points to **structured outputs** with **strict** mode.
- "The model needs live data from your system" points to **function calling**: the model returns `function_call`, **your code runs it**.
- The result goes back as **`function_call_output`** with the matching **`call_id`**.
- "Force the model to call a function" points to **`tool_choice`** set to `required` or to a named function.
- Clear **descriptions** and **enums** improve tool selection; never put secrets in schemas.

## Key terms

- **Structured outputs**: a response format that guarantees output matching a JSON schema.
- **Strict mode**: the setting that enforces the schema exactly.
- **Function calling**: the model asks your code to run a described function.
- **function_call / function_call_output**: the request item and the result item, linked by `call_id`.
- **tool_choice**: the setting that controls whether and which tools the model must call.
