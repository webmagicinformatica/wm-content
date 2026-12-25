# Projects, custom assistants and agents: standing briefs for repeated tasks

Every Friday you write the same kind of update for the same client. Every Friday you paste the same background, the same two example updates and the same format instructions, then fix the same small mistakes. Custom instructions tell the assistant about you. A project or a custom assistant goes one step further: it holds the full brief for one task you repeat, so you set it up once and reuse it every week.

## Projects

A **project** is a workspace inside your assistant that keeps the chats, files and standing instructions for one piece of work together. ChatGPT and Claude both offer projects, and other assistants have similar workspaces. Inside a project you can usually:

- write instructions that apply to every chat in the project
- add files the assistant can refer to, such as examples, templates or background documents
- keep all the chats about that work in one place

Use a project for an ongoing piece of work: a client account, a recurring report, a training programme.

## Custom assistants

A **custom assistant** is a saved assistant with a fixed brief for one repeated task. You give it a name, instructions and sometimes files, then open it whenever you need that task done. The main products each have a version:

- **GPTs** in ChatGPT
- **Gems** in Gemini
- **agents** in Microsoft 365 Copilot

Claude uses projects for the same purpose. Some of these tools can also connect to other apps or take actions, which is why the word "agent" appears. The names, the features and which plans include them change often, so check the current help pages for the tool you use.

## What goes into a standing brief

A **standing brief** is the set of instructions a project or custom assistant follows every time. It is the briefing card, written once for the task, plus the parts that make output consistent:

```text
Role: You help me write weekly client updates for Riverbend Retail.
Context: We run their delivery tracking project. The reader is
their operations director, who wants progress, risks and decisions.

Task: From my rough notes, write the weekly update.
Format: Subject line; three headings (Progress, Risks, Decisions needed);
no more than 200 words.

Limits: Use only my notes. Write [CHECK] for any missing date or figure.
Never promise dates or features that are not in my notes.
Examples: See the two example updates in the project files.
Before you finish: list every date and figure you used.
```

The last line builds the check-before-you-send step into the brief, so you get a list to verify every time.

## Test before you rely on it

A standing brief is only as good as its worst week. Before you rely on it, test it on three realistic cases, using made-up or approved material:

| Case | What it tests | Pass? |
|---|---|---|
| A normal week | Format, length and tone | Yes |
| A week with a missing date | Does it write [CHECK] instead of guessing? | No: it guessed |
| A week with bad news | Does it stay calm and promise nothing new? | Yes |

When a case fails, **fix the brief, not the answer**. If you correct the output by hand, the same mistake comes back next week. If you add a clearer limit to the brief ("If a date is missing, write [CHECK]; never estimate one"), it is fixed for every week after. Then run all three cases again.

## Sharing with your team

A tested project or custom assistant is useful to colleagues who do the same task. Share it only through your company's approved workspace, not from a personal account. Before sharing, check the files: remove anything confidential that others should not see. Remember that anyone who uses it may be able to see its instructions and files.

## Keep a version note

Keep a short note at the top of the brief, or in a separate document: the date, what you changed and why. "Added [CHECK] rule for missing dates after a test case failed." When output changes unexpectedly, the note shows what changed, and it helps colleagues trust the tool.

## Worked example

Leena Thomas manages the Riverbend Retail account at Kestrel Supply Co. Both companies are made up. She creates a project called "Weekly client update", adds the standing brief above and two past updates as examples, and tests three cases. The missing-date case fails: the assistant estimates a date. She adds a clearer limit, re-runs all three cases, and they pass. She writes a version note and shares the project with her colleague through the company workspace. Her Friday update now takes ten minutes instead of forty.

## Try it

1. Pick one task you do every week.
2. Create a project or custom assistant and write a standing brief: briefing card, one example, format, limits and a check step.
3. Test it on three made-up cases, including one with missing information.
4. Fix the brief for any failure, run all three again and add a version note.

## Common mistakes

- Fixing each answer by hand instead of fixing the brief.
- Relying on a brief that was never tested on a difficult case.
- Sharing a project that contains confidential files.
- Changing the brief without noting what changed.

## Key terms

- **Project**: a workspace that keeps chats, files and standing instructions for one piece of work.
- **Custom assistant**: a saved assistant with a fixed brief for one task, such as a GPT, a Gem or an agent.
- **Standing brief**: the instructions a project or custom assistant follows every time.
- **Version note**: a record of what changed in a brief, when and why.
