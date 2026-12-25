# No-code or code for AI: when to switch

Your leave policy helper works well for your team. Your inbox sorter handles a few dozen messages a day. Then your manager asks: "Can we run the same check on all 3,000 supplier invoices from last year, and put the results in one table?" That is the moment many people discover the edge of no-code tools. This page helps you see where that edge is, and how small the step to code really is.

## When no-code wins

No-code assistants and workflow tools are the right choice when the job fits the app:

- **Personal productivity**: drafting, summarising, planning, research in an assistant you already use.
- **A team assistant over documents**: a custom GPT, a Claude Project, a Gem or a NotebookLM notebook with your policies.
- **Simple automations between popular apps**: a new form entry goes to a sheet, an email gets a label and a draft.

These are quick to build, easy to change and easy for others to understand. If your job fits here, stay here.

## Signs you have outgrown no-code

| Sign | What it looks like |
|---|---|
| Custom logic | "Only flag an invoice if the total is above a limit and the supplier is new" |
| Many records at once | Hundreds or thousands of rows, files or messages in one run |
| Exact control | You need a specific model, a fixed system prompt and settings that stay the same |
| Testing | You want to rerun the same 50 examples after every change and compare the results |
| Cost per request | A chat plan's limits get in the way, or you want to pay only for what you use |
| Your own app | You want the AI inside a website, a form or a tool of your own |

One sign on its own may not be enough to switch. Two or three together usually are.

## What code gives you

With a few lines of Python you call the AI provider's **API** directly. An API is a way for programs to talk to a service. Through it you can:

- **Choose the model**: a large model for hard tasks, a small fast model for simple, high-volume ones.
- **Set the system prompt**: standing instructions, as in a custom assistant, but fixed in your code.
- **Set the temperature**: how varied or how predictable the answers are.
- **Force structured output**: the reply must match the fields you define, so it drops straight into a table.
- **Loop over thousands of items**: the same request for every row in a file, with the results saved.

You pay per use on most APIs, based on how much text goes in and comes out. Check each provider's current pricing page and free-tier limits.

## You don't need to be a software engineer

You don't need to install anything to start. **Google Colab** runs Python notebooks in your browser. A notebook is a page of small code cells that you run one at a time, so you can check each step before the next. A first useful program is often fewer than twenty lines.

AI assistants help here too. You can ask ChatGPT, Claude, Gemini or Microsoft Copilot to explain a line of code, or to fix an error. Then you run it yourself to check.

## The middle path

It isn't all or nothing:

- Workflow tools such as n8n have **code steps**, where you add a few lines of JavaScript or Python inside a workflow.
- Code can call the same apps and services that workflow tools connect to.

So you can keep the workflow you have, and add a small piece of code only where you need it.

## Worked example: the invoice check

Asha's team gets the request about 3,000 invoices.

- **No-code attempt**: uploading files to a chat one by one is slow, the answers come back in different formats, and nobody can rerun it the same way next month.
- **Code**: a notebook reads each invoice text, sends it to a model with a fixed system prompt and a temperature of 0, asks for the fields vendor, date, currency and total, checks that the line items add up, and writes one row per invoice to a CSV file.

The code version is repeatable, testable and easy to rerun next month. The policy helper for staff stays no-code, because that job fits the app.

## What comes next

The path into code is short and practical: a little Python in Colab, how to get and protect an API key, and then your first API call.

## Try it

1. List three AI tasks you do or would like to do at work.
2. For each one, check the six signs in the table above and count how many apply.
3. Mark each task "no-code" or "code", and write one sentence on why.
4. Clean up: nothing to clean up; keep the list in your notes.

## Common mistakes

- Switching to code for a job a custom assistant already does well.
- Staying with copy and paste for a job with thousands of items.
- Thinking you must learn all of Python first. A few basics are enough to start.
- Forgetting the middle path: a code step inside a workflow.

## Key terms

- **No-code**: building with forms, buttons and canvases instead of writing code.
- **API**: a way for programs to talk to a service.
- **System prompt**: standing instructions sent with every API request.
- **Temperature**: a setting for how varied the answers are.
- **Structured output**: a reply that matches fields you define.
- **Notebook**: a page of code cells you run one at a time, as in Google Colab.
