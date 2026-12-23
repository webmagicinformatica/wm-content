# Running costs: executions, tokens and keeping the bill small

Your request desk has run for a month. Two bills arrive: one for n8n, or for the server it runs on, and one from your model provider. Neither should be a surprise. This page shows what each bill counts, how to estimate it before it arrives, and the simple changes that keep it small. Prices and plan sizes change, so the numbers here are only for working out; check the current pricing pages for real ones.

## Two bills

| | The n8n side | The model side |
|---|---|---|
| What it counts | Executions (on n8n Cloud) | Tokens |
| n8n Cloud | A plan that includes a number of executions | |
| Self-hosted | The server, and your time to look after it | |
| Model provider | | Input and output tokens, usually priced separately per million |
| Grows with | How often workflows run | How much text you send and the model writes |

The free self-hosted Community Edition has no execution quota (paid plans, Cloud or self-hosted, do), but the server costs money every month, and updates, backups and fixes take your time.

## What counts as an execution on n8n Cloud

An **execution** is one run of a workflow. A run through two nodes or forty nodes counts the same: one. According to n8n's documentation:

- Only **production** executions count: runs started by a trigger, a schedule or a poll, in a published workflow.
- A **Schedule Trigger** counts one execution every time it fires, whatever happens next.
- A **polling trigger**, which checks an app for new items, counts only when it finds new data.
- Each request that starts a **Webhook** or form counts as one.
- **Manual** runs from the editor, **sub-workflows** (only the parent counts) and **error workflows** don't count.

The rules and plan sizes can change, so check the current pricing page and documentation.

## Worked example: the request desk

Say the desk gets 100 requests a day, about 3,000 a month.

| | Before | After |
|---|---|---|
| Requests a month | 3,000 | 3,000 |
| Executions on Cloud | 3,000 | 3,000 |
| Requests that reach the AI steps | 3,000 | 2,400 (spam and short messages filtered out) |
| Input tokens per request | 2,000 | 1,200 (only the message is sent) |
| Output tokens per request | 200 | 200 |
| Input tokens a month | 6 million | about 2.9 million |
| Output tokens a month | 0.6 million | about 0.5 million |

The 2,000 input tokens cover the guardrail check, the Information Extractor and the Text Classifier together; find your own numbers by opening a few executions, where AI nodes often show token usage.

**Monthly model cost = input tokens (in millions) × input price per million + output tokens (in millions) × output price per million.**

Take the prices from your provider's pricing page. In the example, input tokens fall by more than half. Moving the easy steps to a smaller model lowers the price per million as well. Notice that executions did not change: filtering inside a workflow saves tokens, not runs.

## Cutting model cost

- **Filter before the AI step.** An If or Filter node that drops spam, duplicates and empty messages costs nothing in tokens.
- **Send only the text needed.** The message, not the whole form, email thread or HTML page.
- **Use a smaller model for easy tasks.** Classifying a request rarely needs the largest model. Test on your examples first.
- **Ask for shorter outputs.** "One sentence" in the prompt, and a maximum token setting on the chat model where offered.
- **Batch.** One call that summarises a day's requests, as the daily digest does, instead of one call per request.
- **Count the checks too.** Model-based guardrails, such as Jailbreak, use tokens on every run. Cheaper checks, such as Keywords, use none.

## Cutting execution cost

- **Fewer polling triggers.** If an app can call a webhook when something happens, that is usually better than checking every few minutes.
- **A sensible schedule.** A Schedule Trigger every minute is about 43,200 executions in a 30-day month, even when there is nothing to do. Once an hour is 720.
- **Combine small workflows.** Five tiny workflows on the same schedule are five executions each time; one workflow doing the five jobs is one.

## Watching the cost

- At your model provider, open the **usage page** and set a **spending limit** or budget alert.
- In n8n, **Insights**, where your plan includes it, shows production executions and failures over time. On Cloud, your usage is shown in your account.
- Once a month, look at the biggest workflows by executions and tokens, and ask whether each AI step still needs its model.

## Try it

1. Open the Executions list of your busiest workflow and count roughly how many production runs it had last week.
2. Open one execution and find the token usage of each AI node, if shown. Add them up.
3. Multiply by your monthly volume, and use your provider's pricing page to estimate the monthly model cost.
4. Pick one change from the lists above, make it, and compare the token count of a new execution.
5. Nothing new was created, unless you made a test copy of a workflow; delete it when you finish.

## Common mistakes

- Running a schedule every minute "just in case".
- Sending a whole email thread or web page when the model needs one paragraph.
- Using the largest model for every step without testing a smaller one.
- Forgetting that model-based guardrails and retries also use tokens.
- Having no spending limit at the model provider.

## Key terms

- **Execution**: one run of a workflow, whatever its number of nodes.
- **Production execution**: a run started by a trigger in a published workflow, not by you in the editor.
- **Polling trigger**: a trigger that checks an app for new items at intervals.
- **Token**: a small piece of text; the unit models are priced in.
- **Spending limit**: a cap or alert you set at the model provider.
- **Insights**: n8n's view of executions and failures over time, on plans that include it.
