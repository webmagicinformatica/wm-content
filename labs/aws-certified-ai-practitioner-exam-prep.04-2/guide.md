# Lab: Work out precision, recall and F1 for a fraud model

**Goal:** Put two confusion matrices for a fraud model into a spreadsheet and calculate accuracy, precision, recall and F1 with formulas. Then see how moving the decision threshold changes them, and recommend one version to the fraud team.

**Where and cost:** A spreadsheet on your own computer (Microsoft Excel, LibreOffice Calc) or Google Sheets in your browser. It takes about 10 minutes. It costs nothing, and you don't need your AWS account.

**Before you start:**

- Open a new, empty spreadsheet. In Google Sheets, go to sheets.google.com and choose **Blank spreadsheet**. In Excel, choose **File > New > Blank workbook**.
- Remember the four cells of a confusion matrix. Here, "positive" means "the model says fraud".
  - True positive (TP): fraud, and flagged.
  - False positive (FP): not fraud, but flagged (a false alarm).
  - False negative (FN): fraud, but not flagged (a miss).
  - True negative (TN): not fraud, and not flagged.

## The fraud model's results

The model scored 10,000 card transactions. 100 of them were really fraud. These numbers are illustrative.

| Cell | Version A (current threshold) | Version B (lower threshold) |
|---|---|---|
| True positives (TP) | 60 | 90 |
| False positives (FP) | 30 | 210 |
| False negatives (FN) | 40 | 10 |
| True negatives (TN) | 9,870 | 9,690 |

Version B uses a lower threshold. This means a lower fraud score is enough to raise an alert, so it raises more alerts and misses fewer frauds.

## Step 1: Copy the confusion matrix into the sheet

1. Click cell **A1** and type these labels down column A, one per cell:
   - A1: `Metric`
   - A2: `True positives (TP)`
   - A3: `False positives (FP)`
   - A4: `False negatives (FN)`
   - A5: `True negatives (TN)`
   - A6: `Total`
2. In **B1**, type `Version A`. In **B2** to **B5**, type `60`, `30`, `40` and `9870`.
3. In **B6**, type `=SUM(B2:B5)` and press Enter. You should see **10000**.

## Step 2: Calculate the four metrics

1. Type these labels in column A:
   - A8: `Accuracy`
   - A9: `Precision`
   - A10: `Recall`
   - A11: `F1`
   - A12: `Alerts raised`
   - A13: `Fraud missed`
2. Type these formulas in column B:

```text
B8:  =(B2+B5)/B6
B9:  =B2/(B2+B3)
B10: =B2/(B2+B4)
B11: =2*B9*B10/(B9+B10)
B12: =B2+B3
B13: =B4
```

3. Select **B8:B11** and format them as percentages:
   - Google Sheets: **Format > Number > Percent**.
   - Excel: **Home** tab > **Number** group > **Percent Style**, then use **Increase Decimal** to show one decimal place.
4. Check your results for Version A:
   - Accuracy: about **99.3%**. 9,930 of the 10,000 predictions are correct.
   - Precision: about **66.7%**. 60 of the 90 alerts were real fraud.
   - Recall: **60.0%**. The model found 60 of the 100 frauds.
   - F1: about **63.2%**. This is the balance of precision and recall.
   - Alerts raised: **90**. Fraud missed: **40**.

## Step 3: Change the threshold and recalculate

1. In **C1**, type `Version B`. In **C2** to **C5**, type `90`, `210`, `10` and `9690`.
2. Select **B6:B13**, copy it (Ctrl+C, or Cmd+C on a Mac), click **C6** and paste (Ctrl+V). The formulas adjust to column C by themselves, and the empty row 7 copies across as empty.
3. Check your results for Version B:
   - Total: **10000**
   - Accuracy: **97.8%**
   - Precision: **30.0%**. Only 90 of the 300 alerts were real fraud.
   - Recall: **90.0%**. The model found 90 of the 100 frauds.
   - F1: **45.0%**
   - Alerts raised: **300**. Fraud missed: **10**.
4. Optional check on why accuracy misleads. A "model" that never flags anything would have TP 0, FP 0, FN 100 and TN 9,900. Its accuracy is (0 + 9,900) / 10,000 = **99%**, yet it catches no fraud at all. On imbalanced data like this, accuracy hides the misses.

**Fallback:** if you'd rather import than type, save the text below as `fraud-metrics.csv`. Open it in Excel, or in Google Sheets use **File > Import > Upload**. Leave **Convert text to numbers, dates, and formulas** ticked so the formulas calculate.

```text
Metric,Version A,Version B
True positives (TP),60,90
False positives (FP),30,210
False negatives (FN),40,10
True negatives (TN),9870,9690
Total,=SUM(B2:B5),=SUM(C2:C5)
,,
Accuracy,=(B2+B5)/B6,=(C2+C5)/C6
Precision,=B2/(B2+B3),=C2/(C2+C3)
Recall,=B2/(B2+B4),=C2/(C2+C4)
F1,=2*B9*B10/(B9+B10),=2*C9*C10/(C9+C10)
Alerts raised,=B2+B3,=C2+C3
Fraud missed,=B4,=C4
```

## Step 4: Recommend a version to the fraud team

1. In **A15**, type `Cost of a false negative:`. In **B15**, write one sentence. For example: "A missed fraud means the money is lost and the customer loses trust in the bank."
2. In **A16**, type `Cost of a false positive:`. In **B16**, write one sentence. For example: "A false alarm costs an analyst's review time and may block a genuine customer's card for a while."
3. In **A17**, type `Recommendation:`. In **B17**, write one line. For example: "Use Version B: it misses 10 frauds instead of 40, and the extra 210 alerts are cheaper to review than 30 more missed frauds, if the team can handle 300 alerts."

Notice that Version B has lower accuracy and a lower F1 score, yet it can still be the better choice. For fraud detection, you usually favour **recall**, because a miss costs more than a false alarm. For a spam filter, you'd usually favour **precision**, because a real email lost in the spam folder is the costly mistake.

## Check your work

You are done when:

- Your sheet shows accuracy, precision, recall and F1 for both Version A and Version B.
- The values match those in Step 2 and Step 3.
- Row 17 holds a one-line recommendation, and rows 15 and 16 give the business cost of each error type.

## Clean up

Nothing to clean up. No AWS resources were created. Keep the spreadsheet if it helps you revise the metric formulas, or delete it.
