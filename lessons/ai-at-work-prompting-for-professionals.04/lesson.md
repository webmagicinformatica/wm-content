# Show it what good looks like: examples, templates and formats

You ask an assistant for a client update that is "professional but friendly, concise but warm". It comes back too formal. You ask for "a bit more friendly" and it turns overly cheerful. Adjectives are vague, and every reader, human or AI, interprets them differently.

There is a faster way: show it what good looks like.

## Examples teach style better than adjectives

One or two good examples carry a huge amount of information: the length, the tone, how sentences open, how much detail goes in, how the message ends. The assistant picks up all of it at once. Vendor guidance from the major AI providers agrees that examples are one of the strongest ways to steer the style of an answer.

A pasted example does in two seconds what a paragraph of adjectives cannot. It is like handing a tailor a shirt that fits you instead of trying to describe the fit in words.

## Say what to copy, and what not to copy

An example has two kinds of content: its **style and structure**, and its **facts**. You almost always want the first and not the second. Say so explicitly:

> Match the length, tone and structure of the examples, not their content.

Without this, the assistant may reuse a phrase, a date or even a project name from your example in the new piece. That is how an old client's name ends up in a new client's email.

## Label the parts of your prompt

When a prompt contains examples, instructions and new material, label each part so the assistant does not mix them up. Simple headings work:

```text
Example 1:
...

Example 2:
...

New task:
...
```

Labels make it clear which text is a model to learn from and which is the job to do now.

## Templates with placeholders

A **template** is a fixed structure with gaps to fill. Placeholders in square brackets show what goes where:

```text
Subject: [Project name] update, week of [date]

Hi [first name],

Done this week: [one or two results].
Coming next: [next step and date].
Need from you: [one decision or "nothing this week"].

Thanks,
[your name]
```

Give the template and your facts, and ask the assistant to fill it in. You get the same structure every time, which your readers will appreciate. Templates are also a natural thing to save and reuse, which you will do when you build a personal prompt kit.

## Named formats

When you do not have an example, name the format precisely. Compare these:

| Vague | Precise |
|---|---|
| "Make it short" | "Under 120 words" |
| "Use bullets" | "No more than five bullets, each under 15 words" |
| "Put it in a table" | "A table with columns: Task, Owner, Due date, Status" |
| "Write an email" | "A subject line plus three short paragraphs: what happened, what it means, what you need" |
| "Add some structure" | "Headings: Summary, Risks, Next steps" |

Naming the columns of a table is especially useful. It decides what information the assistant must find, and it makes gaps obvious.

## Pick examples you would be happy to send

The assistant copies whatever you show it, including the bad habits. If your example is wordy, the output will be wordy. If it buries the main point, so will the output. Choose examples you would be proud to send again, and remove anything confidential or personal from them first. For practice, write your own made-up examples.

## Worked example: a new client update from two past ones

Imran works with clients at a made-up agency. He has two past updates he liked, both short, with the result first and a single question at the end. Now he needs one for a new client, Lakeside Clinic.

```text
Example 1:
Hi Priya, the new booking page went live on Tuesday.
Online bookings are up on last week. One question:
can we add the Saturday slots next?

Example 2:
Hi Tom, the stock report now runs every morning at 8.
Your team no longer exports it by hand. One question:
should we email it to the store managers too?

New task:
Write an update to Dr Anil Shah at Lakeside Clinic.
Facts: patient reminder texts started on Monday;
missed appointments are down this week.
Question: can we add reminders for follow-up visits?
Match the length, tone and structure of the examples,
not their content.
```

The result opens with the result, uses three short sentences and ends with one question, just like the examples, and contains only Lakeside Clinic's facts. Imran did not write a single adjective about tone.

## Try it

1. Find or write two short messages in a style you like (made-up details only).
2. Label them Example 1 and Example 2, then add a New task with fresh made-up facts.
3. Add: "Match the length, tone and structure, not the content."
4. Run it, then run the same task with adjectives only. Compare the two.

## Common mistakes

- Describing a style with adjectives instead of showing an example.
- Forgetting to say "not the content", so details leak from the example.
- Mixing examples and the new task without labels.
- Using an example you would not actually send.
- Asking for "a table" without naming the columns.

## Key terms

- **Example**: a sample of the output you want, used to show style and structure.
- **Template**: a fixed structure with placeholders, filled in fresh each time.
- **Placeholder**: a marker such as [first name] that shows what goes in a gap.
- **Named format**: a precise statement of the shape of the output, such as a table with named columns or a word limit.
