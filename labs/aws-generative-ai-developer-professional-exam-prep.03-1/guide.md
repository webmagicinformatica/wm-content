# Lab: Tune inference parameters and force a JSON answer

**Goal:** see for yourself how temperature changes the variety of answers, what a `max_tokens` stop looks like, and how to get a JSON answer your code can parse every time.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 15 minutes. You make about 25 short calls to a low-cost model, which costs a fraction of a cent; check the current Amazon Bedrock pricing page. Nothing in this lab keeps running or keeps billing.

**Before you start:**

- Sign in as your admin user (not the root user) and set the console Region to **US East (N. Virginia)**.
- Your identity needs permission to call `bedrock:InvokeModel` on the model and its inference profile.

## 1. Get the model's inference profile ID

1. Open **Amazon Bedrock** in the console.
2. In the left menu, choose **Cross-Region inference** (under Infer or Inference; labels may differ).
3. Find **Amazon Nova 2 Lite** (or another low-cost text model from the model catalog) and copy its **inference profile ID**. US geographic profile IDs start with `us.`.

If you kept the `/genai-lab/model-id` parameter from the earlier streaming lab, you can use the value stored there instead.

## 2. Compare temperature 0 and temperature 1

1. Open **AWS CloudShell** from the console toolbar (the terminal icon). Wait for the prompt.
2. Update boto3, so the newest Converse fields are available, and save the model ID in a variable (replace the placeholder with the ID you copied):

```bash
pip3 install --user --upgrade --quiet boto3
export MODEL_ID="<inference-profile-id>"
```

3. Create the script:

```bash
nano params.py
```

4. Paste this code, then save with **Ctrl+O**, **Enter** and exit with **Ctrl+X**:

```python
import os
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = os.environ["MODEL_ID"]
PROMPT = "Suggest three product names for a small tea shop. Reply with the names only, on one line."


def ask(temperature, max_tokens=200):
    response = client.converse(
        modelId=MODEL_ID,
        messages=[{"role": "user", "content": [{"text": PROMPT}]}],
        inferenceConfig={"temperature": temperature, "maxTokens": max_tokens},
    )
    text = response["output"]["message"]["content"][0]["text"].strip()
    return text, response["stopReason"]


for temperature in (0, 1):
    print(f"--- temperature {temperature} ---")
    for i in range(5):
        text, stop = ask(temperature)
        print(f"{i + 1}. [{stop}] {text}")
```

5. Run it:

```bash
python3 params.py
```

You should see ten numbered lines, five under `temperature 0` and five under `temperature 1`, each starting with `[end_turn]`.

## 3. Compare the answers

Read both groups:

- At **temperature 0**, the five answers should be identical or nearly identical. Small differences can still happen, which is why you should never build logic on exact repeats.
- At **temperature 1**, the names should change from call to call.

This is the behaviour you want for brainstorming (high) versus classification or extraction (low).

## 4. Cut the answer off with maxTokens

1. Open the script again with `nano params.py`.
2. Add these lines at the end of the file:

```python
print("--- maxTokens 15 ---")
for i in range(3):
    text, stop = ask(0.5, max_tokens=15)
    print(f"{i + 1}. [{stop}] {text}")
```

3. Save, exit and run `python3 params.py` again.

The last three lines should show `[max_tokens]`, and the text is short, possibly stopping mid-word. That `stopReason` is how your code knows an answer was truncated.

## 5. Force a JSON answer with structured outputs

1. Create a second script with `nano extract.py` and paste:

```python
import json
import os
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = os.environ["MODEL_ID"]

EMAIL = """Hi, this is Priya Sharma from Pune. I placed an order yesterday for
two tins of green tea and a teapot, total 1450 rupees, and it has not shipped yet."""

SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "city": {"type": "string"},
        "order_total": {"type": "number"},
    },
    "required": ["name", "city", "order_total"],
    "additionalProperties": False,
}

messages = [{"role": "user", "content": [{"text": f"Extract the customer's name, city and order total from this email.\n\n{EMAIL}"}]}]

response = client.converse(
    modelId=MODEL_ID,
    messages=messages,
    inferenceConfig={"temperature": 0, "maxTokens": 200},
    outputConfig={"textFormat": {"type": "json_schema", "structure": {"jsonSchema": {"name": "order", "schema": json.dumps(SCHEMA)}}}},
)

raw = response["output"]["message"]["content"][0]["text"]
data = json.loads(raw)
for field in ("name", "city", "order_total"):
    print(f"{field}: {data[field]}")
```

2. Save, exit and run `python3 extract.py`.

You should see three lines: `name: Priya Sharma`, `city: Pune` and `order_total: 1450` (possibly `1450.0`). Note that `additionalProperties` is `False`: structured outputs require it on every object in the schema.

**If you get a `ValidationException` saying the model does not support this output format, or a `ParamValidationError` about `outputConfig`,** use the tool fallback in the next step. Check the current Amazon Bedrock documentation for which models support structured outputs and for the exact request fields.

## 6. Fallback: force the schema with a tool

Replace the `response = client.converse(...)` call and the `raw = ...` and `data = ...` lines in `extract.py` with:

```python
response = client.converse(
    modelId=MODEL_ID,
    messages=messages,
    inferenceConfig={"temperature": 0, "maxTokens": 200},
    toolConfig={
        "tools": [{"toolSpec": {"name": "record_order", "description": "Record the order details from a customer email.", "inputSchema": {"json": SCHEMA}}}],
        "toolChoice": {"tool": {"name": "record_order"}},
    },
)

tool_use = next(block["toolUse"] for block in response["output"]["message"]["content"] if "toolUse" in block)
data = json.loads(json.dumps(tool_use["input"]))
```

Run it again. `toolChoice` forces the model to call `record_order`, so its `input` must follow the schema. The `stopReason` is `tool_use`. The input already arrives as a Python dictionary; the `json.loads(json.dumps(...))` round trip only proves that it is valid JSON.

## Check your work

- At temperature 0 the five answers are the same or nearly the same, and at temperature 1 they vary.
- The calls with `maxTokens` 15 print `[max_tokens]`.
- `extract.py` parses the answer with `json.loads` and prints the name, city and order total.

## Clean up

Nothing to delete: the calls cost a fraction of a cent and created no resources. You can remove the scripts with `rm params.py extract.py`, or keep them, along with the `MODEL_ID` value, for later labs. CloudShell keeps files in your home directory between sessions, but environment variables are lost, so run the `export MODEL_ID=...` line again next time.
