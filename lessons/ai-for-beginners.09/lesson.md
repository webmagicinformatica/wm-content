# Analyse a spreadsheet with AI, and check the numbers

You have a year of sales in a spreadsheet: 3,000 rows of dates, products and amounts. Your manager wants total sales by month, the top five products and a chart, by this afternoon. An AI assistant can do it in a few minutes. But a wrong total in a meeting is worse than no total, so you need to know how to check it.

## How assistants really analyse a file

When you upload a CSV or Excel file to ChatGPT, Claude, Gemini or Microsoft Copilot and ask a question about the numbers, the assistant usually **writes and runs code behind the scenes**, often in Python. The code reads the file, does the sums and draws the chart.

This matters. A language model reading numbers "in its head" is unreliable: it can skip rows or add up wrongly. Code that adds a column does it exactly. So you get the best results when the assistant actually runs code, and you can ask it to show you that code or its steps.

A *CSV file* (comma-separated values) is a plain-text table: one row per line, with commas between the columns. Every spreadsheet app can open and save it.

## Prepare the file

A clean file gives clean answers. Before you upload:

- **One header row** with clear column names: `date`, `product`, `region`, `amount`, not `Col1` or `Amt (incl.)?`.
- **One table per sheet.** No notes, totals or second tables below the data.
- **No merged cells.** They break the columns apart when the file is read.
- **Consistent values**: dates in one format, numbers without text such as "approx."

## Ask specific questions

Vague: "Analyse this." Specific:

- "Give me total sales by month for the year, in a table."
- "List the top five products by total sales."
- "Which month grew the most compared with the month before? Show the growth rate."
- "Are there any outliers: single sales far bigger or smaller than usual?"
- "Make a bar chart of monthly totals."
- "Give me a formula I can paste into my own sheet to calculate the January total."

That last request is very useful: a formula lets you rerun the calculation yourself, next month, without AI.

## Check the result

Before you put a number in front of anyone:

1. **Ask it to show the code or steps.** Even if you can't read the code fully, you can see which column it summed and whether it filtered anything out.
2. **Recompute one or two results yourself** with a formula or a pivot table. A *pivot table* is a spreadsheet tool that groups and totals data in a few clicks.
3. **Watch for silently dropped rows.** Rows with a blank or badly formatted date are sometimes skipped without a warning. Compare the row count the assistant reports with the row count in your sheet.

If your total and the assistant's total differ, ask it to explain the difference. Often it has excluded rows or read a column as text.

## Worked example: monthly totals

You upload `sales.csv` and ask for monthly totals, the top five products and a chart, showing its steps. The assistant runs code like this:

```python
import pandas as pd
df = pd.read_csv("sales.csv")
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date"])

monthly = df.groupby(df["date"].dt.to_period("M"))["amount"].sum()
print(monthly)

top5 = df.groupby("product")["amount"].sum().nlargest(5)
print(top5)
```

You don't need to write this yourself. You can read enough of it to see that it converted the `date` column to dates, dropped every row whose date it couldn't read (`errors="coerce"` turns those into blanks, and `dropna` removes them), then summed the `amount` column by month, and then by product.

Then you check. In your own sheet, `=SUM(D:D)` gives the total for the year, where column D holds the amounts. It is higher than the assistant's monthly totals added together. You ask why, and it reports that 12 rows had dates it couldn't read, so they were dropped. You fix those dates in the file, upload it again, and the totals match.

Finally, you ask for a formula you can reuse for January:

```text
=SUMIFS(D:D, A:A, ">="&DATE(2026,1,1), A:A, "<"&DATE(2026,2,1))
```

Here column A holds the dates and column D the amounts. You paste it into your sheet, and it matches the assistant's January total.

## AI inside the spreadsheet

You can also use AI without leaving the spreadsheet. **Gemini in Google Sheets** and **Microsoft Copilot in Excel** can write formulas for you, explain a formula you don't understand, and suggest charts. Availability depends on your plan and account type, so check the current plan page.

## Privacy

Sales figures with customer names, salaries, or anything personal or confidential should not go into a consumer AI app. **Anonymise first**: remove names, emails and IDs, or replace them with codes such as `Customer 1`. For work data, use the tools your organisation approves.

## Try it

1. Create or download a small sales CSV with columns `date`, `product`, `amount`.
2. Upload it to an assistant that can analyse files. Ask for monthly totals and the top five products, showing its steps.
3. Recompute one month yourself with SUMIFS or a pivot table.
4. Ask for a formula for one result, paste it into your sheet and test it.
5. Clean up: delete the uploaded file or the chat if you don't want it kept.

## Common mistakes

- **Uploading a messy file** with merged cells and several tables.
- **Trusting a total without recomputing it.**
- **Missing dropped rows**: always compare row counts.
- **Uploading personal data** to a consumer app.

## Key terms

- **CSV**: a plain-text table, one row per line, columns separated by commas.
- **Pivot table**: a spreadsheet tool that groups and totals data.
- **SUMIFS**: a spreadsheet formula that adds values that meet one or more conditions.
- **Outlier**: a value far from the usual range.
- **Anonymise**: remove or replace details that identify people.
