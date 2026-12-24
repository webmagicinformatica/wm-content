# BigQuery ML: machine learning with SQL

A subscription business wants to know which customers are likely to cancel next month, so its team can call them
first. The data is already in BigQuery, and the analytics team knows SQL very well, but nobody has trained a machine
learning model before. The usual route, exporting data, learning a new language and setting up a separate platform,
would take months. With **BigQuery ML**, the same analysts can build and use a model with a few SQL statements, in the
place where the data already lives. This lesson explains what BigQuery ML does and why it helps a business.

## What BigQuery ML is

**BigQuery ML** lets you **create, train, evaluate and run machine learning models using SQL** statements inside
BigQuery.

- **No data movement**: the data stays in the warehouse, which saves time and keeps it under the same security and
  governance controls.
- **No new language**: analysts who know SQL can experiment with machine learning.
- **Fast experiments**: try an idea on your own data in hours rather than months.

## How it works, in three statements

```sql
-- 1. Train a model on past customers
CREATE OR REPLACE MODEL `my_dataset.churn_model`
OPTIONS (model_type = 'logistic_reg', input_label_cols = ['churned']) AS
SELECT plan, months_active, support_tickets, churned
FROM `my_dataset.customers_history`;

-- 2. Check how good it is
SELECT * FROM ML.EVALUATE(MODEL `my_dataset.churn_model`);

-- 3. Score current customers
SELECT customer_id, predicted_churned, predicted_churned_probs
FROM ML.PREDICT(MODEL `my_dataset.churn_model`,
  (SELECT customer_id, plan, months_active, support_tickets FROM `my_dataset.customers_current`));
```

**CREATE MODEL** trains the model on historical data where the outcome is known. **ML.EVALUATE** reports how accurate
it is. **ML.PREDICT** adds predictions to new rows.

## Model types

- **Regression**: predict a number, such as next month's spend.
- **Classification**: predict a category, such as "will cancel" or "won't cancel" (logistic regression is a common
  choice).
- **Clustering**: group similar customers into segments without predefined labels (k-means).
- **Time-series forecasting**: forecast values over time, such as daily demand.
- **Generative AI**: call **Gemini** and other models from SQL for text tasks, such as summarising reviews or
  classifying their sentiment.

Check the current documentation for the full list of supported models.

## Why this matters to a business

Machine learning often stalls because the people who understand the data and the business are not the people who can
build models. BigQuery ML closes part of that gap. Analysts who already know the data can test whether a prediction is
useful before anyone invests in a larger project. Many simple, useful models, such as a churn score or a demand
forecast, never need more than this. When a model proves its value and needs more, the work moves to a data science
team with a clear result to build on. Because the data stays in BigQuery, the same access controls, audit logs and
governance apply to the model as to the data.

## Typical business uses

| Use | Model type |
|---|---|
| Churn prediction | Classification |
| Demand forecasting | Time-series forecasting |
| Customer segmentation | Clustering |
| Sentiment of reviews | Gemini through SQL |

## Where it fits

BigQuery ML is ideal for **fast experiments and many everyday models** built by analysts on data already in BigQuery.
For **complex, custom models**, specialised training or advanced operations, data science teams use **Gemini Enterprise
Agent Platform**, and BigQuery ML models can be registered there for deployment and monitoring.

## A worked example

1. Analysts train a classification model on two years of customer history, where they know who cancelled.
2. They evaluate it and check it is accurate enough to be useful.
3. Every week, a scheduled query scores current customers with ML.PREDICT.
4. The highest-risk customers appear in a Looker dashboard for the retention team, who call them first.

No data left BigQuery, and no new tools or languages were needed.

## Try it

1. In the BigQuery sandbox, open the BigQuery ML documentation's getting-started tutorial.
2. Follow it to create a simple model on a public dataset, then run ML.EVALUATE and ML.PREDICT.
3. Clean up: delete the model and any dataset you created.

## Exam tips

- **BigQuery ML** = create and run **ML models with SQL** inside BigQuery.
- Benefits: **no data movement**, **no new language**, **fast experiments** by analysts.
- Typical uses: **churn, forecasting, segmentation, sentiment**.
- For complex custom models, the next step is **Agent Platform**.

## Key terms

- **SQL**: the standard language for querying data in tables.
- **Classification**: predicting a category.
- **Regression**: predicting a number.
- **Clustering**: grouping similar items without labels.
- **Churn**: customers cancelling or leaving.
