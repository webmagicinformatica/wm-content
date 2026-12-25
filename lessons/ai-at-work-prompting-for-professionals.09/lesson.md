# AI for managers and team leads: notes, updates and tough messages

It is Friday afternoon. You have two pages of rough notes from Tuesday's planning meeting, a weekly update due to your manager, a one-to-one on Monday with a team member whose work has slipped, and an announcement about a process change that nobody will enjoy. Most of this is writing and structure, which is where an AI assistant helps a manager most. The judgement in each piece is still yours.

## Meeting notes to decisions and actions

Meeting notes are usually half sentences, initials and arrows. Ask the assistant to turn them into two things: the decisions that were made, and an action table with an owner and a due date for every task.

```text
Below are my notes from a project meeting, between the lines of dashes.
----
[paste your notes here]
----
Using only these notes, list:
1. Decisions made, one line each.
2. Actions as a table: Owner | Action | Due date.
If an owner or a date is not clear in the notes, write [CHECK] instead of guessing.
Do not add actions that are not in the notes.
```

The `[CHECK]` instruction matters. Without it, the assistant may fill a gap with a likely name or a plausible date, and a made-up deadline in an action list causes real confusion. When the table comes back, compare every owner, date and decision with your notes before you send it.

## One update, three readers

A weekly status update is not one document. Your team wants detail and who is doing what. Your manager wants progress, risks and what you need from them. A senior leader wants three lines: on track or not, the main risk, and any decision needed.

Write the facts once, then ask for versions:

- **For the team:** "Write this as a friendly update with each person's tasks for next week."
- **For my manager:** "Write this in a short paragraph: progress, risks and the help I need."
- **For a senior leader:** "Write three bullets: status, biggest risk, decision needed."

Because every version comes from the same facts, they stay consistent. Still check that no version has gained a fact the others do not have.

## Preparing a one-to-one

Before a difficult one-to-one, describe the situation in general terms and ask for help with the structure: how to open, which questions to ask and how to agree next steps.

> "I lead a team of six. An experienced team member has missed several deadlines this month after a strong year. I don't know the reason. Suggest a calm way to open the conversation, five open questions, and a way to agree a plan without it sounding like a warning."

Notice what is missing: no name, no appraisal ratings, no health details and no guesses about anyone's personal life. You don't need them to get good questions, and they are exactly the kind of personal information that should stay out of an AI tool.

## Decision memos in a fixed format

When you need a decision from someone senior, ask for a memo in a format you set in advance:

| Part | What it contains |
|---|---|
| Decision needed | One sentence, and when it is needed by |
| Options | Two or three, one line each |
| Trade-offs | Cost, time, risk and impact on people, for each option |
| Recommendation | Your choice and the main reason |
| Next steps | What happens if the answer is yes |

Give the assistant your facts and constraints and ask it to fill this structure. A thinking mode helps when the trade-offs are tricky. Then check that the recommendation is the one you actually hold. The assistant should sharpen your reasoning, not replace it.

## Announcements and difficult messages

For a message people will not like, such as a change to shift patterns or a paused project, ask for a set order: **tone first, then facts, then next steps**. Tell the assistant the tone you want ("direct and respectful, no corporate phrases"), the facts that are confirmed, and what happens next. Add a limit: "Do not promise anything that is not in the facts above." Then read the draft as the most worried person on your team would read it.

## Keep people details out

Describe people situations in general terms. Leave out:

- names and anything else that identifies a person
- appraisal ratings, salary and disciplinary records
- health, family and other personal details

If your company has approved a tool for this kind of work, follow its rules. Otherwise, general terms give you everything you need. AI helps with structure and wording; judgement about people stays with you.

## Worked example

Kavya Rao leads a support team at Kestrel Supply Co., a made-up company. Her notes say: "Portal launch, move to 12 Mar? R to confirm with vendor. Training, someone from ops. Budget ok per S." She pastes them with the prompt above, and the table comes back:

| Owner | Action | Due date |
|---|---|---|
| R | Confirm the new launch date with the vendor | [CHECK] |
| [CHECK] | Run training for the operations team | [CHECK] |

The decisions list says "Budget approved". Kavya checks her notes: the budget was discussed, not approved. She corrects it to "Budget looks sufficient; S to confirm", fills in the owners she knows, and then asks for a three-line version for her director.

## Try it

1. Write ten rough lines of made-up meeting notes, with initials and a few missing dates.
2. Ask for decisions and an action table, with [CHECK] for unclear owners and dates.
3. Check each row against your notes and correct anything that was invented.
4. Ask for the same update for your team and for a senior leader, and compare the two.

## Common mistakes

- Sending an action list without checking owners and dates against the notes.
- Writing one update and sending it to every audience.
- Pasting names, ratings or health details into a prompt about a person.
- Letting the assistant's recommendation become yours without thinking it through.

## Key terms

- **Action table**: a list of tasks with an owner and a due date for each.
- **[CHECK] marker**: text you ask the AI to write instead of guessing missing information.
- **Decision memo**: a short document that asks for one decision, with options, trade-offs and a recommendation.
- **One-to-one**: a regular private meeting between a manager and one team member.
