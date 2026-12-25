# AI for finance and analysts: explain, comment and check

The month-end numbers are in. You need variance commentary for the budget review, a formula that someone in operations asked for, a scenario table for next year's plan, and a paragraph that explains it all to a manager who does not read spreadsheets. An AI assistant can draft each of these quickly. But finance has one rule that matters more here than anywhere else: AI can misread a table or get a calculation wrong, so you recalculate every key number yourself.

## Variance commentary

Variance commentary explains the difference between what was budgeted and what actually happened. Paste a budget-versus-actual table, say what each column means, and ask for commentary:

```text
Below is our budget versus actual for March, in rupees.
Columns: Category, Budget, Actual. Variance = Actual - Budget.
----
[paste the table]
----
For each line, write one sentence: what moved, by how much, and the
percentage of budget. Show the calculation for each line.
Do not state reasons as facts. List possible reasons as questions to confirm.
Mark any figure you calculated (rather than copied) with (calc).
```

Two instructions here protect you. Asking for the calculation means you can see each step. Asking for reasons as questions stops the assistant from inventing an explanation ("travel rose because of a conference") and presenting it as fact.

## Spreadsheet formula help

Describe your columns and the result you want, and ask for the formula with an explanation:

> "Column B is the budget and column C is the actual, starting in row 2. I want column D to show the variance as a percentage of budget, and to stay blank if the budget is zero. Give me a formula for D2 and explain each part."

A typical answer:

```text
=IF(B2=0, "", (C2-B2)/B2)
```

`IF(B2=0, "", ...)` leaves the cell blank when there is no budget, which avoids a divide-by-zero error. `(C2-B2)/B2` is the variance divided by the budget. Format the column as a percentage. Test any formula on two or three rows where you already know the answer before you copy it down.

## Scenario comparisons

For planning, ask for best, expected and worst cases in one table, with the assumptions written out:

| | Worst | Expected | Best |
|---|---|---|---|
| New customers per month | Lower than this year | Same as this year | Higher than this year |
| Price change | None | Small rise | Small rise |
| Key assumption | Two large clients leave | No change in clients | One new large client |

Give the assistant your own assumptions and base figures. If it suggests assumptions, treat them as ideas to discuss, not as forecasts. A thinking mode helps with scenarios that have several moving parts.

## Explaining numbers to non-finance readers

Ask for an explanation aimed at a specific reader: "Explain this month's results to the operations manager in five sentences, without finance terms. Focus on what changed and what she might need to do." Check that the plain version still says what the numbers say. Simplifying should never change the meaning.

## Show the working, then recalculate

Assistants can misread rows in a table, drop a minus sign, mix up columns or simply add up wrongly, and the answer still sounds confident. So:

1. Ask the assistant to show its working step by step.
2. Ask it to say which figures it copied from your table and which it calculated.
3. Recalculate every key number in the spreadsheet yourself: totals, variances, percentages.
4. Only then use the commentary.

This is not a sign the tool is useless. A first draft in two minutes is still a big saving. It just is never the final word on a number.

## Keep sensitive figures out

Unreleased financial results, payroll data and customer financial data stay out of any tool your company has not approved. If you only need help with structure or a formula, use made-up figures with the same shape as the real ones.

## Worked example

Priya Nair is an analyst at Kestrel Supply Co., a made-up company. Her March table (in rupees):

| Category | Budget | Actual |
|---|---|---|
| Travel | 50,000 | 62,000 |
| Marketing | 120,000 | 105,000 |
| Software | 80,000 | 84,000 |

She asks for commentary with calculations. The draft says travel was over budget by 12,000, or 20 percent. She recalculates: 12,000 divided by 50,000 is 24 percent. Marketing (15,000 under, 12.5 percent) and software (4,000 over, 5 percent) are right. She corrects the travel line, keeps the possible reasons as questions for the budget owners, and sends the commentary.

## Try it

1. Make up a three-line budget-versus-actual table.
2. Ask for variance commentary with the calculation shown and reasons as questions.
3. Recalculate each variance and percentage yourself, and mark any errors.
4. Ask for a corrected version using only your checked numbers.

## Common mistakes

- Sending AI-calculated figures without recalculating them.
- Accepting invented reasons for a variance as facts.
- Copying a formula down a whole column without testing it on known rows.
- Pasting unreleased results or payroll data into an unapproved tool.

## Key terms

- **Variance**: the difference between actual and budget (actual minus budget).
- **Variance commentary**: short explanations of what moved and why, for a budget review.
- **Scenario**: one possible version of the future, based on stated assumptions.
- **Recalculate**: work out a number again yourself, from the source data.
