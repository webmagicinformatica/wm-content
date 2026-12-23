# Sub-workflows and loops: building bigger automations in parts

After a few months, your request desk has forty nodes. Three different branches each send a Slack message to the team, each built slightly differently. When the team moves to a new channel, you have to find and fix all three. And when 300 old requests need a summary, the model provider starts refusing your calls halfway through. Both problems have the same cure: build in parts.

## Sub-workflows: one job, one workflow

A **sub-workflow** is an ordinary workflow that another workflow calls, like a helper you ask to do one job.

- The **calling** workflow uses the **Execute Sub-workflow** node. You pick the workflow to call (for example from a list), fill in its inputs, and get its result back as the node's output.
- The **called** workflow starts with the trigger **When Executed by Another Workflow** (the Execute Sub-workflow Trigger). There you list the fields it accepts.

The trigger has three **input data modes**:

| Mode | Meaning |
|---|---|
| Define using fields below | You name each input and its type, for example `message` (string) and `channel` (string). The calling node then shows these fields to fill in. |
| Define using JSON example | You paste an example of the data it expects. |
| Accept all data | It takes anything. The sub-workflow must cope with missing or odd values. |

"Define using fields below" is the clearest choice for others who reuse your work.

The Execute Sub-workflow node can **Run once with all items** (the default) or **Run once for each item**. An option, **Wait for Sub-Workflow Completion**, decides whether the main workflow waits for the result or carries on at once.

## Why split a workflow

- **Reuse**: one "Notify team" workflow serves every workflow that needs to send an alert. Change the channel once.
- **Easier testing**: you can run and check a small piece on its own.
- **Smaller canvases**: a main workflow that reads like a list of steps is easier for the next person to follow.

You don't have to start from scratch. Select a connected group of nodes on the canvas, right-click the canvas background and choose **Convert to sub-workflow**. n8n moves them into a new workflow and puts an Execute Sub-workflow node in their place. Check the result afterwards, especially expressions that refer to other nodes.

## Sub-workflows as agent tools

An AI Agent can call a sub-workflow too. Connect a **Call n8n Workflow Tool** to the agent's Tools connector and pick the workflow. Give the tool a clear description, such as "Notify the support team in Slack with a short message". The agent decides when to call it and fills in the inputs.

## Loops: n8n already processes every item

Most nodes run once for each item they receive. If 20 requests arrive, a Gmail node sends 20 emails. You don't build a loop for that.

You need **Loop Over Items** when you want to control the pace. The node splits the items into batches of a size you set with **Batch Size**:

- The **loop** output sends one batch to the next nodes.
- You connect the last node of the batch back to Loop Over Items.
- When every batch is done, the **done** output carries all the results onward.

The classic use is a **rate limit**. Say a model allows only a few requests per minute. Loop Over Items with Batch Size 10, then the model step, then a **Wait** node (for example 30 seconds), then back to Loop Over Items. Each pass sends 10 items and pauses before the next 10.

## Merge: bringing paths back together

When a workflow splits into branches, the **Merge** node joins them again. Its main modes:

- **Append**: all items from input 1, then all items from input 2.
- **Combine** by **Matching Fields**: join items that share a value, such as the same email address.
- **Combine** by **Position**: the first item of each input together, then the second, and so on.

## Name and describe your sub-workflows

A sub-workflow nobody can find is not reused. Give each one a plain name that says what it does ("Notify team", not "Workflow 12"), and a short description of its inputs and result. Then a colleague can call it without opening it.

## Worked example

Your main workflow, "Request desk", ends with an Execute Sub-workflow node that calls **Notify team** with two inputs: `message` and `urgency`. "Notify team" starts with When Executed by Another Workflow, using "Define using fields below", and sends the message to Slack. Other workflows, such as Daily digest and Error alerts, can call it too.

Separately, a monthly clean-up workflow gets 300 old rows, then uses Loop Over Items with Batch Size 10. Each batch goes to a Basic LLM Chain for a summary, then a Wait of 30 seconds, then back to the loop. When the done output fires, a Data table node saves the summaries.

## Try it

1. Create a workflow "Notify team" with the trigger When Executed by Another Workflow, input mode "Define using fields below", and one field `message` (string).
2. Add an Edit Fields node that sets `sent` to the text "Notified: " followed by the message.
3. In another workflow with a Manual Trigger, add Execute Sub-workflow, pick "Notify team", type a message and run it. Read the result.
4. Clean up: delete both test workflows when you finish.

## Common mistakes

- **Building a loop that n8n already does.** Most nodes handle every item by themselves.
- **Forgetting to connect the batch back** to Loop Over Items, so only the first batch runs.
- **Accept all data everywhere.** Callers can't see what to send, and bad data slips in.
- **Vague names**, so nobody finds or trusts the sub-workflow.
- **No Wait between batches** when the problem is a rate limit.

## Key terms

- **Sub-workflow**: a workflow called by another workflow.
- **Execute Sub-workflow**: the node that calls a sub-workflow.
- **When Executed by Another Workflow**: the trigger that starts a sub-workflow and lists its inputs.
- **Call n8n Workflow Tool**: lets an AI Agent use a workflow as a tool.
- **Loop Over Items**: splits items into batches and loops through them.
- **Merge**: joins two or more branches by appending or combining items.
