# What workflow automation is, and where AI fits

Every morning, someone on a support team opens the shared inbox. They read each new email, copy the customer's name and question into a spreadsheet, and forward the email to the right person. It takes an hour. It is the same every day. And it is easy to get wrong when the inbox is busy.

Work like this is what workflow automation is for.

## What a workflow is

A **workflow** is a set of steps that runs on its own, the same way, every time. It has two parts:

- **A trigger**: the event that starts a run. A new email arrives, someone submits a form, or the clock reaches 9:00.
- **Steps**: what happens next. Each step does one small job: read some data, change it, save it somewhere or send a message.

A useful picture: a workflow is a recipe that a kitchen assistant follows the same way every time. The order coming in is the trigger. The recipe is the steps.

## Everyday examples

You probably already do processes like these by hand:

| Trigger | Steps |
|---|---|
| A customer fills in a contact form | Save the answers as a new row in a spreadsheet, then send a thank-you email |
| The clock reaches 9:00 each morning | Collect yesterday's sales and email a short report to the manager |
| A support request arrives | Route it to the billing team or the technical team, depending on its topic |

## Rule-based steps and judgement steps

Look closely at the steps in any process and you will find two kinds.

**Rule-based steps** follow a fixed rule. Copy this field. Keep only orders over a certain amount. If the topic is Billing, send it to the billing team. A computer does these perfectly, every time, with no AI.

**Judgement steps** need someone to read and decide. Read an email and work out what it is really about. Pull the order number out of a long, messy message. Write a polite first reply. These used to need a person. Today a **language model** (the kind of AI behind chat assistants) can do them well enough to help.

| | Rule-based steps | Judgement steps |
|---|---|---|
| Examples | Copy, filter, route by a fixed rule | Decide the topic of an email, pull out details, draft a reply |
| Result | The same every time | Usually right, sometimes wrong |
| Needs AI? | No | A language model helps |

## What AI is good at in a workflow, and what it is not

AI is useful for four kinds of job:

- **Classify**: sort a message into a category, such as Billing, Technical or Other.
- **Extract**: pull details out of messy text, such as a name, an order number or a date.
- **Summarise**: turn a long email or document into a few lines.
- **Draft**: write a first version of a reply for a person to check.

AI is not good at everything:

- It can get **exact maths** wrong. Let a normal step do the sums.
- It can state something false with full confidence. Its answers are not **guaranteed facts**.
- It should not make **final decisions** with no human check where a mistake would hurt, such as a refund, a contract or a hiring decision.

Back to the kitchen: AI is the assistant who can also taste the dish and judge it. That is useful, but the chef still checks before the plate goes out.

## Worked example: the support inbox as a workflow

Here is the support inbox from the start of this page, turned into four connected boxes:

1. **Trigger**: a new email arrives in the support inbox.
2. **AI step**: read the email, choose a category (Billing, Technical or Other) and pull out the customer's name.
3. **Save**: add a row to the spreadsheet with the name, category and message.
4. **Notify**: send a short message to the right team.

Only the step that needs judgement uses AI. The other three follow fixed rules.

## A quick test for a good first automation

Ask four questions about a process before you automate it:

1. **Frequent?** Daily or weekly work pays back sooner than a task you do twice a year.
2. **Repetitive?** The same steps each time.
3. **Rules mostly clear?** You could explain the steps to a new colleague in a few minutes.
4. **Low harm if a step goes wrong?** A mistake is small and easy to fix.

Copying form replies into a sheet passes all four. Approving payments does not, at least not without a human check.

## No code needed

You will build workflows in **n8n** (say "n-eight-n"). It is a visual tool: you place boxes on a canvas and connect them. You don't need to write code. Code is available when you want it, but everything here works without it.

## Try it

You don't need n8n for this one. Use a sheet of paper or a note on your phone.

1. Write down three tasks you or your team repeat every week.
2. For each task, write its trigger: what event starts it?
3. List its steps, and mark each one **R** (rule-based) or **J** (judgement).
4. Score each task on the four questions: frequent, repetitive, rules mostly clear, low harm.
5. Circle the task with the most yes answers. Keep the note: it is a good candidate to build once you know n8n.

## Common mistakes

- **Using AI for a step a rule can do.** Routing by a dropdown value needs an If or Switch step, not a language model.
- **Trusting AI output as fact.** Treat a model's answer as a good guess. Check numbers with normal steps and keep a person on decisions that matter.
- **Starting with the hardest process.** A rare, high-risk process is a poor first project. Start with something frequent and low harm.

## Key terms

- **Workflow**: a trigger followed by steps that run on their own.
- **Trigger**: the event that starts a workflow run.
- **Rule-based step**: a step that follows a fixed rule and needs no AI.
- **Judgement step**: a step that needs reading and deciding, where a language model can help.
- **Language model**: the kind of AI that reads and writes text, as used in chat assistants.
- **Classify, extract, summarise, draft**: the four jobs AI does well in a workflow.
