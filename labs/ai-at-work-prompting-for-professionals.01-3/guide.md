# Lab: Fact-check a summary against its source

**Goal.** Catch the mistakes an AI summary can slip in before they reach a director. You will ask for a one-paragraph summary of a made-up project report, have the AI tag every claim as "from the report" or "assumed", check each claim yourself, and end with a corrected summary that passes a check-before-you-send list.

**Where and cost.** Any AI assistant in your web browser: ChatGPT, Claude, Gemini or Microsoft Copilot. A free account is enough; at work, use the one your company has approved. About 15 minutes. Nothing to pay.

**Before you start.**

- Keep your notes document from the earlier labs open and add a heading: **Fact-check**.
- Have a calculator or spreadsheet handy for two quick sums.
- The report below is invented. Practise with made-up material, and never paste real reports into a tool your company has not approved.

## The practice material: a project report

```text
PROJECT REPORT - Warehouse scanner rollout
Indigo Leaf Retail | Report date: 31 October
Project lead: Joseph Thomas
For: Sunil Varma, Director of Operations

Scope
Replace the old handheld barcode scanners at four warehouses:
Chennai, Pune, Kolkata and Jaipur.

Progress
- Chennai: complete (went live in September).
- Pune: complete (went live in late October).
- Kolkata: about 60% installed. Expected to finish on 14 November.
- Jaipur: not started. Start depends on a network upgrade at the
  site. No start date has been agreed yet.

Budget
- Approved budget: INR 2,400,000
- Spent to date: INR 1,560,000
- Forecast total at completion: INR 2,520,000
- The forecast is INR 120,000 over budget because Kolkata needed
  extra charging stations.

Early results
- Chennai: picking errors fell from 42 a week to 18 a week, comparing
  the four weeks before go-live with the four weeks after.
- Pune: too early to measure.

People
- 86 of 130 warehouse staff have completed scanner training.

Risks
- The Jaipur network upgrade has no confirmed date.
- 20 extra scanners are needed for Jaipur; supplier lead time is
  6 weeks.

Decision needed
- Approve the INR 120,000 overspend for the Kolkata charging stations.
```

## 1. Ask for a summary for the director

Start a new chat. Paste the report first, then put the request after it:

```text
[paste the report here]

Using only the report above, write a one-paragraph summary (no more
than 100 words) for Sunil Varma, Director of Operations. He wants to
know overall progress, the budget position, the main risk and the
decision he needs to make.
```

Copy the summary into your notes under **First summary**.

## 2. Ask the AI to list and tag every claim

In the same chat, send:

```text
List every name, number, date and claim in your summary as a numbered
table with three columns: Claim, Source (write "from the report",
"calculated" or "assumed"), and Report line (quote the exact line it
came from, or write "none").
```

Copy the table into your notes. "Calculated" matters: a percentage the AI worked out is not in the report, so you must check the sum.

## 3. Check each claim against the report yourself

Do not trust the tags. Go down the table and, for each row, find the line in the report with your own eyes. Mark each row **OK**, **Wrong** or **Invented**.

These are the facts you can check against. Use them as your answer key:

| Fact | Correct value from the report |
|---|---|
| Sites complete | 2 of 4 (Chennai, Pune) |
| Kolkata | about 60% installed, finish expected 14 November |
| Jaipur | not started, no start date agreed |
| Approved budget | INR 2,400,000 |
| Spent to date | INR 1,560,000 |
| Forecast total | INR 2,520,000 |
| Overspend | INR 120,000 (2,520,000 minus 2,400,000) |
| Chennai picking errors | 42 a week down to 18 a week |
| Staff trained | 86 of 130 |
| Decision | approve the INR 120,000 overspend |

Recalculate anything marked "calculated". For example, if the summary says picking errors "fell by more than half", check it: 42 minus 18 is 24, and 24 divided by 42 is about 57%, so that is correct. If it says "fell by 75%", it is wrong.

Watch for these common slips and mark them **Invented**:

- "The project is on track" or "all four sites will be live by year end". The report says neither; Jaipur has no date.
- A start date for Jaipur, or a reason for the network delay.
- "Training is nearly complete". 86 of 130 is about two thirds.
- A cause of the overspend other than the Kolkata charging stations.
- A statement that the Pune results are positive. The report says it is too early.

Write a short **Fixes** list in your notes: each wrong or invented claim and what the report actually says.

## 4. Ask for a corrected summary

Send the AI your fixes and protect the rest:

```text
Some claims in your summary are wrong or not in the report:
[paste your Fixes list]

Rewrite the summary using only facts from the report. Keep it to one
paragraph of no more than 100 words for Sunil Varma. If the report
does not say something, leave it out. Then, below the summary, list
each claim and the report line it comes from.
```

Copy the new summary into your notes under **Corrected summary**. A good one reads something like this:

```text
Two of the four warehouses (Chennai and Pune) now have the new
scanners, Kolkata is about 60% installed and due to finish on
14 November, and Jaipur has not started because its network upgrade
has no agreed date. Spending is INR 1,560,000 so far against a budget
of INR 2,400,000, with a forecast total of INR 2,520,000. Early
results at Chennai show picking errors down from 42 to 18 a week.
86 of 130 staff are trained. Decision needed: approve the
INR 120,000 overspend for extra Kolkata charging stations.
```

## 5. Run the check-before-you-send list

Go through the corrected summary one last time and tick each item in your notes:

- [ ] Every name, number and date matches the report (check them against the answer key).
- [ ] Any calculated figure has been recalculated by you.
- [ ] No confident filler: no invented statistics, targets, dates or promises.
- [ ] Ask the AI: "What might Sunil misread or want to know that this summary leaves out?" Add anything important that is in the report.
- [ ] The tone and length suit a director.
- [ ] You would put your name on it. You are responsible for what you send, whoever drafted it.

## Check your work

- [ ] Every claim in the corrected summary traces to a line in the report.
- [ ] Your **Fixes** list names each assumed or wrong claim from the first summary and its correction (if the first summary had none, write "no errors found" and the claims you checked).
- [ ] The check-before-you-send list is complete.

## Clean up

Nothing to clean up. Keep the chat and your notes: you will use the check-before-you-send list again when you build your prompt kit.
