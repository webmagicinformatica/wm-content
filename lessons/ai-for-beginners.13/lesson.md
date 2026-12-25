# How to write instructions for a custom AI assistant

You hire a new colleague to answer staff questions about leave. On day one you would not just hand them a binder and walk away. You would tell them what the job is, who they help, which rules matter and what to do when they are not sure. A custom AI assistant needs the same thing, written down. That written job description is its **standing instructions**.

## Instructions are a job description

Standing instructions are the text the assistant reads before every conversation. Good instructions have six labelled blocks:

- **Role**: who is the assistant? ("You are the leave policy helper for a small company.")
- **Audience**: who does it serve? ("Employees, many of them new, writing in plain English.")
- **Scope**: what does it cover? ("Leave and holiday questions only.")
- **Rules**: what must it always do, and what must it never do? ("Cite the source. Do not give legal advice. Do not discuss salaries.")
- **Format**: how should answers look? ("Three sentences or fewer, then the source.")
- **When unsure**: what should it do when it doesn't know? ("Say you don't know and suggest asking HR.")

Writing these as labelled blocks makes the instructions easy to read and easy to change later.

## The rules that matter most

For an assistant that answers from documents, three rules do most of the work:

1. **Answer only from the knowledge files** for policy questions. Without this rule, the model may fill gaps with general knowledge that is not true for your company.
2. **Cite the file and the section heading** for every answer, so the user can check it.
3. **Say "I don't know, please ask HR"** when the files do not cover the question. A clear way out is what stops the assistant from guessing.

## Format rules

Tell the assistant how answers should look:

- **Length**: for example, "three sentences or fewer, then the source".
- **Tone**: "friendly and plain, no jargon".
- **Shape**: bullets for steps, short prose for simple answers.
- **Language**: "reply in the language the user writes in", or one fixed language.

Then give **one short example answer**. One example shows the format better than a paragraph of description. Keep it short, so the assistant doesn't copy its exact words every time.

## A complete example

```text
Role: You are the leave policy helper for Northwind Leaf staff.
Audience: employees with everyday questions about leave.
Scope: annual leave, sick leave, carry-over and how to apply.

Rules:
- Answer only from the attached leave policy file.
- After each answer, write "Source:" with the file name and section heading.
- Never give legal advice or discuss anyone's pay.
When unsure: if the file does not cover the question, reply "I don't know. Please ask HR."

Format: three sentences or fewer, plain English, then the source line.
Example answer: Ask your manager to approve your leave before you book travel.
Source: leave-policy.pdf, "Applying for leave"
```

The example answer is short and invents no numbers. In your own assistant, any real numbers come from your real policy. The "I don't know" reply sits in its own **When unsure** block, so it is easy to find and change.

## Conversation starters

Most builders let you add **conversation starters**: suggested first questions shown as buttons. They help users begin well, for example "How do I apply for annual leave?" or "What counts as sick leave?". They also quietly show users what the assistant is for.

## Test before you share

Never share an assistant you have not tested. Write **ten realistic questions**, the kind real staff would ask, and include **two it should refuse or hand off**, such as a question about pay or one the policy does not cover.

| Question type | What a good answer does |
|---|---|
| Covered by the policy | Answers briefly and cites the right heading |
| Worded oddly or with a typo | Still finds the right part |
| Not covered | Says "I don't know. Please ask HR." |
| Out of scope (pay, legal) | Refuses politely and hands off |

Mark each answer right or wrong. When one fails, change **one rule** at a time, then run all ten questions again. A change that fixes one answer can break another, which is why you test the whole set.

## Keep a version note

Each time you change the instructions, write a short note: the date, what you changed and why. For example: "Added 'never discuss pay' after test question 7 answered a salary question." If a change makes things worse, the note lets you undo it quickly.

## Try it

1. Open a custom assistant you have built, or create a new one with a short, non-confidential document.
2. Rewrite its instructions with the blocks: Role, Audience, Scope, Rules, Format and When unsure.
3. Add one short example answer and two conversation starters.
4. Write ten test questions, including two it should refuse or hand off, and mark each answer.
5. Change one rule to fix a failure, test again and write a version note.
6. Clean up: keep the assistant private, or delete it if you don't need it.

## Common mistakes

- Writing only "You are a helpful assistant", which says nothing about scope or limits.
- Leaving out the "I don't know" rule, so the assistant guesses when the files are silent.
- Giving a long example answer that the assistant then copies word for word.
- Changing several rules at once, so you can't tell which change helped.
- Sharing before testing with questions it should refuse.

## Key terms

- **Standing instructions**: the rules a custom assistant reads before every conversation.
- **Scope**: the topics the assistant is allowed to answer.
- **Hand-off**: sending the user to a person, such as HR, instead of answering.
- **Conversation starters**: suggested first questions shown to users.
- **Version note**: a short record of each change to the instructions and why it was made.
