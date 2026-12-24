# Data quality for AI: completeness, uniqueness, timeliness, validity, accuracy and consistency

An online grocer trains a model to predict which customers will stop ordering. The model looks impressive in testing,
then performs badly in real life. The cause isn't the model. A third of customer records have no postcode, many
customers appear twice, the order data is three weeks old, and "cancelled" means different things in two systems.
The model learned from flawed data, so it learned the wrong lessons. This lesson explains why AI depends on
high-quality data and the six dimensions used to measure it.

## Garbage in, garbage out

Machine learning models learn patterns from the data they are given; generative AI answers are grounded in the data
they are connected to. If that data is missing, duplicated, out of date or wrong, the model's predictions and answers
will be too. Poor data can also carry **bias**: if some groups are under-represented or recorded badly, the model will
treat them unfairly.

Improving a model rarely fixes bad data. Fixing the data usually improves the model.

## The six dimensions

| Dimension | Question it asks | Problem example |
|---|---|---|
| **Completeness** | Is all the needed data there? | A third of records have no postcode |
| **Uniqueness** | Is each thing recorded only once? | The same customer appears twice under two emails |
| **Timeliness** | Is the data up to date for the decision? | Order data is three weeks old |
| **Validity** | Do values follow the rules and formats? | A date of birth in the future; a postcode with letters where digits belong |
| **Accuracy** | Do values match reality? | A customer's address is a place they left years ago |
| **Consistency** | Is the same fact the same everywhere? | "Cancelled" means one thing in billing and another in delivery |

Validity and accuracy are easy to confuse. A value can be **valid but inaccurate**: a correctly formatted phone number
that belongs to someone else. Validity checks the form; accuracy checks the truth.

## Making quality ongoing

Data quality is not a one-time clean-up. New data arrives every day, and systems change.

- **Owners**: each important dataset has someone accountable for its quality.
- **Rules**: agree what "good" means for each dimension, such as "postcode present in 98% of records".
- **Automated checks**: test data as it arrives and alert when quality drops. On Google Cloud, **Dataplex Universal Catalog** data
  quality scans can check BigQuery tables against rules like these.
- **Fix at the source**: correct the form or process that creates bad data, not only the copy in the warehouse.

## Why leaders should care

Data readiness is often the longest part of an AI project. Teams that skip it find out late, after a model fails in
production. Funding data quality early, as part of the project and not an afterthought, is one of the most useful
things a leader can do for AI.

## A worked example

The grocer's fixes:

1. **Completeness**: postcode becomes a required field in the sign-up form.
2. **Uniqueness**: customer records are matched and merged.
3. **Timeliness**: order data now arrives daily instead of monthly.
4. **Validity**: rules reject impossible dates.
5. **Accuracy**: customers are asked to confirm their address at checkout.
6. **Consistency**: one definition of "cancelled" is agreed and used in both systems.

The retrained model performs far closer to its test results.

## Try it

1. Open any spreadsheet you use regularly.
2. Look for one example of each of the six problems: a blank, a duplicate, an old value, a wrongly formatted value, a
   value you know is wrong, and a value that disagrees with another source.
3. Write one rule that would prevent the most common problem.

## Exam tips

- Learn the six dimensions: **completeness, uniqueness, timeliness, validity, accuracy, consistency**.
- A scenario describing **duplicates** points to uniqueness; **old data** to timeliness; **wrong format** to validity;
  **same fact differs between systems** to consistency.
- High-quality data is essential for **accurate and fair AI**.

## Key terms

- **Data quality**: how fit data is for its intended use.
- **Completeness**: no needed values missing.
- **Uniqueness**: no duplicate records.
- **Timeliness**: data is current enough for the decision.
- **Validity**: values follow agreed rules and formats.
- **Accuracy**: values match reality.
- **Consistency**: the same fact matches across systems.
