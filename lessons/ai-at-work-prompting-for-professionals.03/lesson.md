# Brief AI like a new colleague: the briefing card

Think about the last time a good manager handed you a new piece of work. They probably told you what the situation was, what they needed, who it was for, roughly how it should look and what to watch out for. You could start straight away, without coming back with a list of questions.

A strong prompt does the same job. The **briefing card** is a simple checklist of six parts that turns a vague request into a clear brief, for any task and in any assistant.

## The six parts

| Part | The question it answers | Example |
|---|---|---|
| **Role** | Who should the AI act as? | "Act as an experienced operations manager." |
| **Context** | What is the situation, and why now? | "Our team moved to a new ticketing tool on Monday." |
| **Task** | What exactly should it produce? | "Write this week's team update." |
| **Audience** | Who will read it, and what do they know? | "My director, who was not in our meetings." |
| **Format** | How long, what structure, what tone? | "Under 200 words, three headings, plain tone." |
| **Limits** | What should it not do or invent? | "Use only my notes. Write [CHECK] where something is missing." |

### Role

Role tells the assistant which expertise and point of view to bring. "Act as an experienced HR partner" or "act as a careful financial analyst" shifts the vocabulary, the priorities and the level of detail. Keep it short and relevant. A role is helpful, but on its own it does not fix a missing context.

### Context

Context is the situation: the background, what has already happened and why the task matters now. This is where most of the "only you know" details from a generic answer belong. Two or three sentences are often enough.

### Task

Give one clear verb and one outcome: "write", "summarise", "compare", "draft three options". If the job is big, split it into steps and ask for one step at a time, for example an outline first, then the full draft.

### Audience

Say who will read the result and what they already know. This is the part people leave out most often, and it changes the answer a lot. An update for your own team can use shorthand. The same update for a senior leader needs the outcome first, less detail and no internal jargon.

### Format

Describe the shape you want: length, structure, headings, bullet points or a table with named columns, and the tone. "Three short paragraphs" or "a table with columns for task, owner and due date" leaves much less to guess than "make it professional".

### Limits

Limits say what not to do. The most useful limit is about missing information. Without it, the assistant fills gaps with plausible inventions, such as a made-up date or an owner nobody agreed. Tell it what to write instead:

> If any information is missing, write [CHECK] instead of guessing.

Other common limits: "use only the notes below", "do not promise dates", "no jargon", "do not mention pricing".

## Worked example: the weekly team update

Kavya Rao leads a small support team at Northwind Traders (a made-up company). Every Friday she sends an update to her director.

**Lazy prompt:**

```text
Write a weekly team update.
```

The answer is a cheerful template with placeholders like "[Achievement 1]" and phrases such as "the team continued to make great progress". It is useless.

**Full brief with the briefing card:**

```text
Role: Act as an experienced support team lead.
Context: My team of six moved to a new ticketing tool on Monday.
Ticket backlog fell from 140 to 95. Two people are still in training.
Task: Write this week's update from the notes above.
Audience: My director, Sameer, who was not in our meetings and
wants outcomes, not detail.
Format: Under 200 words. Three headings: Progress, Risks, Next week.
Plain, calm tone.
Limits: Use only these facts. If anything is missing, write [CHECK]
instead of guessing. Do not promise dates.
```

The second answer leads with the backlog drop, names the training gap as a risk, and marks the missing next-week plan with [CHECK] rather than inventing one. Kavya fills that in, reads it once and sends it.

The labels ("Role:", "Context:" and so on) are optional. They help you check you have not missed a part, and they help the assistant see the structure. Plain sentences work just as well.

## You rarely need all six at length

The card is a checklist, not a form. For a quick question, one sentence of context and a format may be enough. As a rule of thumb, **context and audience change the answer most**, so if you only have time for two parts, give those. Role and format refine the answer. Limits protect you from inventions.

## Try it

1. Write a lazy one-line prompt for a task you do every week, using made-up details.
2. Run it and save the answer.
3. Rewrite it with all six parts of the briefing card, including a [CHECK] limit.
4. Run the full brief in a new chat and compare. Note which part made the biggest difference.

## Common mistakes

- Leaving out the audience, so the tone and detail level are wrong.
- Giving a role but no context, and expecting expertise to replace facts.
- Asking for several big outputs in one task instead of splitting them.
- Forgetting a limit for missing information, then finding invented dates or owners.
- Treating the card as a form that must always be filled in at length.

## Key terms

- **Briefing card**: a six-part checklist for a prompt: role, context, task, audience, format and limits.
- **Role**: the expertise or point of view you ask the assistant to take.
- **Limits**: instructions about what not to do or invent, including what to write when information is missing.
- **[CHECK] marker**: a word the assistant writes in place of missing information, so you can find and fill the gaps.
