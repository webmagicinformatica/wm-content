# Lab: Rewrite a lazy prompt with the briefing card

**Goal.** See for yourself how much the briefing card changes an answer. You will run a one-line "lazy" prompt on a set of made-up team notes, ask the AI what it is missing, rewrite the prompt with the six parts of the briefing card (role, context, task, audience, format, limits), and compare the two answers side by side.

**Where and cost.** Any AI assistant in your web browser: ChatGPT, Claude, Gemini or Microsoft Copilot. A free account is enough. If your company has approved one of these for work, use that one. About 15 minutes. Nothing to pay.

**Before you start.**

- Sign in to your assistant in a browser tab.
- Open a blank document or notes app next to it. You will paste both answers there to compare them, and the next two labs add to the same notes.
- Everything below is made up: the company, the people and the numbers. Practise only with made-up material like this, and never paste real customer, employee or company data into a tool your company has not approved.

## 1. Copy the practice material

These are the rough notes a team lead wrote after a weekly meeting. Copy the whole block; you will paste it in the next step.

```text
Weekly notes - Customer Onboarding team, Indigo Leaf Retail
Written by Sneha Kulkarni (team lead)

- New client sign-ups this week: 14 (last week 11)
- Average time to finish onboarding: 6 days, target is 5
- Bluefin Logistics onboarding stuck - waiting on their IT team for
  single sign-on details. Vikram chasing.
- New welcome-call script trialled by Aisha on 5 calls, clients liked
  it, want to roll out to everyone
- Help article on bulk import still out of date - nobody owns it
- Hiring: one onboarding specialist role open, interviews next week
- Risk: the billing system upgrade may slow account setup, date not
  confirmed by IT
- Ask: need a decision from Daniel on whether to roll out the new
  script to the whole team
```

## 2. Run the lazy prompt and save the answer

1. Start a new chat. Look for "New chat" or a pencil icon near the top or side of the page.
2. Paste this one-line prompt, then paste the notes from step 1 straight after it, and send:

```text
Write a weekly update from these notes.
```

3. Copy the whole answer into your notes document under the heading **Lazy answer**.

You will probably get something tidy but generic: a greeting, every bullet rewritten as a sentence, no clear reader in mind, and perhaps an invented date for the billing upgrade or a confident line such as "the team is on track" that the notes never say.

## 3. Ask the AI what it would need to know

Stay in the same chat and send:

```text
Before you rewrite that, what would you need to know to write a really
useful weekly update for my situation? List your questions, most
important first. Don't rewrite the update yet.
```

Copy its list into your notes under **Gaps**. Look for questions like these, and tick each one the AI raised:

- Who will read it, and what do they already know?
- What is the update for: information only, or a decision?
- How long should it be, and in what layout?
- What tone fits your workplace?
- What should happen when a detail (such as a date) is missing?

This is the new-colleague test in action. A capable new colleague would ask the same questions before writing anything.

## 4. Rewrite the prompt with the briefing card

Fill each gap from the notes and from what you know about the reader. Here is a full brief you can use as it is, or adjust:

```text
Role: You are an experienced operations team lead who writes short,
clear updates for senior managers.

Context: I lead the Customer Onboarding team at Indigo Leaf Retail.
Below are my rough notes from this week's team meeting. My manager
reads about ten updates every Friday, so short and scannable matters.

Task: Turn my notes into this week's update.

Audience: Daniel Okafor, Head of Customer Operations. He knows the
team and the clients by name but was not at the meeting. He needs to
see quickly what changed, what is at risk and what he must decide.

Format:
- A one-line summary at the top.
- Three short sections with these headings: Progress, Risks and
  blockers, Decision needed.
- Bullet points, no more than 150 words in total.
- Plain, friendly and direct. No greeting and no sign-off.

Limits:
- Use only the facts in my notes. Do not add numbers, dates, names or
  reasons that are not there.
- Where a detail is missing or unclear, write [CHECK] instead of
  guessing.
- Put the decision request in its own section so it is not missed.

Notes:
[paste the notes from step 1 here]
```

Notice that the brief does not use magic phrases or capital letters. It gives the details only you know, and most of the change comes from the **Context** and **Audience** parts.

## 5. Run the full brief in a new chat

1. Start a **new** chat, so the lazy answer does not influence the new one.
2. Paste the full brief with the notes in place of the placeholder, and send.
3. Copy the answer into your notes under **Briefed answer**, next to or below the lazy answer.

A good briefed answer looks roughly like this (yours will be worded differently):

```text
Summary: Sign-ups rose to 14; one decision needed on the new
welcome-call script.

Progress
- 14 new client sign-ups (11 last week).
- New welcome-call script trialled by Aisha on 5 calls; clients liked it.
- One onboarding specialist role open; interviews next week.

Risks and blockers
- Average onboarding time is 6 days against a 5-day target.
- Bluefin Logistics waiting on their IT team for single sign-on
  details; Vikram is following up.
- Billing system upgrade may slow account setup; date [CHECK] with IT.
- Bulk-import help article is out of date; owner [CHECK].

Decision needed
- Should we roll out the new welcome-call script to the whole team?
```

## 6. Compare the two answers

Score each answer against this checklist in your notes. Give one point for each "yes".

| Check | Lazy | Briefed |
|---|---|---|
| Written for a named reader (Daniel) and what he needs |  |  |
| Uses the format you asked for: summary line, three headings, bullets |  |  |
| Stays within the length limit |  |  |
| Decision request is easy to spot |  |  |
| Marks missing details with [CHECK] instead of inventing them |  |  |
| Contains no facts that are not in the notes |  |  |

If the briefed answer still misses a point, don't start again. Tell the AI exactly what to fix, for example: "Keep everything else the same, but remove the date you gave for the billing upgrade and write [CHECK] instead."

## Check your work

- [ ] Your notes have the **Lazy answer** and the **Briefed answer** side by side.
- [ ] The briefed answer is written for the right audience: Daniel, a senior manager who was not at the meeting.
- [ ] It uses the format you requested (summary line, three headings, bullets, about 150 words or fewer).
- [ ] It marks missing information, such as the billing upgrade date, with [CHECK] instead of inventing it.
- [ ] Your **Gaps** list shows which questions the AI asked before the rewrite.

## Clean up

Nothing to clean up. Keep the chat and your notes: the next lab builds on them.
