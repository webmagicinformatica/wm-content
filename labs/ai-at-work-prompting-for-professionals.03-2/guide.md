# Lab: Build your personal prompt kit

**Goal.** Pull everything from the earlier labs into one document you will actually use: your custom instructions, at least four tested prompt templates, a never-paste list and a check-before-you-send list, with a date to review it. This is the kit you keep after the practice is over.

**Where and cost.** A document or notes app you use every day (for example Word, Google Docs, OneNote, Notion or Apple Notes), plus any AI assistant in your web browser: ChatGPT, Claude, Gemini or Microsoft Copilot. A free account is enough; at work, use the one your company has approved, and store the kit somewhere your company allows. About 25 minutes. Nothing to pay.

**Before you start.**

- Have your notes from the earlier labs open, especially the **Template: delayed replacement** from the customer reply lab and the custom instructions and project from the last lab.
- Test only with made-up details, as before.

## 1. Copy the prompt-kit template

Create a new document called `My prompt kit` and paste this template into it:

```text
MY PROMPT KIT
Owner: [your name]   Role: [your role]   Last reviewed: [date]

1. CUSTOM INSTRUCTIONS
[paste the instructions saved in your assistant]

2. TEMPLATES
---
Name: [short name]
Use it when: [the situation, in one line]
Prompt:
[the prompt, with [SQUARE BRACKET] placeholders]
Example of good output:
[a short example from a test run]
Check step:
[what to check before you use the output]
Version: [number, date and what changed]
---
(repeat for each template)

3. NEVER-PASTE LIST
[items]

4. CHECK BEFORE YOU SEND
[items]

5. REVIEW
Next review date: [date]
```

Store it where you work, so you reach for it out of habit. Some assistants also let you save prompts or keep them in a project; that is fine too, as long as the master copy lives in your document.

## 2. Add your custom instructions and the support template

1. Under **1. Custom instructions**, paste the instructions you saved in the last lab.
2. Under **2. Templates**, add the support template from the customer reply lab, filled in like this:

```text
Name: Delayed replacement reply
Use it when: a customer's replacement or order is late and they are
upset.
Prompt:
Draft a reply to [CUSTOMER NAME] about order [ORDER NUMBER].
We promised [ORIGINAL PROMISE] and did not keep it.
Confirmed facts only: [REASON FOR DELAY], dispatched on
[DISPATCH DATE], tracking number [TRACKING NUMBER], approved remedy
[APPROVED REMEDY].
Structure: acknowledge the problem and the broken promise; explain
what is confirmed; say what happens next. Calm, warm, plain words,
under 170 words, with a subject line. Promise nothing that is not in
the confirmed facts. Sign as [AGENT NAME].
Example of good output: [paste the final reply from the lab]
Check step: compare every sentence with the confirmed facts; no new
dates, discounts or refund timings; read it as the customer.
Version: 1, [date], from the customer reply lab.
```

## 3. Add three templates for tasks you do every week

Start with four templates; a mature kit usually has five to ten. Pick the three tasks you repeat most. If you are not sure, start with these, which come from the earlier labs, and adjust them to your role:

```text
Name: Meeting notes to actions
Use it when: after any meeting with actions to follow up.
Prompt:
[MEETING NOTES]
Using only the notes above, list the decisions, then an action table
with columns Owner, Task, Due date. Write [CHECK] where an owner or
date is unclear. Put parked topics under "Parked".
Check step: every owner and date matches the notes; nothing parked
appears as an action.
```

```text
Name: Weekly update for [READER]
Use it when: Friday status updates.
Prompt:
Role: an experienced [YOUR ROLE] who writes short updates.
Context: [ONE OR TWO LINES ON THE TEAM OR PROJECT]
Task: turn my notes into this week's update.
Audience: [READER], who [WHAT THEY KNOW AND NEED].
Format: one-line summary, then Progress, Risks, Decision needed;
bullets, under [NUMBER] words.
Limits: only facts from my notes; [CHECK] for anything missing.
Notes: [NOTES]
Check step: names, numbers and dates match the notes; the decision is
easy to spot.
```

```text
Name: Summary for a senior reader
Use it when: a report or document needs a one-paragraph summary.
Prompt:
[DOCUMENT]
Using only the document above, write one paragraph of no more than
[NUMBER] words for [READER], covering [WHAT THEY CARE ABOUT]. Then
list each claim with the line it comes from.
Check step: check each claim against the source; recalculate any
calculated figure.
```

If you already set up a project or custom assistant for a weekly task, its standing brief counts as a template: copy it in and note where it lives.

## 4. Test each new template once and record good output

For each of the three new templates:

1. Start a new chat in your assistant.
2. Fill the placeholders with made-up details, for example notes about a made-up team at Indigo Leaf Retail, or reuse the practice material from the earlier labs.
3. Run it and read the output against the template's check step.
4. If it misses, change the template's wording (not just the one answer) and run it again.
5. Paste a short example of good output under **Example of good output**, and write a version line, such as "Version 2, [date]: added word limit."

A template is ready when it gives a usable result on the first run with new details.

## 5. Add your never-paste list

Under **3. Never-paste list**, write the items your work must never put into an AI tool unless the tool and the use are approved by your company. Start from this and add anything specific to your job:

```text
Never paste, unless the tool and the use are approved:
- Passwords, keys and access codes
- Customer personal data: names, contact details, order histories
- Employee personal data: CVs, appraisals, health, pay
- Unreleased financial results and payroll
- Contracts and confidential plans
Before pasting anything else: replace names, numbers and identifying
details with placeholders such as [CUSTOMER NAME].
When unsure: ask my manager, IT or the policy owner.
```

## 6. Add your check-before-you-send list and a review date

Under **4. Check before you send**, add this fuller version of the check-before-you-send list from the fact-check lab:

```text
- Names, numbers, dates, quotes and links match the source
- Key numbers recalculated by me
- Claims tagged "from my material" or "assumed"; assumed ones checked
  or removed
- No invented statistics, references or promises nobody approved
- Asked the AI to argue against its own draft
- Tone, audience and anything sensitive checked
- I would sign it: I am responsible for what I send
```

Under **5. Review**, set a date one or two months from today. Then put a reminder in your calendar, for example "Review my prompt kit", repeating every month or two. At each review, retest your templates, remove ones you no longer use, and update anything that has changed in your assistant's features or in your tasks.

## Check your work

- [ ] Your kit has your custom instructions.
- [ ] It has at least four tested templates (the support template plus three others), each with placeholders, an example of good output and a check step.
- [ ] It has a never-paste list and a check-before-you-send list.
- [ ] It has a next review date, and a calendar reminder is set.

## Clean up

Nothing to clean up. Keep your kit and review it every month or two.
