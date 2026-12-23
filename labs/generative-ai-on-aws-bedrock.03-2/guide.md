# Lab: Build a tool-use loop that looks up Ridgeway Gear orders

**Goal:** Give Nova 2 Lite a Python function it can ask to call, run the tool-use loop yourself, handle a missing order cleanly, and add a second tool the model can combine with the first.

**Where and cost:** Your own AWS account, in AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 20 minutes. The calls cost a fraction of a US cent.

## Before you start

Continue in CloudShell from the previous lab, where `converse_basic.py` already works with `us.amazon.nova-2-lite-v1:0`.

## Step 1: Write the function and describe it as a tool

1. Create `tools_loop.py` and paste:

   ```python
   import json
   import os
   import boto3

   MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-2-lite-v1:0")
   client = boto3.client("bedrock-runtime", region_name="us-east-1")

   ORDERS = {
       "RG-1042": {"status": "shipped", "carrier": "UPS", "eta": "27 December"},
       "RG-1043": {"status": "processing", "eta": "30 December"},
   }

   def get_order_status(order_id):
       order = ORDERS.get(order_id.upper())
       if order is None:
           return {"error": f"No order found with ID {order_id}"}
       return order

   TOOLS = {"get_order_status": get_order_status}

   tool_config = {"tools": [{
       "toolSpec": {
           "name": "get_order_status",
           "description": "Look up the shipping status of a Ridgeway Gear order by its order ID, for example RG-1042.",
           "inputSchema": {"json": {
               "type": "object",
               "properties": {"order_id": {"type": "string", "description": "The order ID, such as RG-1042"}},
               "required": ["order_id"],
           }},
       }
   }]}
   ```

The description and schema are all the model knows about your function, so write them as clearly as you would for a new colleague.

## Step 2: Run the loop

1. Add the loop to the end of the file:

   ```python
   system = [{"text": "You are the Ridgeway Gear help desk assistant. Use the tools to answer; never invent order details."}]

   def chat(question):
       messages = [{"role": "user", "content": [{"text": question}]}]
       while True:
           response = client.converse(modelId=MODEL_ID, system=system, messages=messages,
                                      toolConfig=tool_config, inferenceConfig={"maxTokens": 500, "temperature": 0})
           message = response["output"]["message"]
           messages.append(message)
           if response["stopReason"] != "tool_use":
               print("Answer:", "".join(b.get("text", "") for b in message["content"]))
               return
           results = []
           for block in message["content"]:
               if "toolUse" in block:
                   use = block["toolUse"]
                   print("Calling", use["name"], "with", use["input"])
                   output = TOOLS[use["name"]](**use["input"])
                   status = "error" if "error" in output else "success"
                   results.append({"toolResult": {"toolUseId": use["toolUseId"],
                                                  "content": [{"json": output}], "status": status}})
           messages.append({"role": "user", "content": results})

   chat("Where is order RG-1042?")
   ```

2. Run `python3 tools_loop.py`. You should see a line such as `Calling get_order_status with {'order_id': 'RG-1042'}`, then an answer that mentions UPS and 27 December.

The model never runs your code. It returns a `toolUse` request with a `toolUseId`; your script runs the function and sends the result back in a `toolResult` with the same ID.

## Step 3: Handle a missing order

1. Add a second call at the end: `chat("Can you check order RG-9999 for me?")`.
2. Run the script. The function returns an error, the script marks the result with `"status": "error"`, and the model should explain politely that it can't find the order and ask the customer to check the ID. It should not make up a status.

## Step 4: Add a second tool

1. Add these lines after the `tool_config = {...}` block from step 1 (they extend `TOOLS` and `tool_config`, so they must come after both are defined):

   ```python
   POLICIES = {"footwear": "Unworn footwear can be returned within 30 days.",
               "tents": "Tents can be returned within 60 days if unused, or repaired under warranty."}

   def get_return_policy(category):
       return {"policy": POLICIES.get(category.lower(), "Standard returns: 30 days with receipt.")}

   TOOLS["get_return_policy"] = get_return_policy
   tool_config["tools"].append({"toolSpec": {
       "name": "get_return_policy",
       "description": "Get the Ridgeway Gear return policy for a product category such as footwear or tents.",
       "inputSchema": {"json": {"type": "object",
                                "properties": {"category": {"type": "string"}},
                                "required": ["category"]}},
   }})
   ```

   Keep them above the `system = ...` line and the `chat(...)` calls.

2. Add a question that needs both tools: `chat("My order RG-1043 is a tent. Has it shipped, and can I return it if it doesn't fit my needs?")`.
3. Run the script. You should see two `Calling` lines, possibly in one round trip, and one answer that combines the order status with the tents policy.

## Check your work

- The RG-1042 question triggers a call to `get_order_status` and the answer uses its data.
- The RG-9999 question gets a polite "can't find it" answer with no invented details.
- The last question calls both tools and the answer combines them.

## Clean up

Nothing to delete: keep `tools_loop.py`, because the agents section builds on it. The calls cost a fraction of a cent.
