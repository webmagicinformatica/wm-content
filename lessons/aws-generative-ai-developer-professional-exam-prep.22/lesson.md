# Tool use with the Converse API: definitions, the tool loop and error handling

A customer writes to an online shop: "Where is my order A100?" The model behind the chat cannot know. The answer lives in an order database. With tool use, the model asks your application to look it up, your application runs the lookup, and the model writes the answer from the result. The Converse API in Amazon Bedrock gives you one way to do this across many models. Getting it reliable means handling the loop, bad arguments, errors and limits yourself.

## Define the tools: toolConfig

You pass tools in `toolConfig`. Each tool has a `toolSpec` with three parts:

- **name**: what the model calls, such as `get_order_status`.
- **description**: what the tool does and when to use it. The model decides from this text, so make it specific.
- **inputSchema**: a JSON schema for the arguments, with types and required fields.

`toolChoice` tells the model how to use the tools:

| toolChoice | Effect |
|---|---|
| `auto` (default) | The model decides whether to call a tool or answer directly |
| `any` | The model must call at least one tool |
| `tool` with a name | The model must call that specific tool |

`any` and a named `tool` are supported by some models only; check the current documentation for your model.

For arguments that must match the schema exactly, add `"strict": true` to the `toolSpec` where the model supports strict tool use. The model is then constrained to the schema, which removes a whole class of parsing errors.

## The loop

The model never runs a tool. It asks, and your application acts:

1. You call `converse` with the messages and `toolConfig`.
2. The model replies with `stopReason` `tool_use` and one or more `toolUse` blocks, each with a `toolUseId`, the tool `name` and an `input`.
3. You append the assistant message to the conversation, run each tool, and send a `user` message with one `toolResult` block per `toolUse`, using the same `toolUseId`.
4. You call `converse` again. Repeat until `stopReason` is `end_turn`.

Every `toolUse` needs a matching `toolResult`, or the next call fails with a `ValidationException`.

## Validate and return errors

The model writes arguments, and arguments can be wrong: a missing field, a malformed order ID, a quantity of minus three. **Validate before you run the tool.** If the input is bad, or the tool fails, do not crash and do not invent a result. Return a `toolResult` with `"status": "error"` and a short message, such as "No order with ID A999". The model reads it and recovers: it apologises, asks the user for the right ID, or tries another tool. The `status` field is supported by some model families only; check the current documentation for yours.

## Limits, timeouts and idempotency

- **Cap the loop.** Stop after a fixed number of iterations, such as five, so a confused model cannot loop and spend tokens forever.
- **Time out each tool.** Set a timeout on every call the tool makes, and return an error result when it expires.
- **Make changes idempotent.** A tool that changes something, such as issuing a refund, may run twice if a step is retried. Pass an idempotency key, such as the order ID plus the request ID, and have the tool ignore repeats.

## AWS Lambda functions as tools

A common design keeps each tool in its own AWS Lambda function. Your application maps the tool name to a function and invokes it with the model's input.

- The application's role may call `lambda:InvokeFunction` on those functions only.
- Each function's execution role allows only what that tool needs, for example `dynamodb:GetItem` on the orders table. A lookup tool gets no write access.

The model only ever chooses a tool and its arguments. What a tool can touch is decided by IAM, not by the prompt.

## Worked example

```python
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = "<inference-profile-id>"
ORDERS = {"A100": {"status": "shipped", "delivery": "in 2 days"}}

TOOLS = {"tools": [{"toolSpec": {
    "name": "get_order_status",
    "description": "Look up the delivery status of one order by its order ID, such as A100.",
    "inputSchema": {"json": {
        "type": "object",
        "properties": {"order_id": {"type": "string", "description": "The order ID"}},
        "required": ["order_id"],
    }},
}}]}


def run_tool(name, args):
    if name != "get_order_status":
        raise ValueError(f"Unknown tool {name}")
    order_id = str(args.get("order_id", "")).strip().upper()
    if order_id not in ORDERS:
        raise ValueError(f"No order with ID {order_id}")
    return ORDERS[order_id]


messages = [{"role": "user", "content": [{"text": "Where is my order A100?"}]}]
for step in range(5):
    response = bedrock.converse(modelId=MODEL_ID, messages=messages, toolConfig=TOOLS)
    message = response["output"]["message"]
    messages.append(message)
    if response["stopReason"] != "tool_use":
        break
    results = []
    for block in message["content"]:
        if "toolUse" in block:
            use = block["toolUse"]
            try:
                output = run_tool(use["name"], use["input"])
                results.append({"toolResult": {"toolUseId": use["toolUseId"], "content": [{"json": output}]}})
            except ValueError as err:
                results.append({"toolResult": {"toolUseId": use["toolUseId"],
                                               "content": [{"text": str(err)}], "status": "error"}})
    messages.append({"role": "user", "content": results})

print(response["stopReason"], step + 1)
print("".join(b.get("text", "") for b in message["content"]))
```

The first call ends with `tool_use`; the second ends with `end_turn` and an answer that says the order has shipped. Ask about order A999 and the tool returns an error result; the model apologises and asks for the correct ID instead of the script crashing. Use the inference profile ID of a model that supports tool use, copied from the Amazon Bedrock model catalog.

## Try it

1. In AWS CloudShell in us-east-1, save the worked example as `tools.py` and set `MODEL_ID`.
2. Run `python3 tools.py` and check the output: `end_turn` after two calls.
3. Change the question to order A999 and run it again. Read how the model handles the error.
4. Clean up: delete `tools.py`. Nothing else was created.

## Exam tips

- `stopReason` `tool_use` means run the tool and reply with a `toolResult` that has the same `toolUseId`; `end_turn` means the answer is final.
- Return tool failures as a `toolResult` with status error so the model can recover; don't end the conversation.
- `toolChoice` `any` forces a tool call; a named `tool` forces that tool.
- Cap loop iterations and make write tools idempotent.
- Tools in AWS Lambda get least-privilege execution roles; the model never gets credentials.

## Key terms

- **toolConfig**: the tool definitions and toolChoice sent with a Converse request.
- **toolUse / toolResult**: the model's request to run a tool, and your reply with its output.
- **Strict tool use**: constraining tool arguments to the exact schema.
- **Idempotency**: running an action twice has the same effect as running it once.
