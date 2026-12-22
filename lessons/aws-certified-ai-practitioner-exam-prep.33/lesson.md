# Bias and variance in practice: subgroup analysis, human audits and SageMaker Clarify

A loan model reports 92% accuracy on its test data, and the team signs it off. A few weeks later, complaints show that applicants from one group are wrongly rejected far more often than anyone else. Both facts can be true at the same time. This page shows how that happens, how you find it, and which AWS tools help you measure it and keep watching it.

## Why it matters

Every model makes mistakes. That is normal. Responsible AI asks a sharper question: who do the mistakes land on?

- When error rates differ between demographic groups, the same system gives some people **worse outcomes**: more wrongful loan rejections, more missed diagnoses, more false fraud alerts.
- A single overall score can **hide** this, because the largest group dominates the average.
- So the useful question is not only "how accurate is the model?" but "how well does it work for each group it serves?"

## How bias and variance reach people

You have met the two ways a model can fit badly. Both can turn into unfair results.

| | Underfitting (high bias) | Overfitting (high variance) |
|---|---|---|
| What happens | The model is too simple for the real pattern | The model memorises its training data, including noise |
| Effect on smaller groups | It learns the pattern of the largest group and misses how smaller groups differ | For a group with few examples, it learns noise, so its answers for that group are unstable |
| Usual fixes | A more capable model, better features, longer training | More data, a simpler model, regularisation, early stopping |

A note on words: the "bias" in underfitting is **statistical bias**, a model that is systematically off. **Unfair bias** means outcomes that treat groups of people unequally. They are different ideas, but one can cause the other. General inaccuracy also harms people: a model that is often wrong for everyone still makes bad decisions about real lives.

## Subgroup analysis

**Subgroup analysis** means measuring performance separately for each group instead of only once for everyone. For each group you compare:

- accuracy (how often the model is right)
- the false positive rate (for example, honest customers flagged as fraud)
- the false negative rate (for example, qualified applicants rejected)

Look at the **type** of error, not only the count. Two groups can have the same number of errors, but if one group's errors are mostly wrongful rejections, that group is being harmed more.

## Human audits and label quality

Numbers are not the whole story.

- In a **human audit**, people review a sample of real decisions and ask whether each one was right and fair.
- Audits also check **label quality**. If the training labels for one group were wrong or inconsistent, the model learned those mistakes. Comparing label error rates per group is part of the audit.
- **Amazon Augmented AI (A2I)** builds human review workflows for model predictions. You set the conditions, for example "send any prediction with low confidence to a person". It has built-in integrations with Amazon Textract and Amazon Rekognition, and custom workflows for your own models. Reviewers can be your own team, a vendor, or Amazon Mechanical Turk.

Don't confuse A2I with SageMaker Ground Truth: Ground Truth labels training data, while A2I reviews a model's predictions.

## Amazon SageMaker Clarify

SageMaker Clarify measures bias with numbers and explains models. You tell it which column holds the group (Clarify calls this a **facet**) and which outcome counts as positive.

- **Pre-training bias metrics** check the data before you train. Examples: class imbalance (does one group have far fewer examples?) and difference in proportions of labels (does one group have positive labels much less often?).
- **Post-training bias metrics** check the trained model's predictions. Examples: difference in positive proportions in predicted labels, accuracy difference and recall difference between groups.
- **Feature attributions** explain which inputs pushed a prediction up or down, for a single decision or for the model overall.

Clarify produces a report you can review and share. For the full list of metrics and how to run a job, check the current SageMaker Clarify documentation.

## Amazon SageMaker Model Monitor for bias drift

A model that was fair at launch can drift as real-world data changes. **SageMaker Model Monitor** runs on a schedule against a live endpoint and watches for drift in data quality, model quality, bias and feature attributions. For bias drift it uses Clarify's metrics, and it can raise an alert through Amazon CloudWatch when a gap between groups grows.

| | SageMaker Clarify | SageMaker Model Monitor |
|---|---|---|
| Looks at | Your data and a trained model | A live endpoint over time |
| Produces | Bias metrics and feature explanations | Drift reports and alerts |
| Question it answers | Is it fair now? | Is it still fair later? |

## Worked example

The loan model's 1,000 test cases, split by group (illustrative numbers):

| Group | Test cases | Correct | Accuracy | Wrongful rejections | Wrongful rejection rate |
|---|---|---|---|---|---|
| A | 800 | 760 | 95% | 12 | 1.5% |
| B | 200 | 160 | 80% | 30 | 15% |
| Overall | 1,000 | 920 | 92% | 42 | 4.2% |

The overall 92% looks fine. Split by group, group B's accuracy is 15 points lower, and a qualified applicant in group B is ten times more likely to be wrongly rejected. A sensible next step: run Clarify's pre-training checks (group B has far fewer examples), audit group B's labels, collect more data, retrain, then compare again and set up bias drift monitoring.

## Try it

This needs no AWS resources.

1. Open a spreadsheet and add the columns Group, Test cases, Correct and Wrongful rejections.
2. Enter group A (800, 760, 12) and group B (200, 160, 30).
3. Add formulas for accuracy (Correct divided by Test cases) and wrongful rejection rate (Wrongful rejections divided by Test cases) for each group.
4. Add an Overall row with the totals and the same formulas. Confirm you get 92% overall, 95% for A and 80% for B.
5. Write one sentence you would send to the team that explains why 92% is not enough evidence that the model is fair.
6. Clean up: delete the spreadsheet if you don't want to keep it. Nothing was created in AWS.

## Exam tips

- Words like "per group", "demographic" or "some customers get worse results" point to **subgroup analysis** and **SageMaker Clarify**.
- Clarify measures bias **before and after training** and explains predictions with feature attributions. **Model Monitor** watches a deployed model for **bias drift** over time.
- Human review of low-confidence predictions is **Amazon Augmented AI (A2I)**; labeling training data is **SageMaker Ground Truth**.
- A high overall accuracy does not prove a model is fair. Expect answer options that tempt you with "accuracy is high, so it is fine".
- Statistical bias (underfitting) and unfair bias are different ideas that the exam uses with the same word.

## Key terms

- **Subgroup analysis**: measuring a model's performance separately for each group.
- **Facet**: in Clarify, the attribute that defines the groups you compare.
- **Pre-training bias metric**: a measure of imbalance in the data before training.
- **Post-training bias metric**: a measure of unequal predictions or errors after training.
- **Feature attribution**: how much each input contributed to a prediction.
- **Bias drift**: a growing gap between groups after deployment as live data changes.
- **Human audit**: people reviewing a sample of real decisions for correctness and fairness.
- **Amazon Augmented AI (A2I)**: a service for human review workflows on model predictions.
