# Capstone: plan an automation for your own work

Think about the last week at work. Somewhere in it there was a task you did ten times the same way: copying invoice details into a sheet, sorting a shared inbox, chasing the same status update. That task is your capstone. You already know the n8n pieces. What turns them into something your team trusts is a plan: the right process, a one-page design, a small first build, a careful rollout and a way to measure it.

## Choose the process

A good first automation is:

- **Frequent**: it happens daily or weekly, so the time saved adds up.
- **Rule-heavy, with a few judgement steps**: most steps follow fixed rules, and only one or two need AI to read, classify, extract or draft.
- **Measurable**: you can count how long it takes now, how often it goes wrong and how many items there are.
- **Low harm when a step goes wrong**: a person can catch and fix a mistake before it reaches a customer or moves money.

Avoid starting with a process that changes every week, depends on one person's judgement at every step, or sends money with no check.

## Map it

Write the process as it really happens today, then mark each step:

- **Trigger**: what starts it (an email arrives, a form is submitted, 9:00 every day).
- **Steps**: what happens next, in order.
- **Decisions**: where it branches, and on what rule.
- **AI**: the steps where a model reads or writes text.
- **Approval**: where a person must say yes before anything leaves the building.

## The one-page design

Before you build, fill in one page. This is the capstone template:

| Section | Questions to answer |
|---|---|
| Trigger | What starts the workflow, and how often? |
| Steps | The nodes in order, with the If, Switch or classifier decisions |
| AI | Which node, which model, what output fields, and how you check them |
| Approval | Who approves what, through which channel, and what happens after a time limit |
| Data | Inputs and outputs, the credentials needed (least access), what is stored, where and for how long |
| Errors | Retries, error outputs, the error workflow, and who gets the alert |
| Tests | The test set (10 to 20 real cases with expected answers) and the metric |
| Cost | Items per month, tokens per item, the model's price and the n8n side; check the current pricing pages |

If you can't fill in a section, you have found a question to answer before building, not after.

## Build small

Get one path working from trigger to result, with pinned data, before you add branches. Then add the error handling, the approval step and the second and third categories. A small workflow that runs every day is worth more than a large one that is never finished.

## Roll out in stages

1. **Shadow mode**: the workflow runs on real inputs, but the AI only drafts or suggests. People still do the work and compare. You learn where it is wrong without anyone being affected.
2. **Approval**: the workflow does the work, and a person approves each result with Send and Wait for Response before it is sent.
3. **Automatic for the safe cases**: once the numbers are good, let the clear, low-risk cases run on their own, and keep approval for the rest.

## Measure and improve

Track three numbers from before the automation and after:

- **Time saved**: minutes per item multiplied by items per month.
- **Error rate**: how many results a person had to correct.
- **Cost per item**: model tokens plus the n8n side, divided by items.

Add every real failure to your test set, and re-run your evaluation after each change to a prompt, model or category description.

## Worked example: supplier invoices

A finance team receives supplier invoices as PDF attachments and types the details into a sheet.

- **Trigger**: a Gmail trigger on new emails with the label Invoices.
- **Steps**: Extract from File reads the PDF; the Information Extractor pulls out supplier, invoice number, amount and due date; an If node checks every field is present and the date is valid.
- **AI**: the Information Extractor, with a small, fast model.
- **Approval**: a Send and Wait for Response message to the finance lead for amounts above a limit the team chooses.
- **Data**: a data table of invoices; the Gmail credential reads only that label's mail where possible; records kept as long as finance policy says.
- **Errors**: Retry On Fail on the extractor, failed items marked for a person, and 'Error alerts' as the error workflow.
- **Tests**: fifteen past invoices with the correct fields typed in, run as an evaluation.
- **Cost**: invoices per month times tokens per invoice times the model's price, plus executions on n8n Cloud.

It starts in shadow mode for two weeks, then moves to approval.

## Try it

1. Write down three repetitive tasks from your own week and score each on frequency, clear rules, measurability and harm.
2. Pick the best one and fill in the capstone template on one page.
3. In n8n, create an empty workflow with the process name and paste the design into a sticky note, so the plan stays with the build.
4. Clean up: nothing to delete; keep the workflow as the starting point of your build.

## Common mistakes

- Choosing the hardest, most visible process first.
- Building every branch before one path works.
- Going straight to automatic, with no shadow mode or approval.
- Not measuring the "before" numbers, so you can't show the gain.
- Changing a prompt without re-running the test set.

## Key terms

- **One-page design**: a short plan covering trigger, steps, AI, approval, data, errors, tests and cost.
- **Shadow mode**: the automation runs beside the people doing the work, without acting on its own.
- **Rollout**: moving from shadow mode to approval to automatic, in stages.
- **Cost per item**: what one processed item costs in tokens and executions.
