# Lab: Get a table and JSON, then iterate to a final version

## Goal

You will turn messy product notes into a table with fixed columns and into JSON with fixed keys, check that nothing was invented, then improve a short recommendation in two rounds of specific feedback. Finally, you compare a thinking mode with a normal mode on one multi-step question.

## Where and cost

- **Where:** your web browser, one of your assistants, and Google Sheets or Microsoft Excel (Excel for the web is free with a Microsoft account).
- **Time:** about 15 minutes.
- **Cost:** nothing. Free plans only; no card needed. A thinking mode counts more heavily against free-plan limits; you use it for one question only.

## Before you start

- Continue in your "AI notes" document from the previous lab. Add a heading: `Table, JSON and iteration`.
- Northwind Leaf is a made-up company and the prices are illustrative, in Indian rupees.

These are the product notes you will use. Copy them into your notes too:

```text
Quick notes from the product meeting. The Harbour Box is our entry gift: four teas,
200 g in total, priced at 1,450. It keeps for 18 months. The Summit Box has six teas
and costs 2,100; weight still to be confirmed with the warehouse. Shelf life for Summit
is 12 months because of the flower blends. Monsoon Box: five teas, 250 g, includes a
caffeine-free rooibos, 1,800. Nobody has checked its shelf life yet. Harbour has no
caffeine-free tea. The Evening Box is all caffeine-free, three teas, 150 g, 1,200,
shelf life 24 months. Summit includes one caffeine-free chamomile.
```

## 1. Ask for a table with exact columns

1. Start a new chat in your assistant.
2. Send this prompt, with the product notes pasted where shown:

```text
From the notes below, make a table with exactly these columns, in this order:
Box | Number of teas | Total weight (g) | Price (INR) | Caffeine-free tea included | Shelf life (months)
One row per box. Write numbers without units. Write "Yes" or "No" for caffeine-free.
If a value is not in the notes, write "unknown". Do not estimate.
No text before or after the table.

Notes:
[paste the product notes here]
```

3. Use the copy button under the answer (or select the table and copy it).
4. Open a new blank spreadsheet: in Google Sheets go to `sheets.new`; in Excel for the web choose **Blank workbook**. Click cell **A1** and paste.

What you should see: six columns with each value in its own cell, if you used the assistant's copy button for the table. If you copied the raw Markdown text instead, everything lands in column A with vertical bars (`|`) between the values. To fix that in Google Sheets, select column A, choose **Data > Split text to columns**, and set **Separator** to **Custom** with `|` as the separator (in Excel: **Data > Text to Columns > Delimited**, then **Other** with `|`). Then delete the row of dashes (`---`) under the headings and any empty columns at the left and right.

5. Count the rows: there should be four boxes. Compare every cell with the correct values in **Check your work** below. Mark any invented value in your notes.

## 2. Ask for the same data as JSON

1. In the same chat, send:

```text
Now give the same data as a JSON list. Each item has exactly these keys:
"box", "number_of_teas", "total_weight_g", "price_inr", "caffeine_free_included", "shelf_life_months".
Use numbers for numbers, true or false for caffeine_free_included, and the text "unknown"
for anything not in the notes. Example item:
{"box": "Example Box", "number_of_teas": 2, "total_weight_g": 100, "price_inr": 900, "caffeine_free_included": false, "shelf_life_months": 12}
Return only the JSON.
```

2. Copy the JSON into your notes.
3. Check it: four items, the same six keys in each, and `"unknown"` exactly where the table has "unknown". The two gaps in the notes are the Summit Box's weight and the Monsoon Box's shelf life. A number in either place is an invented value.
4. To check the JSON is valid, paste it into a free online JSON validator (search for `JSON validator`). It should say the JSON is valid. Use only made-up data like this in online tools.

## 3. Get a recommendation, then improve it twice

1. In the same chat, send:

```text
Write a short recommendation for Asha, the office manager at a client company. She is
buying one gift box each for 40 staff, her budget is 75,000 INR in total, and some
staff avoid caffeine. Recommend one box and say why.
```

2. Read the draft. Save it in your notes as `Draft`.
3. Round 1: give specific feedback, not "make it better". For example:

```text
Three changes. 1) Keep it under 80 words. 2) Show the total cost for 40 boxes.
3) Mention that the shelf life is not confirmed yet, if it is unknown for the box you
recommend. Keep the first sentence.
```

4. Round 2: one or two more specific changes. For example:

```text
Two changes. 1) Address it to Asha directly, as an email body. 2) End with one clear
next step: confirm the order by Friday.
```

5. Save the final version in your notes. Check the numbers against the cost of 40 boxes of each kind, against the 75,000 INR budget:

| Box | 40 boxes cost (INR) | Within budget? | Caffeine-free tea included |
|---|---|---|---|
| Harbour Box | 58,000 | Yes | No |
| Summit Box | 84,000 | No | Yes |
| Monsoon Box | 72,000 | Yes | Yes |
| Evening Box | 48,000 | Yes | Yes (all three teas) |

Any recommendation should match this table. Monsoon and Evening both fit the budget and suit staff who avoid caffeine; a good answer also says that the Monsoon Box's shelf life is not confirmed yet.

## 4. Compare a thinking mode with a normal mode

1. Start a new chat in normal mode and send:

```text
Asha orders 40 Monsoon Boxes at 1,800 INR each. Gift wrapping costs 30 INR per box and
is added before any discount. Orders over 50,000 INR get 10% off. After the discount, a
delivery charge of 500 INR is added. What is the total?
```

2. Note the answer and how long it took.
3. Start another new chat, switch on the thinking or reasoning mode (usually a switch or menu next to the message box), and send the same question.
4. Note the answer, the time it took, and whether it showed its steps.
5. Check the number yourself with a calculator or in your spreadsheet: `=(40*1800+40*30)*0.9+500`.

## Check your work

The correct table:

| Box | Number of teas | Total weight (g) | Price (INR) | Caffeine-free tea included | Shelf life (months) |
|---|---|---|---|---|---|
| Harbour Box | 4 | 200 | 1450 | No | 18 |
| Summit Box | 6 | unknown | 2100 | Yes | 12 |
| Monsoon Box | 5 | 250 | 1800 | Yes | unknown |
| Evening Box | 3 | 150 | 1200 | Yes | 24 |

The correct total for the thinking-mode question is **66,380 INR**: boxes 72,000 plus wrapping 1,200 is 73,200; 10% off gives 65,880; plus 500 delivery gives 66,380. A common wrong answer is 66,500, which applies the discount before adding the wrapping.

You are done when:

- your spreadsheet holds the AI-made table with values matching the table above;
- your notes hold valid JSON with `"unknown"` for the Summit Box's weight and the Monsoon Box's shelf life, and no invented values;
- your notes hold the final recommendation after two rounds of specific feedback, and one line on how the thinking mode and normal mode differed.

## Clean up

Nothing to clean up. Keep your notes document and the spreadsheet: later labs add to your notes.
