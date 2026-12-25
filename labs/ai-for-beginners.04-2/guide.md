# Lab: Analyse a sales spreadsheet and verify the totals

## Goal

You will create a small sales CSV file, upload it to an assistant, and ask for monthly totals, the top five products and a chart. Then you recompute the monthly totals yourself in a spreadsheet, and test a formula the assistant writes for you.

## Where and cost

- **Where:** your web browser, a plain text editor, Google Sheets or Microsoft Excel (Excel for the web is free with a Microsoft account), and an assistant that can analyse uploaded files.
- **Time:** about 15 minutes.
- **Cost:** nothing. Free plans only; no card needed. File analysis on free plans may be limited; if your assistant cannot run the analysis, try your other assistant or check its current plan page.

## Before you start

- Open your "AI notes" document and add a heading: `Spreadsheet check`.
- The data below is made up for Northwind Leaf, a fictional tea company. Amounts are illustrative, in Indian rupees. With real work data, remove names and other personal details before uploading anything to a consumer app.

## 1. Create the CSV file

A CSV (comma-separated values) file is a plain-text table: one row per line, commas between the columns.

1. Open a plain text editor: **Notepad** on Windows, or **TextEdit** on a Mac (then choose **Format > Make Plain Text**).
2. Copy all 37 lines below (one header row and 36 sales) and paste them in:

```text
date,product,region,quantity,unit_price,amount
2026-01-02,Darjeeling First Flush,North,1,540,540
2026-01-03,Cold Brew Green,North,7,350,2450
2026-01-04,Darjeeling First Flush,West,2,540,1080
2026-01-05,Assam Gold,North,10,320,3200
2026-01-11,Darjeeling First Flush,North,11,540,5940
2026-01-12,Oolong Sampler,West,10,690,6900
2026-01-13,Assam Gold,North,4,320,1280
2026-01-17,Oolong Sampler,East,3,690,2070
2026-01-18,Cold Brew Green,North,3,350,1050
2026-01-19,Oolong Sampler,South,5,690,3450
2026-01-21,Assam Gold,South,10,320,3200
2026-01-27,Monsoon Mint,North,2,280,560
2026-02-02,Monsoon Mint,South,4,280,1120
2026-02-07,Chamomile Calm,North,4,260,1040
2026-02-11,Oolong Sampler,West,5,690,3450
2026-02-12,Monsoon Mint,West,12,280,3360
2026-02-14,Monsoon Mint,North,10,280,2800
2026-02-15,Assam Gold,West,9,320,2880
2026-02-16,Darjeeling First Flush,South,6,540,3240
2026-02-18,Cold Brew Green,North,7,350,2450
2026-02-19,Chamomile Calm,East,2,260,520
2026-02-20,Monsoon Mint,East,12,280,3360
2026-02-22,Oolong Sampler,West,8,690,5520
2026-02-28,Assam Gold,East,2,320,640
2026-03-02,Chamomile Calm,East,7,260,1820
2026-03-03,Assam Gold,East,8,320,2560
2026-03-10,Darjeeling First Flush,North,10,540,5400
2026-03-15,Cold Brew Green,South,1,350,350
2026-03-16,Earl Grey Classic,South,5,300,1500
2026-03-19,Chamomile Calm,West,4,260,1040
2026-03-21,Cold Brew Green,North,8,350,2800
2026-03-22,Darjeeling First Flush,West,8,540,4320
2026-03-23,Oolong Sampler,South,5,690,3450
2026-03-24,Earl Grey Classic,East,7,300,2100
2026-03-26,Chamomile Calm,East,7,260,1820
2026-03-30,Chamomile Calm,South,7,260,1820
```

3. Save the file as `sales.csv`. In Notepad, choose **File > Save as**, set **Save as type** to **All files** and type the name `sales.csv`. In TextEdit, choose **File > Save**, type `sales.csv`, and if asked, choose **Use .csv**.

The file is already clean: one header row, one table, no merged cells, dates written the same way (year-month-day).

## 2. Ask the assistant to analyse it

1. Start a new chat in your assistant and attach `sales.csv` with the **+** or paperclip icon next to the message box.
2. Send:

```text
This file has one row per sale. The amount column is the sale value in INR.
1. How many data rows did you read?
2. Give me total sales (sum of amount) by month, in a table.
3. List the top five products by total sales value (sum of amount).
4. Make a bar chart of the monthly totals.
Show the code or the steps you used.
```

3. Copy the row count, the monthly table and the top five into your notes.

What you should see: the assistant writes and runs code (often Python), then shows a table, a list and a chart. If it shows the code, look for the word `amount` to confirm which column it added up. If it says it read fewer than 36 rows, ask which rows it skipped and why.

## 3. Recompute the monthly totals yourself

1. Open a new blank spreadsheet. In Google Sheets choose **File > Import > Upload**, select `sales.csv`, and choose **Replace spreadsheet**. In Excel for the web, upload the file to OneDrive and open it, or open a blank workbook and paste the lines, then use **Data > Text to Columns** with **Comma**.
2. Check that the data is in columns A to F, with dates in column A and amounts in column F, and that row 37 is the last sale.
3. In cell **H1** type `Month`, and in **I1** type `Total`. In **H2**, **H3** and **H4** type `January`, `February`, `March`.
4. In **I2** paste this formula for January:

```text
=SUMIFS(F:F, A:A, ">="&DATE(2026,1,1), A:A, "<"&DATE(2026,2,1))
```

5. In **I3** (February) and **I4** (March), paste the same formula with the dates changed:

```text
=SUMIFS(F:F, A:A, ">="&DATE(2026,2,1), A:A, "<"&DATE(2026,3,1))
=SUMIFS(F:F, A:A, ">="&DATE(2026,3,1), A:A, "<"&DATE(2026,4,1))
```

If a formula shows 0, your spreadsheet read column A as text instead of dates (this can happen with some regional settings). Changing the cell format does not convert text to dates. Instead, either:

- import the file again: in Google Sheets choose **File > Import > Upload**, select `sales.csv`, and make sure **Convert text to numbers, dates and formulas** is set to **Yes** before you select **Import data**; or
- add a helper column: in **G1** type `real_date`, in **G2** type `=DATEVALUE(A2)`, copy it down to **G37**, format column G as a date, and use `G:G` instead of `A:A` in the formulas above.

Real dates are right-aligned in their cells; text is left-aligned.

Optional: build a pivot table instead. In Google Sheets choose **Insert > Pivot table**, add **date** under **Rows** and **amount** under **Values**, then right-click a date in the pivot table and choose **Create pivot date group > Year-Month**. In Excel choose **Insert > PivotTable**, drag **date** to **Rows** (Excel usually groups it by month) and **amount** to **Values**.

6. Compare your totals with the assistant's. Note in your notes whether they match, and if not, the difference and its cause.

## 4. Get a formula from the assistant and test it

1. In the same chat, send:

```text
My spreadsheet has the same columns: date in column A, product in column B and amount in
column F, with the header in row 1. Give me one formula I can paste into a cell to calculate
the total sales value of Oolong Sampler.
```

2. Paste the formula into an empty cell, for example **I6**.
3. Check the result against the top five list (the correct value is in **Check your work**). If the formula gives an error, copy the error back to the assistant and ask it to fix the formula.

A typical working answer is `=SUMIFS(F:F, B:B, "Oolong Sampler")`.

## Check your work

Correct results for this file (36 data rows):

| Month | Total sales (INR) |
|---|---|
| January 2026 | 31,720 |
| February 2026 | 30,380 |
| March 2026 | 28,980 |
| All three months | 91,080 |

Top five products by total sales value: Oolong Sampler 24,840; Darjeeling First Flush 20,520; Assam Gold 13,760; Monsoon Mint 11,200; Cold Brew Green 9,100.

If the assistant ranked products by **quantity** instead of value, its list starts with Assam Gold (43 units). That is a different question, and a good example of why you say exactly which column to use.

You are done when:

- your spreadsheet's own monthly totals match the assistant's, or you found and noted the difference and its cause;
- the formula the assistant wrote works in your sheet and gives 24,840 for Oolong Sampler.

## Clean up

Delete the uploaded file from the assistant's chat or files area if you don't want it kept (deleting the chat usually removes it). Keep your spreadsheet and your notes document.
