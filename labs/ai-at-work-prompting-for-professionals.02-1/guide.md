# Lab: Turn messy meeting notes into actions and an update

**Goal.** Turn a page of rough meeting notes into two things a manager needs every week: a decision and action list with an owner and a due date for every action, and a short status update for a senior leader. Then check both against the notes so nothing is invented.

**Where and cost.** Any AI assistant in your web browser: ChatGPT, Claude, Gemini or Microsoft Copilot. A free account is enough; at work, use the one your company has approved. About 15 minutes. Nothing to pay.

**Before you start.**

- Open your notes document and add a heading: **Meeting actions**. The next two labs add to the same notes.
- The meeting, company and people below are made up. Real meeting notes often contain names, performance remarks or personal details; keep those out of any tool your company has not approved.

## The practice material: meeting notes

These notes are deliberately messy, the way real notes often are. Copy the whole block.

```text
Loyalty programme planning - 12 Nov
Indigo Leaf Retail
There: Anjali Desai (chair), Rahul Menon (IT), Priya Nair (Marketing),
Sanjay Gupta (Finance), Meera Pillai (Store Operations)

- launch date: Priya wanted 1 Dec for the holiday season. Rahul said
  the app update can't be ready by then. After some back and forth,
  agreed: launch 15 Jan.
- points rule agreed - 1 point per INR 100 spent. Priya to put this
  in the customer FAQ.
- Rahul: test version of the app update to the team by 20 Dec
- Sanjay will send the cost estimate for the points (what we owe
  customers in unused points) by 28 Nov
- store staff need training before launch. someone from ops to plan
  it. Meera said her team is stretched in Dec
- customer announcement email - Priya drafting, no date yet
- terms and conditions need legal review. Anjali to ask legal
- talked about partner offers with Lotus Home Store - parked for now,
  not deciding this quarter
- next meeting 26 Nov
```

## 1. Ask for a decision and action list

1. Start a new chat.
2. Paste the notes first, then the request after them:

```text
[paste the meeting notes here]

Using only the notes above, create:

1. A list of the decisions made in the meeting, one line each.
2. An action table with these columns: Owner, Task, Due date.

Rules:
- Include only actions the notes actually mention.
- If the owner or the due date is not clear from the notes, write
  [CHECK] in that cell. Do not guess a name or a date.
- Do not list topics that were parked or not decided as actions or
  decisions; put them under a separate heading "Parked".
```

3. Copy the answer into your notes.

## 2. Ask for a status update for a senior leader

In the same chat, send:

```text
Now write a status update from the same notes for Farah Khan, Chief
Operating Officer. She was not at the meeting and wants to know only
what was decided, what could put the launch at risk and what happens
next.

Format:
- A subject line.
- Up to three bullets under "Decided", up to three bullets under
  "Risks", one line "Parked" and one line "Next meeting".
- No more than 100 words in total.
- Use only facts from the notes. Write [CHECK] for anything unclear.
```

Copy the update into your notes under **Update for Farah**.

## 3. Check every owner, date and decision against the notes

This is the step that matters. Go through the AI's table line by line with the notes beside it. Compare it with this answer key:

**Decisions**

- Launch on 15 January (not 1 December).
- Points rule: 1 point per INR 100 spent.

**Actions**

| Owner | Task | Due date |
|---|---|---|
| Priya Nair | Add the points rule to the customer FAQ | [CHECK] |
| Rahul Menon | Send a test version of the app update to the team | 20 Dec |
| Sanjay Gupta | Send the cost estimate for unused points | 28 Nov |
| [CHECK] (someone from Store Operations) | Plan store staff training before launch | [CHECK] (before 15 Jan) |
| Priya Nair | Draft the customer announcement email | [CHECK] |
| Anjali Desai | Ask legal to review the terms and conditions | [CHECK] |

**Parked**

- Partner offers with Lotus Home Store: not deciding this quarter.

Now look for the usual mistakes and correct each one you find:

- **An invented owner.** The training action often gets assigned to Meera. The notes only say "someone from ops", and Meera said her team is stretched. That cell must be [CHECK].
- **An invented date.** For example, a due date for the announcement email or the legal review. The notes give none.
- **The wrong launch date.** 1 December was proposed and rejected. Only 15 January was agreed.
- **A parked topic listed as an action**, such as "Anjali to contact Lotus Home Store".
- **A missing action.** Count them: there are six.

Fix mistakes by telling the AI exactly what is wrong, for example:

```text
Corrections: the training action has no named owner in the notes,
so the Owner cell must be [CHECK], not Meera. The announcement email
has no due date, so write [CHECK]. Keep everything else the same and
show the corrected table and update.
```

Then check the update for Farah the same way:

- Does it say 15 January, and only 15 January?
- Is each risk actually in the notes (the app update timing, store training with no owner while Operations is stretched in December, the legal review)?
- Does it stay within 100 words and use the headings you asked for?
- Does it avoid confident filler such as "the team is fully aligned" or "launch is on track"?

## 4. Save the corrected list and update

Copy the corrected decisions, action table, parked items and update into your notes under **Meeting actions**. A good update looks something like this:

```text
Subject: Loyalty programme - launch agreed for 15 January

Decided
- Launch on 15 January.
- Customers earn 1 point per INR 100 spent.

Risks
- App update test version due 20 Dec; any slip affects launch.
- Store staff training has no owner yet [CHECK]; Operations is
  stretched in December.
- Terms and conditions still need legal review.

Parked: partner offers with Lotus Home Store; no decision this
quarter.

Next meeting: 26 Nov.
```

Notice what the AI helped with: structure, wording and spotting gaps. Who owns the training is still a decision for the people in the meeting.

## Check your work

- [ ] Every action in your table has an owner and a due date, or [CHECK] where the notes are unclear.
- [ ] Nothing in the table is missing from the notes or contradicts them: six actions, two decisions, one parked item.
- [ ] The update for Farah uses the format you asked for (subject line, the three headings) and is no more than 100 words.
- [ ] You corrected at least one AI mistake, or noted "checked, no errors found".

## Clean up

Nothing to clean up. Keep the chat and your notes: the next lab builds on them.
