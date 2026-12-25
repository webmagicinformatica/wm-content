# Lab: Route support tickets with an Amazon Bedrock flow and a condition node

**Goal:** build an Amazon Bedrock flow in the visual builder that classifies a support ticket with one prompt, sends refund requests and everything else down different branches with a condition node, and writes a reply with a branch-specific prompt. Test it with traces, publish a version and an alias, and call it from code.

**Where and cost:** your own AWS account, in the Amazon Bedrock console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 30 minutes. Flows are charged per node transition (US$0.035 per 1,000 transitions at the time of writing), plus the model calls inside them (two short calls per run on a low-cost model). This lab uses a few dozen transitions and calls: a fraction of a cent. Check the current Amazon Bedrock pricing page. Delete the flow at the end.

**Before you start:**

- Have the low-cost text model you used in the first lab (for example Amazon Nova 2 Lite) ready to pick in the console.
- Sign in as your admin identity and set the console Region to **US East (N. Virginia)**.

The flow you'll build:

```text
Flow input (ticket text)
 ├─> classify prompt ─> condition: category == "refund" ─┬─ true ─> refund reply prompt ─> Flow output "refund"
 │                                                       └─ default ─> general reply prompt ─> Flow output "general"
 └─> (ticket text also feeds both reply prompts)
```

## 1. Create the flow

1. Open **Amazon Bedrock**. In the left menu, under **Build**, choose **Flows**, then **Create flow**.
2. **Name**: `ticket-router`. **Service role**: **Create and use a new service role** (it lets the flow call models). Choose **Create**.

The flow builder opens with a canvas that has a **Flow input** node, a **Prompt** node and a **Flow output** node. Console labels can change; if yours differ, use the node types named here.

## 2. The classify prompt

1. Select the **Prompt** node. In the panel on the right, set **Node name** to `classify`.
2. Choose **Define in node**. Select your low-cost model.
3. **Message**:

```text
Classify this customer support ticket as exactly one word: refund, delivery, account or other.
Reply with the single lowercase word only.

Ticket: {{ticket}}
```

4. Under **Inference configurations**, set **Temperature** to `0` and **Maximum length** to `5`.
5. Under **Inputs**, the variable `ticket` appears with type **String** and expression `$.data`.
6. On the canvas, drag from the **Flow input** node's output `document` to the `classify` node's input `ticket`.

## 3. The condition node

1. Open the **Nodes** tab (left of the canvas) and drag a **Condition** node onto the canvas. Name it `isRefund`.
2. In its panel, rename the input to `category` with type **String**.
3. Under **Conditions**, name the first condition `refund` and set its expression to `category == "refund"`. Leave the **Default** condition.
4. Connect the `classify` node's output `modelCompletion` to the condition node's input `category`.

Conditions are checked in order, and the **Default** branch runs when none matches.

## 4. Two reply prompts and two outputs

1. Drag a second **Prompt** node, name it `refundReply`, choose **Define in node**, the same model, and the message:

```text
Write a two-sentence reply to this customer. Confirm we received the refund request and say a refund is
processed within 5 working days after the item is returned. Ticket: {{ticket}}
```

2. Drag a third **Prompt** node, `generalReply`, same model, message:

```text
Write a two-sentence friendly reply to this customer saying a support agent will answer within one working
day. Ticket: {{ticket}}
```

3. Connect the **Flow input** `document` output to the `ticket` input of **both** reply prompts.
4. Draw the branches: from the condition node's `refund` condition to `refundReply`, and from its **Default** condition to `generalReply`.
5. Rename the existing **Flow output** node to `refundOut` and connect `refundReply`'s `modelCompletion` to it. Drag a second **Flow output** node, name it `generalOut`, and connect `generalReply`'s `modelCompletion` to it.
6. Choose **Save**. The builder checks the flow and lists any problem, such as an unconnected input.

## 5. Test with traces

1. Open the **Test flow** panel (right side). Turn on **Show trace** if offered.
2. Enter: `I returned the blue jacket last week and still have not got my money back.` and run it.

The output comes from `refundOut`: a two-sentence reply about the refund. Open the trace: you see `classify` produced `refund`, the condition chose `refund`, and only `refundReply` ran.

3. Enter: `My parcel tracking has not updated for four days.` and run it.

This time the trace shows `delivery`, the **Default** branch, and the output comes from `generalOut`.

If a refund ticket goes down the default branch, read the `classify` output in the trace: the expression only matches the exact word `refund`, which is why the prompt asks for one lowercase word with temperature 0.

## 6. Publish a version and an alias

1. Go back to the flow's details page (choose the flow name at the top of the builder, or **Flows**, then `ticket-router`).
2. In **Versions**, choose **Publish version**. Version `1` is an immutable snapshot of the working draft.
3. In **Aliases**, choose **Create alias**. **Alias name**: `live`. Choose **Use an existing version** and pick version `1`. Choose **Create alias**.
4. Copy the **Flow ID** (on the flow details page) and the alias **ID** (in the **Aliases** list).

Applications call the alias, so you can publish version 2 later and move `live` to it, or back, without changing code.

## 7. Call the flow from code

In **AWS CloudShell**:

```bash
export FLOW_ID="<flow-id>"
export ALIAS_ID="<alias-id>"
python3 - <<'PY'
import os, boto3
client = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
for ticket in ["Please refund my order 5521, the shoes were the wrong size.",
               "How do I change the email address on my account?"]:
    r = client.invoke_flow(flowIdentifier=os.environ["FLOW_ID"], flowAliasIdentifier=os.environ["ALIAS_ID"],
                           inputs=[{"content": {"document": ticket}, "nodeName": "FlowInputNode",
                                    "nodeOutputName": "document"}])
    for event in r["responseStream"]:
        if "flowOutputEvent" in event:
            out = event["flowOutputEvent"]
            print(f"{out['nodeName']}: {out['content']['document'][:120]}")
        elif "flowCompletionEvent" in event:
            print("  status:", event["flowCompletionEvent"]["completionReason"])
PY
```

Expected: `refundOut: ...` then `status: SUCCESS` for the first ticket, and `generalOut: ...` then `status: SUCCESS` for the second.

## Check your work

- In the test panel, the refund ticket ended at `refundOut` and the delivery ticket at `generalOut`, and the traces show why.
- The flow has version `1` and an alias `live` that points to it.
- The Python call through the alias returned replies from both outputs with `SUCCESS`.

## Clean up

1. On the flow details page, delete the alias `live` (select it, **Delete**), then choose **Delete** for the flow itself and confirm.
2. Open **IAM**, **Roles**, search for the role the console created for the flow (its name starts with `AmazonBedrockExecutionRoleForFlows_`), and delete it.

## Troubleshooting

- **`ValidationException` mentioning `FlowInputNode`**: your input node has another name. Use the name shown on the **Flow input** node.
- **Save reports an unconnected input**: every node input needs a connection; check both reply prompts get `ticket` from the flow input.
- **`AccessDeniedException` when the flow runs**: the flow's service role can't call the model you picked; create the flow again with a new service role after choosing the models, or add `bedrock:InvokeModel` for that model (and its inference profile) to the role.
- **Every ticket takes the default branch**: the classifier's output has extra words or spaces; check the trace and tighten the classify prompt.
