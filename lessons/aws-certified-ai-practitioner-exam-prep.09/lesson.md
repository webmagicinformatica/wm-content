# Choosing a technique: regression, classification and clustering

Your manager asks three questions on the same morning. What will this house sell for? Is this email spam? Which of our customers behave alike? Each question sounds simple, but each one needs a different machine learning technique. If you can read a business question and name the right technique, you can talk clearly with data teams, and you can answer a large group of exam questions quickly.

## Why the technique matters

A machine learning technique is the kind of task a model is trained to do. The technique decides what data you need, how the model is trained and how you measure it. Pick the wrong one and the project answers the wrong question. The good news is that the business question usually tells you the technique, if you look at **what the answer looks like**.

## The three core techniques

| Technique | What it predicts or finds | Example questions |
|---|---|---|
| Regression | A **number** on a scale | House price, next week's demand, delivery time in minutes |
| Classification | A **category** from a fixed set | Fraud or not, churn or not, which product type |
| Clustering | **Groups** of similar items, with no labels | Customer segments in purchase data |

- **Regression** predicts a continuous number. The answer can be any value in a range, such as 245,000 or 37.5.
- **Classification** predicts a category. When there are only two possible answers (spam or not spam), it is **binary classification**. When there are three or more (laptop, phone or tablet), it is **multi-class classification**.
- **Clustering** groups items that are similar to each other. Nobody defines the groups in advance; the model discovers them.

## Supervised or unsupervised

Regression and classification learn from **labeled data**: past examples with the right answer attached, such as old house sales with their final prices, or old emails marked spam or not spam. That makes them **supervised learning**.

Clustering works without labels. It finds structure in the data on its own, so it is **unsupervised learning**. If a scenario says there are no labels, or that the business wants to discover groups nobody has defined, think clustering.

## Other common tasks

You will also meet these tasks in scenarios:

- **Anomaly detection**: flag items that don't fit the normal pattern, such as an unusual login or a sudden spike in card spending.
- **Forecasting**: predict future values from time-series data (data ordered by time), such as daily sales. It is closely related to regression, because the output is a number.
- **Recommendation**: suggest items a user is likely to want, based on what they and similar users did before.
- **Ranking**: put results in order of relevance, such as the top answers in a search box.

These tasks often build on the three core techniques, so the same first step still applies: ask what the output looks like.

## How to decide: a two-question check

1. **Do you have labeled data?** If not, and you want to discover groups, choose clustering.
2. **If you do, what does the answer look like?**
   - A number on a scale: regression.
   - One of a fixed set of labels: classification.

Listen for the words in the question:

| Words in the scenario | Technique |
|---|---|
| how much, how many, what price, how long | Regression |
| which one, yes or no, approve or decline, is it | Classification |
| group, segment, similar, alike, no labels | Clustering |
| unusual, outlier, suspicious pattern | Anomaly detection |
| next month, future demand, over time | Forecasting |

## Worked example: three questions

Go back to the three questions from the start.

- **What will this house sell for?** The answer is a price, a number on a scale. The deciding word is *price*. Technique: **regression**.
- **Is this email spam?** There are two fixed answers, spam or not spam. The deciding words are *is this ... or not*. Technique: **binary classification**.
- **Which customers behave alike?** Nobody gave you the groups in advance. The deciding word is *alike*. Technique: **clustering**.

## Traps to watch

- **Probability scores.** A model that gives the probability that a customer will churn is still classification. A threshold turns the score into a category, churn or not churn.
- **Logistic regression.** Despite its name, logistic regression is a classification algorithm.
- **Numbers that are really categories.** A product code or a postal code is written with digits, but it is a label, not a quantity. Predicting one is classification.
- **Groups that already exist.** If the groups are already defined and labeled (gold, silver, bronze customers), putting a new customer into one is classification, not clustering.

## Try it

This is a paper exercise; you need no account.

1. Write down five questions your own team or a business you know might ask, for example "How many support tickets will we get on Monday?"
2. For each one, ask: is there labeled data?
3. For each labeled one, ask: is the answer a number or a category?
4. Write the technique next to each question, and underline the word that decided it.
5. Check each answer against the traps above, especially probability scores and groups that already exist.

Nothing was created, so there is nothing to clean up.

## Exam tips

- Find the word that describes the **output**: a number points to regression, a category to classification, discovered groups to clustering.
- "Labeled historical data" points to supervised learning (regression or classification); "no labels" or "group similar" points to clustering.
- A probability of fraud or churn is still **classification**, and logistic regression is a classifier.
- Two possible answers is binary classification; three or more is multi-class.
- Forecasting future values over time is closely related to regression, because the output is a number.

## Key terms

- **Regression**: a supervised technique that predicts a number on a scale.
- **Classification**: a supervised technique that predicts a category; binary (two classes) or multi-class (three or more).
- **Clustering**: an unsupervised technique that groups similar items without labels.
- **Labeled data**: examples that include the correct answer the model should learn.
- **Anomaly detection**: finding items that don't fit the normal pattern.
- **Forecasting**: predicting future values from time-series data.
- **Recommendation**: suggesting items a user is likely to want.
- **Ranking**: ordering results by relevance.
