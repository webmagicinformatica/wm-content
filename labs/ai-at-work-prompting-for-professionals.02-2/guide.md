# Lab: Write variance commentary and check every number

**Goal.** Use AI to draft variance commentary (a short explanation of where spending differed from the budget) for a manager who is not a finance specialist, then recalculate every number yourself and end with a version that uses only checked figures and turns guessed reasons into questions.

**Where and cost.** Any AI assistant in your web browser: ChatGPT, Claude, Gemini or Microsoft Copilot. A free account is enough; at work, use the one your company has approved. A spreadsheet (Excel, Google Sheets or similar) or a calculator. About 20 minutes. Nothing to pay.

**Before you start.**

- Continue in your notes document from the meeting-notes lab and add a heading: **Variance commentary**.
- The table below is made up. Unreleased financial results, payroll and customer financial data stay out of any tool your company has not approved.
- Two terms: **budget** is the amount planned; **actual** is the amount really spent. **Variance** is actual minus budget.

## The practice material: a budget-versus-actual table

```text
Indigo Leaf Retail - Marketing department
Spending for July to September (amounts in INR thousands)

Line                        Budget   Actual
Digital advertising          1,200    1,380
Events and trade shows         800      520
Content and design agency      450      495
Software subscriptions         300      312
Travel                         250      190
Total                        3,000    2,897

What the department head, Priya Nair, has confirmed:
- The September trade show in Pune was cancelled by the organiser.
- An extra online campaign ran in August for the new product range.
Nothing else has been confirmed.
```

## 1. Paste the table and explain the columns

1. Start a new chat.
2. Paste the table first, then this explanation:

```text
[paste the table here]

How to read the table:
- Each row is a type of marketing spending.
- Budget is the planned amount for July to September.
- Actual is the amount spent.
- Amounts are in INR thousands, so 1,200 means INR 1,200,000.
- Variance = Actual minus Budget. For spending, a positive variance
  means we spent more than planned (overspend); a negative variance
  means we spent less (underspend).
- Only the two facts under "What the department head has confirmed"
  are known reasons.
```

## 2. Ask for commentary with the working shown

In the same chat, send:

```text
Write variance commentary for Daniel Okafor, Head of Customer Operations,
who is not a finance specialist.

For each line and for the total:
- Show the calculation: Actual minus Budget, and the variance as a
  percentage of Budget, rounded to one decimal place.
- Say in one plain sentence what moved and by how much.
- Give the reason only if it is one of the confirmed facts.

Then add a short overall summary of no more than three sentences.
Mark which figures you calculated and which you copied from the table.
```

Copy the answer into your notes under **First commentary**.

## 3. Recalculate every variance yourself

AI assistants can misread a table or slip on arithmetic, and the result still looks confident. Check every number.

**Option A: a spreadsheet.** Type the table into columns A to C (Line, Budget, Actual): put the headings in row 1 and the five lines in rows 2 to 6, with Total in row 7. Then:

- In D2, type `=C2-B2` for the variance, and copy it down.
- In E2, type `=(C2-B2)/B2` for the percentage, format it as a percentage with one decimal place, and copy it down.
- In the Total row (row 7), check that `=SUM(B2:B6)` gives 3,000 and `=SUM(C2:C6)` gives 2,897.

**Option B: a calculator or paper.** Work out Actual minus Budget for each line, then divide the variance by the budget.

You should get these results. Use them as your answer key:

| Line | Budget | Actual | Variance | Variance % |
|---|---|---|---|---|
| Digital advertising | 1,200 | 1,380 | +180 | +15.0% |
| Events and trade shows | 800 | 520 | -280 | -35.0% |
| Content and design agency | 450 | 495 | +45 | +10.0% |
| Software subscriptions | 300 | 312 | +12 | +4.0% |
| Travel | 250 | 190 | -60 | -24.0% |
| **Total** | **3,000** | **2,897** | **-103** | **-3.4%** |

As a last check, the five line variances add up to the total: 180 - 280 + 45 + 12 - 60 = -103.

Now compare the AI's commentary with your numbers and mark each line **OK** or **Wrong**. Look out for:

- A sign error, such as calling travel an overspend.
- A percentage worked out against the actual instead of the budget (for example, 180 divided by 1,380 gives 13.0%, not 15.0%).
- A total that does not match the lines.
- A reason stated as fact that was never confirmed, such as "agency rates went up" or "travel was cut to save money".

## 4. Ask for a corrected version with questions instead of guesses

Send your checked numbers and set the rules:

```text
Here are the checked variances. Use only these numbers:
Digital advertising +180 (+15.0%); Events and trade shows -280
(-35.0%); Content and design agency +45 (+10.0%); Software
subscriptions +12 (+4.0%); Travel -60 (-24.0%); Total -103 (-3.4%).

Rewrite the commentary for Daniel Okafor in plain language, one or two
sentences per line, plus a three-sentence summary. Use only the two
confirmed reasons as facts. For every other line, do not state a
reason; instead, add it to a final list headed "Questions to confirm
with Priya Nair". Do not use finance jargon without explaining it.
```

Copy the result into your notes under **Final commentary**. A good result looks something like this:

```text
Summary: Marketing spent INR 2,897,000 against a budget of
INR 3,000,000, which is INR 103,000 (3.4%) under budget. The biggest
moves were more spending on digital advertising and less on events.
Travel was INR 60,000 (24.0%) under budget and the agency
INR 45,000 (10.0%) over; software was close to plan.

Digital advertising: INR 180,000 over budget (15.0%). An extra online
campaign ran in August for the new product range.
Events and trade shows: INR 280,000 under budget (35.0%), because the
September trade show in Pune was cancelled by the organiser.
...

Questions to confirm with Priya Nair
- Did the August campaign account for all of the digital advertising
  overspend, or did other costs also rise?
- Will any refund or new cost from the cancelled Pune show arrive
  next quarter?
- Why was content and design agency spending INR 45,000 over budget?
- Why was travel INR 60,000 under budget?
```

Read it once more as Daniel would. Every number should match your answer key, and no sentence should guess at a reason nobody confirmed.

## Check your work

- [ ] Every variance and percentage in the final commentary matches your own calculation.
- [ ] Only the two confirmed facts appear as reasons; every other reason appears as a question to confirm.
- [ ] The language suits a non-finance reader: plain sentences, amounts written clearly, and any finance term explained.
- [ ] Your notes show which numbers the AI got wrong in the first version, or "all checked, no errors found".

## Clean up

Nothing to clean up. Keep the chat and your notes: the next lab builds on them. If you made a practice spreadsheet, you can keep or delete it.
