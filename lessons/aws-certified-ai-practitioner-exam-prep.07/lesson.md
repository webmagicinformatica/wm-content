# Model fit: overfitting, underfitting, bias and variance

A team trains a model to spot urgent support tickets. On the tickets it learned from, it is right almost every time. In its first week of real use, it misses urgent tickets again and again. Nothing is broken in the code. The model simply learned its training data too well, and it did not learn the pattern that matters for new tickets.

This problem has a name, **overfitting**, and it has an opposite, **underfitting**. You will not tune models yourself for the AWS Certified AI Practitioner exam, but you do need to recognise both problems from training and test results and name the usual fixes.

## What "fit" means

**Fit** describes how well a model captures the real pattern in the data. The real pattern is the part that will still hold tomorrow. Real data also contains **noise**: random variation, odd examples and mistakes. A good model learns the pattern and ignores the noise.

Picture some points on a chart that rise and then level off. Draw three lines through the same points:

- A **straight line** misses the bend. The model is too simple. It **underfits**.
- A **wiggly line** passes through every single point. It has learned the noise as if it were the pattern. It **overfits**.
- A **smooth curve** follows the general trend without chasing each point. It is a **good fit**.

## Overfitting: high variance

Overfitting is like memorising last year's exam paper. You ace that paper, then fail the new one, because you learned the answers instead of the subject.

An overfit model scores very well on its training data and poorly on data it has never seen. This is called **high variance**: the model is so sensitive to its particular training examples that a different sample of data would produce a very different model.

Usual fixes:

- **More data**, so the noise in any one example matters less.
- **A simpler model**, with less room to memorise.
- **Regularisation**: a penalty for complexity during training, which keeps the model simpler.
- **Early stopping**: stop training when results on held-out data start to get worse.

## Underfitting: high bias

Underfitting is the opposite. The model is too simple to capture the pattern, so it does badly on the training data **and** on new data.

This is called **high bias**: the model makes strong, simple assumptions that don't match reality, like a straight line through a curve.

Usual fixes:

- **More features**: more useful input columns for the model to learn from.
- **A more capable model** that can represent a more complex pattern.
- **Longer training**, when the model has not trained enough yet.

In practice you look for a balance. Too simple means high bias. Too complex means high variance. The good fit sits between them. This is often called the bias-variance trade-off.

## Training, validation and test splits

You can only spot these problems if you keep some data back. Before training, you split your data into three parts:

| Split | What it is for | When it is used |
|---|---|---|
| Training set | The model learns from it; usually the largest part | During training |
| Validation set | Compare models, tune settings, decide when to stop early | While you build |
| Test set | An honest final check on data the model never saw | Once, at the end |

The test set matters because real users will send data the model has never seen. If test data leaks into training or tuning, your scores look better than reality, and you won't notice overfitting until your users do.

## Worked example: reading the results

Here are three ticket models, each scored on training data and test data. The numbers are illustrations only.

| Model | Training accuracy | Test accuracy | Diagnosis |
|---|---|---|---|
| A | 99% | 70% | Overfit: high training score, big gap |
| B | 62% | 60% | Underfit: both scores low |
| C | 91% | 89% | Good fit: both high and close |

Ask two questions every time:

1. Is the training score good? If not, the model is underfitting.
2. Is there a big gap between the training and test scores? If so, the model is overfitting.

For model A you would try more data, a simpler model, regularisation or early stopping. For model B you would try more features, a more capable model or longer training.

## Two meanings of "bias"

The word **bias** has two meanings, and the exam uses both.

| Statistical bias | Unfair bias |
|---|---|
| A model too simple for the data | Worse results or outcomes for some groups of people |
| Causes underfitting | Often comes from data that does not represent everyone well |
| Topic: model fit | Topic: responsible AI |

Read the question carefully. If it talks about fit and training and test scores, it means statistical bias. If it talks about groups of people and fairness, it means unfair bias. Unfair bias comes back when we look at responsible AI.

## Try it

You can see the three fits in any spreadsheet, with no cloud account needed.

1. Open a new spreadsheet in Google Sheets or Excel.
2. In column A type the numbers 1 to 10. In column B type: 2.1, 3.8, 6.2, 6.9, 8.3, 8.4, 9.1, 8.8, 9.6, 9.4. These points rise and then level off, with a little noise.
3. Select both columns and insert a scatter chart.
4. Add a linear trendline. Notice how the straight line misses the bend: that is underfitting.
5. Change the trendline type to polynomial with a degree (order) of 2. The smooth curve follows the trend: a good fit.
6. Raise the degree to the highest value your spreadsheet offers. The line now bends towards individual points: it is starting to overfit.
7. Look at the right-hand edge of the chart and ask which line would give a sensible prediction for x = 11.
8. Clean up: delete the spreadsheet if you don't want to keep it.

## Exam tips

- High training accuracy with much lower test accuracy means **overfitting** (high variance). Low accuracy on both means **underfitting** (high bias).
- Match fixes to problems: more data, a simpler model, regularisation or early stopping for overfitting; more features, a more capable model or longer training for underfitting.
- The test set is data the model never saw. It is not used for training or tuning; the validation set is used for tuning.
- If a question about "bias" mentions groups of people or fairness, it means unfair bias (responsible AI), not statistical bias.

## Key terms

- **Fit**: how well a model captures the real pattern in the data.
- **Noise**: random variation and odd examples that are not part of the real pattern.
- **Overfitting**: great on training data, poor on new data.
- **Underfitting**: poor on both training data and new data.
- **Variance**: how much a model changes with its training sample; high variance goes with overfitting.
- **Bias (statistical)**: error from overly simple assumptions; high bias goes with underfitting.
- **Regularisation**: a penalty for complexity during training.
- **Early stopping**: halting training when validation results start to get worse.
- **Training, validation and test sets**: data for learning, for tuning, and for the final honest check.
- **Unfair bias**: worse outcomes for some groups of people.
