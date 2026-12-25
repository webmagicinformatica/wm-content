# Lab: Keep tools in your app with a Bedrock agent and return of control

**Goal:** create an agent in Amazon Bedrock Agents with an action group that uses **return of control**: the agent decides which function to call and with which parameters, but instead of running a Lambda function it hands the call back to your application. Your code runs the tool, can refuse or ask a human first, and returns the result so the agent can finish its answer.

**Where and cost:** your own AWS account, in the Amazon Bedrock console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 30 minutes. Agents have no charge of their own; you pay for the model tokens the agent uses. Agent prompts include instructions and tool definitions, so each turn uses a few thousand tokens: on a low-cost model the whole lab costs a few cents at most. Check the current Amazon Bedrock pricing page. Delete the agent at the end.

**Before you start:**

- Have the low-cost text model from the first lab (for example Amazon Nova 2 Lite) ready to pick in the console.
- Do the lesson "Bedrock Agents Classic: action groups, knowledge bases, return of control and collaboration".
- Sign in as your admin identity and set the console Region to **US East (N. Virginia)**.

## 1. Create the agent

1. Open **Amazon Bedrock**. In the left menu, under **Build**, choose **Agents**, then **Create agent**.
2. **Name**: `order-helper`. Leave **Enable multi-agent collaboration** off. Choose **Create**.
3. In the **Agent builder**:
   - **Agent resource role**: **Create and use a new service role**.
   - **Select model**: your low-cost model.
   - **Instructions for the Agent**:

```text
You help customers of an online shop with their orders. Use the tools to look up an order's status
and to request refunds. Never invent order details. If a tool says an action was refused, explain
that politely and say a person will follow up.
```

4. Choose **Save** (at the top).

## 2. Add an action group that returns control

1. In **Action groups**, choose **Add**.
2. **Action group name**: `orders`.
3. **Action group type**: **Define with function details**.
4. **Action group invocation**: **Return control**.
5. Under **Action group function 1**:
   - **Name**: `get_order_status`, **Description**: `Get the delivery status of an order by its order ID.`
   - Add a **parameter**: name `order_id`, description `The order ID, digits only`, type **string**, **Required**: yes.
6. Choose **Add action group function**:
   - **Name**: `request_refund`, **Description**: `Request a refund for an order. Needs the order ID and the reason.`
   - Parameters: `order_id` (string, required) and `reason` (string, required).
   - If offered, turn on **Enable confirmation** for this function only. (This asks the user to confirm before the action; the code below also adds its own check.)
7. Choose **Create**, then **Save** and **Prepare** at the top of the agent builder.

There is no Lambda function anywhere. The agent can only **describe** the call; your application decides whether and how it runs.

## 3. Try it in the console

1. In the **Test** panel on the right, choose **Prepare** if asked, then type: `Where is my order 4471?`
2. The panel shows that the agent returned control, with the function `get_order_status` and `order_id` = `4471`, and asks you for the result. Type `{"status": "out for delivery", "eta": "tomorrow"}` and submit.
3. The agent answers in plain language that the order is out for delivery and arrives tomorrow. Choose **Show trace** to see the orchestration steps.

## 4. Handle return of control in code

1. On the agent's page, copy the **Agent ID** (under **Agent overview**).
2. In **AWS CloudShell**, create `app.py` with `nano app.py`, paste and save:

```python
import json
import os
import sys
import uuid

import boto3

client = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
AGENT_ID = os.environ["AGENT_ID"]
ALIAS_ID = "TSTALIASID"  # the built-in test alias, which runs the prepared draft

ORDERS = {"4471": {"status": "out for delivery", "eta": "tomorrow", "paid": 59.90},
          "5521": {"status": "delivered", "eta": None, "paid": 249.00}}
REFUND_LIMIT = 100.00  # bigger refunds need a person


def run_tool(function, params):
    order = ORDERS.get(params.get("order_id", ""))
    if order is None:
        return {"error": "order not found"}
    if function == "get_order_status":
        return {"status": order["status"], "eta": order["eta"]}
    if function == "request_refund":
        if order["paid"] > REFUND_LIMIT:  # the app, not the model, enforces the business rule
            return {"refused": f"refunds over {REFUND_LIMIT} need approval by a person"}
        return {"refund": "accepted", "amount": order["paid"]}
    return {"error": f"unknown function {function}"}


def ask(text, session_id):
    kwargs = {"agentId": AGENT_ID, "agentAliasId": ALIAS_ID, "sessionId": session_id, "inputText": text}
    while True:
        r = client.invoke_agent(**kwargs)
        answer, rc = "", None
        for event in r["completion"]:
            if "chunk" in event:
                answer += event["chunk"]["bytes"].decode()
            elif "returnControl" in event:
                rc = event["returnControl"]
        if rc is None:
            return answer
        results = []
        for inv in rc["invocationInputs"]:
            f = inv["functionInvocationInput"]
            params = {p["name"]: p["value"] for p in f["parameters"]}
            result = run_tool(f["function"], params)
            print(f"  [app ran {f['function']}({params}) -> {result}]")
            results.append({"functionResult": {"actionGroup": f["actionGroup"], "function": f["function"],
                                               "responseBody": {"TEXT": {"body": json.dumps(result)}}}})
        kwargs = {"agentId": AGENT_ID, "agentAliasId": ALIAS_ID, "sessionId": session_id,
                  "sessionState": {"invocationId": rc["invocationId"],
                                   "returnControlInvocationResults": results}}


if __name__ == "__main__":
    print(ask(sys.argv[1], str(uuid.uuid4())))
```

3. Run three requests:

```bash
export AGENT_ID="<agent-id>"
python3 app.py "Where is my order 4471?"
python3 app.py "Please refund order 4471, it arrived damaged."
python3 app.py "Please refund order 5521, I changed my mind."
```

Expected:

- The first prints `[app ran get_order_status({'order_id': '4471'}) -> ...]` and an answer about delivery tomorrow.
- The second runs `request_refund` with a reason the agent took from your sentence, and the answer confirms the refund of 59.90.
- The third runs `request_refund`, your code **refuses** it (249.00 is over the limit), and the agent explains that a person will follow up.

If you turned on **Enable confirmation**, the agent may first ask you to confirm the refund; then run the same command with `yes, please go ahead` added to the end of the sentence.

## 5. Why return of control

- **Your rules stay in code**: the refund limit is enforced by the application, whatever the model says.
- **No extra permissions**: the agent's role can call the model and nothing else; your app uses its own credentials and systems (here a dictionary, in real life an API behind your firewall).
- **Human review**: before running an action, the app can show it to a person and wait.

The other option, a Lambda action group, is simpler to run but gives the agent's Lambda function the permissions to act on its own.

## Check your work

- The console test showed the agent returning control with the function name and `order_id`.
- `app.py` ran both functions, accepted the small refund and refused the large one, and the agent explained the refusal.

## Clean up

1. In **Agents**, select `order-helper`, choose **Delete**, and confirm.
2. In **IAM**, **Roles**, delete the agent's role (its name starts with `AmazonBedrockExecutionRoleForAgents_`).
3. In CloudShell: `rm app.py`.

## Troubleshooting

- **`ResourceNotFoundException` or "agent not prepared"**: choose **Prepare** in the agent builder after every change, then run again.
- **The agent answers without calling a tool**: make the instructions say to use the tools, check the function descriptions, and prepare again.
- **`ValidationException` about `sessionState`**: the `invocationId` must come from the same session's `returnControl` event, and `actionGroup` and `function` must match it exactly, as in the script.
- **`AccessDeniedException` when the agent calls the model**: the agent's service role may not cover the model or inference profile you picked; choose the model again in the agent builder, save, and prepare.
