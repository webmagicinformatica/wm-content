# Human approval: send a message and wait for a response

A customer asks for a refund. Your workflow reads the message, and a language model drafts a polite reply in seconds. The draft is usually good, but "usually" is not good enough for a message that promises money back. You want a person to read it first and click one button: send it, or don't. In n8n, a workflow can send someone a message, pause, and carry on only when that person answers.

## Why people stay in the loop

The rule of thumb is simple: **AI drafts, people decide**. Put a human check in front of any step that:

- sends something to a customer, a supplier or the public
- spends money, gives a refund or changes a price
- deletes or overwrites records
- is hard to undo if the model gets it wrong

Steps that only sort or summarise requests for your own team usually don't need one. Spend a person's time where a mistake would cost more.

## Send and Wait for Response

Many app nodes have a special operation for this, usually called **Send and Wait for Response**. You find it on the Message resource of nodes such as Gmail, Slack, Telegram and Microsoft Teams. (The Gmail documentation page calls it Send and Wait for Approval; use whichever name your node shows.)

The node sends a message, then pauses the execution until someone answers. You choose a **Response Type**:

| Response type | What the person sees | Good for |
|---|---|---|
| Approval | One or two buttons, for example Approve and Decline | Yes or no decisions |
| Free Text | A button that opens a form with one text box | Corrections or a short instruction |
| Custom Form | A button that opens a form you design | Several answers at once, such as a new amount and a reason |

With the Approval type, **Type of Approval** sets whether there is only an approval button or both approve and decline buttons, and you can change the button labels.

When the person clicks, the node's output contains the answer. For an approval, the output includes a field `approved` set to `true` or `false`, plus the time of the response.

## What happens while the workflow waits

An execution that is waiting is not running and not finished. In the Executions list it shows as **waiting**. n8n stores the execution's data in its database while it waits, so a long wait doesn't keep anything busy. When the answer arrives, n8n loads the data again and the execution continues from the same node, with the same data.

Don't wait forever. Turn on **Limit Wait Time** and choose an interval (for example 24 hours) or a fixed date and time. When the limit passes, the workflow resumes without an approval. Route that case like a decline, so nothing is sent by accident.

By default the buttons open a small page on your n8n instance, so if n8n runs only on your computer, click them in a browser on that computer. Slack and Telegram can also take the click inside the chat app, but that needs n8n reachable over public HTTPS; check the node's documentation.

## The Wait node

For pauses that are not about a person's answer, use the **Wait** node. It can resume:

- **After Time Interval**: for example after 10 minutes
- **At Specified Time**: on a date and time you pick
- **On Webhook Call**: when another system calls a unique resume URL
- **On Form Submitted**: when someone fills in a form that the node shows

The webhook and form options also have Limit Wait Time. Send and Wait is the quick way to get an approval; the Wait node suits timing and complex approvals.

## Routing the answer

After the approval step, add an **If** node:

- **true** (`approved` is true): send the reply, or update the record
- **false** (declined, or time ran out): mark the request for a person, or send the draft back for edits

## Keep the reviewer's job small

A good approval message lets someone decide in seconds, on a phone:

- the **draft** the AI wrote
- the **original** request, or a one-line summary of it
- who it is for and what will happen on Approve
- one or two buttons, nothing more

If reviewers must open three systems to decide, they start clicking Approve without reading.

## Worked example

Asha runs support for a small online shop. Her workflow:

1. An n8n Form Trigger receives a billing question.
2. A Basic LLM Chain drafts a reply using the shop's refund policy.
3. A Gmail node with Send and Wait for Response emails Asha the question and the draft, with Approve and Decline buttons and a 24-hour time limit.
4. An If node checks `approved`. True: the reply goes to the customer and the record is marked replied. False: the record is marked needs_human, and Asha writes the reply herself.

## Try it

1. Create a workflow with a Manual Trigger.
2. Add your Gmail or Telegram node, choose the Message resource and the **Send and Wait for Response** operation, and send yourself the text "Approve this test?".
3. Set the response type to Approval with approve and decline buttons.
4. Run the workflow. Open the Executions list in another tab and see the execution waiting.
5. Click Approve in the message, then look at the node output and find `approved`.
6. Clean up: delete the test workflow if you don't need it.

## Common mistakes

- **Approving everything.** Reviewers stop reading. Approve only where mistakes cost money or trust.
- **No time limit.** Executions wait forever and nobody notices. Set Limit Wait Time and handle the timeout.
- **Treating a timeout as a yes.** Route anything that isn't an explicit approval to the safe path.
- **Hiding the draft.** Show what will be sent, not just "Please approve request 42".

## Key terms

- **Human in the loop**: a person checks or decides at a chosen step of an automated process.
- **Send and Wait for Response**: an operation on many app nodes that sends a message and pauses until someone answers.
- **Response Type**: Approval, Free Text or Custom Form.
- **Waiting execution**: a paused run, stored until it resumes.
- **Limit Wait Time**: resume automatically after an interval or at a set time.
- **Wait node**: pauses for a time, until a date, or until a webhook call or form.
