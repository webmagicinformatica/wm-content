# Measuring a model: accuracy, precision, recall, F1 and business metrics

A bank's fraud team is shown a new model that scores 99% accuracy. It looks excellent, until someone checks the details: the model has never flagged a single fraudulent payment. It simply answers "not fraud" every time. Because only about one payment in a hundred is fraud, it is right 99 times out of 100 and catches nothing.

One number is not enough to judge a model. You need to know which mistakes it makes, which of those mistakes matter to the business, and whether the model is worth what it costs to build and run.

## The confusion matrix

Every prediction a classifier makes lands in one of four boxes. Together they form a table called the **confusion matrix**. "Positive" means the class you are looking for (here, fraud). It is not a judgement about good or bad.

| | Model says fraud | Model says not fraud |
|---|---|---|
| **Really fraud** | True positive (TP): fraud, correctly flagged | False negative (FN): fraud, missed |
| **Really not fraud** | False positive (FP): a false alarm | True negative (TN): normal, correctly left alone |

All the classification metrics below are built from these four counts.

## Accuracy and the imbalance trap

**Accuracy** is the share of all predictions that were correct.

```text
accuracy = (TP + TN) / (TP + FP + FN + TN)
```

Accuracy works well when the classes are roughly balanced. It misleads when one class is rare, which is called **imbalanced data**. Fraud, disease and equipment failure are all rare events, so a model that always predicts the common class can score high accuracy and still be useless. On imbalanced data, you need metrics that look at the positive class directly.

## Precision, recall and F1

**Precision** asks: of everything the model flagged, how many were really positive?

**Recall** asks: of all the real positive cases, how many did the model find?

**F1** combines precision and recall into one number, their harmonic mean. It is only high when both are high.

```text
precision = TP / (TP + FP)
recall    = TP / (TP + FN)
F1        = 2 x precision x recall / (precision + recall)
```

Precision and recall usually pull against each other. If you make the model flag more cases (for example by lowering its decision threshold), recall rises because it finds more real cases, but precision usually falls because more false alarms slip in.

## Which metric to favour

Ask one question: which mistake costs more?

| Favour recall | Favour precision |
|---|---|
| A missed case costs more | A false alarm costs more |
| Fraud detection: a missed fraud loses money | Spam filtering: a real email sent to the spam folder hurts more than one spam that gets through |
| Disease screening: missing a sick patient is far worse than a follow-up test | |

When both kinds of mistake matter, F1 gives you one balanced score.

## Other model metrics in one line each

- **AUC-ROC** (area under the receiver operating characteristic curve): how well a classifier separates the two classes across all thresholds. 1.0 is perfect; 0.5 is no better than guessing.
- **MSE and RMSE** (mean squared error and its square root): for regression, where the model predicts a number, they measure the size of the errors. Lower is better.
- **R-squared**: for regression, how much of the variation in the target the model explains. Closer to 1 is better.

## Business metrics

A model can score well and still not be worth running. Business metrics answer that question:

- **Cost per user**: what it costs to serve each user.
- **Development cost**: the cost of building, training and maintaining the model.
- **Customer feedback**: whether people trust and use the results.
- **Return on investment (ROI)**: the value gained compared with the total cost.

For a fraud model, the value is the fraud it stops, minus the cost of investigating false alarms and running the system.

## Worked example: a fraud model

Out of 10,000 payments, 100 are fraud. The model flags 120 payments: 80 are real fraud and 40 are false alarms. It misses 20 fraud cases.

| Count | Value |
|---|---|
| TP | 80 |
| FP | 40 |
| FN | 20 |
| TN | 9,860 |

- Accuracy = (80 + 9,860) / 10,000 = 99.4%
- Precision = 80 / 120 = about 67%
- Recall = 80 / 100 = 80%
- F1 = about 73%, between the two

The high accuracy hides the 40 false alarms and the 20 missed cases. Precision and recall show them.

## Try it

1. Open a new spreadsheet on your computer or in Google Sheets.
2. In cells A1 to A4 type `TP`, `FP`, `FN`, `TN`, and in B1 to B4 type `80`, `40`, `20`, `9860`.
3. In B5 type `=(B1+B4)/SUM(B1:B4)` for accuracy. You should see 0.994.
4. In B6 type `=B1/(B1+B2)` for precision (about 0.667) and in B7 type `=B1/(B1+B3)` for recall (0.8).
5. In B8 type `=2*B6*B7/(B6+B7)` for F1. You should see about 0.727.
6. Now imagine the team lowers the threshold so the model flags more payments. Change B1 to B4 to `95`, `300`, `5`, `9600`. Accuracy drops to about 0.970, precision falls to about 0.24, recall rises to 0.95 and F1 falls to about 0.38.
7. Write one sentence on which version a fraud team should use, and what each kind of mistake costs the business.
8. Clean up: delete the spreadsheet if you don't want to keep it.

## Exam tips

- If a question mentions a rare class or imbalanced data, high accuracy is the trap. Look for precision, recall or F1 instead.
- Missed cases are costly (fraud, disease screening): choose recall. False alarms are costly (spam filters): choose precision. Both matter: choose F1.
- Match the metric to the task: AUC-ROC, precision, recall and F1 are for classification; MSE, RMSE and R-squared are for regression.
- You are not asked to do heavy calculations. Know what each metric measures and which four cells of the confusion matrix it uses.
- Business metrics (cost per user, development cost, customer feedback, ROI) judge whether a model is worth it, not how accurate it is.

## Key terms

- **Confusion matrix**: a table of true positives, false positives, false negatives and true negatives.
- **Imbalanced data**: a dataset where one class is much rarer than the other.
- **Accuracy**: correct predictions divided by all predictions.
- **Precision**: of the cases flagged, the share that were really positive.
- **Recall**: of the real positive cases, the share the model found.
- **F1 score**: the harmonic mean of precision and recall.
- **AUC-ROC**: how well a classifier separates classes across all thresholds.
- **MSE / RMSE**: the size of a regression model's errors.
- **R-squared**: how much of the variation a regression model explains.
- **ROI**: return on investment, the value gained compared with the total cost.
