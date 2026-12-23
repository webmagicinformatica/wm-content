# Lab: Write a tool-use loop with the Converse API

**Goal:** write a Python script that gives a model two tools, runs the `tool_use` and `toolResult` loop with the Converse API for at most five iterations, and recovers politely when a tool returns an error.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 20 minutes. A few short model calls cost a fraction of a cent; check the current Amazon Bedrock pricing page. Nothing is left running.

**Before you start:** your identity needs permission to call `bedrock:InvokeModel` on the model and its inference profile. You need the inference profile ID of a low-cost model that supports tool use, such as **Amazon Nova 2 Lite**.

## 1. Find the model ID and open CloudShell

1. Sign in to the AWS console and set the Region selector (top right) to **US East (N. Virginia)**.
2. Open **Amazon Bedrock**. In the left menu, choose **Cross-Region inference** (under **Infrastructure** or **Inference and assessment**, depending on the console version).
3. Find **Amazon Nova 2 Lite** and copy its **Inference profile ID** for the US geography (it starts with `us.`). If you pick an Anthropic model instead, submit the one-time use case form first.
4. Open **AWS CloudShell** from the icon in the console toolbar and wait for the prompt.
5. Store the ID (replace the placeholder with the ID you copied):

```bash
export MODEL_ID="<inference-profile-id>"
```

## 2. Write the script

1. Run `nano tool_loop.py`.
2. Paste the code below, save with **Ctrl+O** and **Enter**, and exit with **Ctrl+X**.

```python
import os
import sys

import boto3

MODEL_ID = os.environ["MODEL_ID"]
bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")

ORDERS = {
    "A100": {"status": "shipped", "delivery": "in 2 days", "total": 120.0, "currency": "USD"},
    "B200": {"status": "processing", "delivery": "in 5 days", "total": 45.5, "currency": "USD"},
}
RATES_FROM_USD = {"EUR": 0.92, "INR": 83.0, "GBP": 0.79}  # fixed demo rates, not live data


def get_order_status(order_id):
    order_id = str(order_id).strip().upper()
    if order_id not in ORDERS:
        raise ValueError(f"No order with ID {order_id}. Ask the customer to check the ID.")
    return {"order_id": order_id, **ORDERS[order_id]}


def convert_currency(amount, to):
    to = str(to).strip().upper()
    if to not in RATES_FROM_USD:
        raise ValueError(f"Unsupported currency {to}. Supported: {', '.join(RATES_FROM_USD)}")
    return {"amount_usd": float(amount), "currency": to, "converted": round(float(amount) * RATES_FROM_USD[to], 2)}


FUNCTIONS = {"get_order_status": get_order_status, "convert_currency": convert_currency}

TOOLS = {"tools": [
    {"toolSpec": {
        "name": "get_order_status",
        "description": "Look up one order by its ID, such as A100. Returns status, delivery estimate and total in USD.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "The order ID"}},
            "required": ["order_id"],
        }},
    }},
    {"toolSpec": {
        "name": "convert_currency",
        "description": "Convert an amount in US dollars to EUR, INR or GBP.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount in USD"},
                "to": {"type": "string", "description": "Target currency code: EUR, INR or GBP"},
            },
            "required": ["amount", "to"],
        }},
    }},
]}

question = sys.argv[1] if len(sys.argv) > 1 else "What is the status of order A100, and what is its total in EUR?"
messages = [{"role": "user", "content": [{"text": question}]}]
system = [{"text": "You are a shop support assistant. Use the tools for order data and currency conversion. "
                   "If a tool returns an error, apologise and explain what the customer can do."}]

MAX_ITERATIONS = 5
for iteration in range(1, MAX_ITERATIONS + 1):
    response = bedrock.converse(modelId=MODEL_ID, system=system, messages=messages,
                                toolConfig=TOOLS, inferenceConfig={"maxTokens": 500, "temperature": 0})
    message = response["output"]["message"]
    messages.append(message)
    print(f"iteration {iteration}: stopReason={response['stopReason']}")
    if response["stopReason"] != "tool_use":
        break
    results = []
    for block in message["content"]:
        if "toolUse" not in block:
            continue
        use = block["toolUse"]
        print(f"  tool call: {use['name']}({use['input']})")
        try:
            output = FUNCTIONS[use["name"]](**use["input"])
            results.append({"toolResult": {"toolUseId": use["toolUseId"], "content": [{"json": output}]}})
        except (KeyError, TypeError, ValueError) as err:
            print(f"  tool error: {err}")
            results.append({"toolResult": {"toolUseId": use["toolUseId"],
                                           "content": [{"text": str(err)}], "status": "error"}})
    messages.append({"role": "user", "content": results})
else:
    print("Stopped: reached the maximum number of iterations.")

print(f"\nIterations: {iteration}")
print("Final answer:", "".join(b.get("text", "") for b in message["content"]))
```

What the parts do:

- `get_order_status` and `convert_currency` are plain local functions with fixed data. They stand in for an order database and an exchange-rate service.
- `TOOLS` is the `toolConfig`: each tool has a name, a description the model reads, and a JSON input schema.
- The loop calls `converse`, appends the assistant message, and while `stopReason` is `tool_use` runs each requested tool and sends back one `toolResult` per `toolUse`, with the same `toolUseId`.
- A tool that raises an error does not crash the script. Its result goes back with `"status": "error"` and the message, so the model can react.
- `MAX_ITERATIONS` caps the loop at five calls.

## 3. Ask a question that needs both tools

1. Run:

```bash
python3 tool_loop.py
```

2. Read the output. Expect `iteration 1: stopReason=tool_use` and two tool calls: `get_order_status` with `A100` and `convert_currency` with `120` and `EUR`. The model may ask for them in one turn or in two.
3. The last iteration shows `stopReason=end_turn`, then `Iterations:` with a number of 5 or less, and a final answer that says the order has shipped and that 120 USD is about 110.40 EUR at the demo rate.

## 4. Ask about an unknown order

1. Run:

```bash
python3 tool_loop.py "Where is my order Z999, and how much is it in INR?"
```

2. Expect a `tool error: No order with ID Z999...` line. The script does not crash.
3. The final answer apologises, says the order was not found and asks the customer to check the ID. The model may skip the currency call, because there is no total to convert.

## 5. Optional: watch the cap work

Change `MAX_ITERATIONS = 5` to `MAX_ITERATIONS = 1` and run step 3 again. The script prints `Stopped: reached the maximum number of iterations.` because the model still wanted a tool after the only allowed call. Set it back to 5.

## Check your work

- The first run shows calls to both `get_order_status` and `convert_currency`.
- It ends with `stopReason=end_turn` within 5 iterations and prints the iteration count and the final answer.
- The unknown order run prints a tool error and ends with an apology, not a Python traceback.

## Clean up

Delete the script if you like: `rm tool_loop.py`. Nothing else was created; the calls cost a fraction of a cent. The next lab in this section starts in a fresh virtual environment, so nothing here needs to be kept.
