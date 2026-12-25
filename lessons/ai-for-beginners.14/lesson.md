# Automate your inbox with AI and n8n (no code)

Monday morning, forty new messages. Some are complaints, some are simple questions, a few are invoices, and one is urgent. You read each one, decide what it is, and copy some of them into a spreadsheet. A workflow tool with an AI step can do the sorting for you and even draft the replies, while you stay the one who decides what gets sent.

## What workflow automation is

Think of a sorting office. Letters arrive. A clerk reads each one and puts a label on it. Conveyor belts carry each letter to the right desk.

A workflow tool works the same way:

- A **trigger** starts the workflow: a new email, a new form entry, a new row in a sheet.
- A chain of **steps**, called **nodes**, then moves the data from app to app.
- One of those nodes can be an **AI step**: the clerk who reads and labels.
- **Routing** nodes are the conveyor belts that send each item to the right place.

You build it on a canvas by adding nodes and connecting them with lines. No code is needed.

## The tools

- **n8n**: a workflow tool you can use as a cloud service (n8n Cloud) or run yourself on your own computer or server. It has built-in AI nodes.
- **Zapier** and **Make**: similar cloud tools with many app connections.
- **Microsoft Power Automate**: fits best if your work lives in Microsoft 365 (Outlook, Teams, SharePoint).

The ideas below work in all of them. The names of the nodes differ.

## The AI step

The AI step sends the text of each message to a chat model, along with instructions, and gets back **structured fields** instead of free text:

- **category**: for example complaint, question, invoice or other
- **priority**: high, normal or low
- **draft_reply**: a short, polite reply for a person to review

Structured fields matter because the next node needs something it can test, such as "category equals complaint". In n8n, you can do this with a **Basic LLM Chain** node that asks for these fields, or use the **Text Classifier** node, which sorts each message into the categories you list. Either one connects to a chat model, such as a Gemini model, through a credential.

Your instructions to the model are like the instructions for a custom assistant: the categories and what each means, the tone of the drafts, and rules such as "never promise a refund" and "never include prices".

## Routing

After the AI step, an **If** node (two paths) or a **Switch** node (many paths) sends each category somewhere different:

| Category | Where it goes |
|---|---|
| Complaint | A chat alert to the team lead, and a draft reply saved for review |
| Invoice | A new row in the accounts spreadsheet |
| Question | A draft reply saved for review |
| Other | A label, to read later |

## Keep a human in the loop

The most important design choice: **save drafts, don't send them**. The AI can misread a message, choose the wrong tone or invent a detail. A person reviews each draft and presses send. Add rules for what the AI must never do, and check a sample of the results each week to see whether the labels are still right.

## Costs and keys

- Every AI step uses **tokens** on your AI provider's key, once per message. A busy inbox means many calls, so check your provider's current pricing page and free-tier limits.
- Connect apps and AI providers through the tool's **credentials** store. Never paste a key into a node's text field or into the instructions, where anyone who opens the workflow can see it.
- The workflow tool itself also has plans and limits; check its current plan page.

## Worked example: the "Inbox sorter"

1. **Trigger**: a form (n8n's Form Trigger) where you paste a message. Later, you could swap it for an email trigger.
2. **AI step**: a Basic LLM Chain with the instructions above, using a Gemini model through a credential. It returns category, priority and draft reply.
3. **Switch**: routes on category to four branches.
4. **Each branch**: an Edit Fields node that adds a label and keeps the draft, ready for review. Nothing is sent.
5. **Check**: open the executions list and see which branch each message took.

The form is a safe way to start, because you control every test message.

## Try it

1. Sign in to n8n Cloud (or your own n8n) and create a workflow named "Inbox sorter".
2. Add a Form Trigger with one field, "Message".
3. Add a Text Classifier node with three categories and a sentence describing each, connected to a chat model through a credential.
4. Connect each category's output to an Edit Fields node that sets a label.
5. Submit five test messages and check each route in the executions list.
6. Clean up: turn the workflow off when you are done (unpublish or deactivate it, depending on your n8n version).

## Common mistakes

- Letting the workflow send replies automatically before you trust it.
- Asking the AI for a paragraph instead of fixed fields, so the routing node has nothing reliable to test.
- Pasting an API key into a node instead of using a credential.
- Forgetting that every message costs tokens.
- Sending real customer data to a tool your organisation hasn't approved.

## Key terms

- **Workflow**: a chain of steps that runs automatically.
- **Trigger**: the event that starts a workflow.
- **Node**: one step in a workflow.
- **Routing**: sending items down different paths based on a value.
- **Human in the loop**: a person reviews the AI's output before anything happens.
- **Credential**: a saved, protected login or key that nodes use.
