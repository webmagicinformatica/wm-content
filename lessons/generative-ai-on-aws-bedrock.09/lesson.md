# Tool use with the Converse API: letting a model call your functions

A customer asks the Ridgeway Gear assistant, "Where is order RG-1042?" The model has never seen your order system, so on its own it can only guess, or apologise. What you want is for the model to say "I need the status of order RG-1042", let your code look it up, and then write a friendly answer from the real data. That pattern is called tool use, or function calling, and the Converse API supports it directly.

## How tool use works

You describe your tools to the model in `toolConfig`. Each tool has:

- a **name**, such as `get_order_status`;
- a **description** that says what it does and when to use it;
- an **input schema** in JSON Schema that defines the fields the model must provide.

The model never runs anything itself. It can only ask. Your code decides whether and how to run each request.

## The loop

1. You send the user's message and the `toolConfig`.
2. The model replies with `stopReason` set to `tool_use` and a `toolUse` block containing a `toolUseId`, the tool name and the input, for example `{"order_id": "RG-1042"}`.
3. Your code runs the function with that input.
4. You send a `user` message containing a `toolResult` block with the **same `toolUseId`** and the function's output.
5. The model writes the final answer, with `stopReason` `end_turn`. If it needs another tool, it asks again and you repeat steps 3 and 4.

## Worked example

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = "us.amazon.nova-2-lite-v1:0"
ORDERS = {"RG-1042": "shipped on Monday, arriving Thursday", "RG-1043": "being packed"}

def get_order_status(order_id):
    if order_id not in ORDERS:
        return {"error": f"No order found with ID {order_id}"}
    return {"order_id": order_id, "status": ORDERS[order_id]}

tool_config = {"tools": [{"toolSpec": {
    "name": "get_order_status",
    "description": "Look up the shipping status of a Ridgeway Gear order. Use it whenever the customer gives an order ID like RG-1042.",
    "inputSchema": {"json": {
        "type": "object",
        "properties": {"order_id": {"type": "string", "description": "The order ID, for example RG-1042"}},
        "required": ["order_id"],
    }},
}}]}

messages = [{"role": "user", "content": [{"text": "Where is order RG-1042?"}]}]
while True:
    resp = client.converse(modelId=MODEL_ID, messages=messages, toolConfig=tool_config)
    msg = resp["output"]["message"]
    messages.append(msg)
    if resp["stopReason"] != "tool_use":
        print(msg["content"][0]["text"])
        break
    results = []
    for block in msg["content"]:
        if "toolUse" in block:
            use = block["toolUse"]
            output = get_order_status(**use["input"])
            results.append({"toolResult": {"toolUseId": use["toolUseId"], "content": [{"json": output}]}})
    messages.append({"role": "user", "content": results})
```

Walk through it: the first call returns `tool_use`. The loop runs `get_order_status("RG-1042")`, sends the result back with the matching ID, and the second call returns the final answer. Ask about `RG-9999` and the function returns an error object, which the model turns into a polite "I couldn't find that order" message.

Note that the whole conversation, including the tool request and the result, is sent each time. The `toolConfig` must be sent on every call in the loop too.

## Your code is the safety boundary

Because your code runs the tool, your code is where control belongs:

- **Validate the input.** Check the order ID format before you query anything.
- **Enforce permissions.** Only return orders that belong to the signed-in customer, even if the model asks for another one.
- **Limit actions.** Read-only tools are low risk. For tools that change things, such as issuing a refund, add checks or a human approval step.

A model can be manipulated by text in a prompt. Your validation code can't be talked out of its rules.

## toolChoice

On models that support it, `toolChoice` inside `toolConfig` controls whether a tool is used:

| Value | Effect |
|---|---|
| `{"auto": {}}` | The model decides (the default) |
| `{"any": {}}` | The model must call one of the tools |
| `{"tool": {"name": "get_order_status"}}` | The model must call this tool |

Forcing a specific tool is also a reliable way to get structured output, as you will see with structured outputs. Check the model card for which options a model supports.

## Descriptions are prompts

The model chooses tools by reading their descriptions. Say when to use the tool, what each field means and what it returns. "Gets data" is a poor description; "Look up the shipping status of an order when the customer gives an order ID like RG-1042" is a good one.

This loop is exactly what agent frameworks such as Strands Agents automate later, so understanding it now makes agents easy to debug.

## Try it

1. Open AWS CloudShell in `us-east-1` and save the example as `tools_loop.py`.
2. Run `python3 tools_loop.py` and print `resp["stopReason"]` on each pass to watch the loop.
3. Change the question to order `RG-9999` and read how the model explains the error.

The calls cost a fraction of a cent and create no resources. Keep `tools_loop.py` for the agents labs.

## Common mistakes

- Sending a `toolResult` with a different `toolUseId` from the one in the request.
- Leaving out `toolConfig` on the follow-up call.
- Trusting the model's input without validation, or letting a tool return another customer's data.
- Writing vague tool descriptions and then blaming the model for picking the wrong tool.

## Key terms

- **Tool use (function calling)**: the model asks your code to run a function and uses the result.
- **toolConfig**: the Converse field that lists tools and their input schemas.
- **toolUse block**: the model's request, with an ID, a tool name and input.
- **toolResult block**: your reply, with the same ID and the output.
- **toolChoice**: controls whether the model may, must, or must use a specific tool.
