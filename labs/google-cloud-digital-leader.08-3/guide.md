# Lab: Train, test and explain a model with SQL in BigQuery ML

**Goal:** train a machine learning model with a SQL statement in BigQuery ML, check how accurate it is, use it to predict, and see which inputs drove each prediction.

**Where and cost:** your own Google Cloud project with the free trial or billing, in BigQuery in the Google Cloud console. The training table has about 350 rows, so training and queries process well under a megabyte, inside BigQuery's free monthly allowances. About 30 minutes.

**Before you start**

- Use the trial project and `cdl-labs` budget from the lab "Use pre-trained AI APIs for images and text". If you don't have them yet, follow its **Create a project and a budget** steps first.
- The data is the public table `bigquery-public-data.ml_datasets.penguins`: measurements of penguins of three species. Each species is a **label** the model will learn to predict from the **features** (island, bill size, flipper length, body mass and sex).

## Create a dataset for your model

1. Open **BigQuery** in the console. In the **Explorer**, select the three-dot menu next to your project ID > **Create dataset**.
2. **Dataset ID:** `cdl_ml`. **Location type:** **Multi-region**, **US** (the public table is in the US). Select **Create dataset**.

## Look at the data

Open a new query tab, paste and **Run**:

```sql
SELECT species, island, culmen_length_mm, culmen_depth_mm, flipper_length_mm, body_mass_g, sex
FROM `bigquery-public-data.ml_datasets.penguins`
LIMIT 10;
```

Note the three species names in the `species` column. "Culmen" is the bill.

## Write a rule first

Before using ML, try a hand-written rule: "penguins with flippers longer than 205 mm are Gentoo".

```sql
SELECT
  COUNTIF((flipper_length_mm > 205) = STARTS_WITH(species, 'Gentoo')) / COUNT(*) AS rule_accuracy
FROM `bigquery-public-data.ml_datasets.penguins`
WHERE flipper_length_mm IS NOT NULL;
```

The rule is right most of the time for Gentoo, but it says nothing about the other two species. Writing and maintaining rules for every case is what ML replaces.

## Train the model

```sql
CREATE OR REPLACE MODEL `cdl_ml.penguin_species`
OPTIONS (model_type = 'logistic_reg', input_label_cols = ['species'],
         data_split_method = 'RANDOM', data_split_eval_fraction = 0.2) AS
SELECT species, island, culmen_length_mm, culmen_depth_mm, flipper_length_mm, body_mass_g, sex
FROM `bigquery-public-data.ml_datasets.penguins`
WHERE species IS NOT NULL;
```

Training takes a minute or two. When it finishes, a `penguin_species` model appears under `cdl_ml` in the Explorer. Open it and look at the **Training** and **Evaluation** tabs.

## Check how good it is

```sql
SELECT * FROM ML.EVALUATE(MODEL `cdl_ml.penguin_species`);
```

You get one row with `precision`, `recall`, `accuracy` and other metrics between 0 and 1. The `data_split_*` options told BigQuery ML to hold back a random 20% of the rows during training and measure the model on them, so the score is for penguins it has never seen. (Without them, BigQuery ML only holds rows back from tables of 500 rows or more, and would score the model on its own training data.) Write down the accuracy and compare it with your rule.

## Predict

```sql
SELECT predicted_species, species, island, flipper_length_mm, body_mass_g
FROM ML.PREDICT(MODEL `cdl_ml.penguin_species`,
  (SELECT * FROM `bigquery-public-data.ml_datasets.penguins` WHERE species IS NOT NULL LIMIT 10));
```

Compare `predicted_species` with the real `species` on each row.

## Explain the predictions

```sql
SELECT predicted_species, top_feature_attributions
FROM ML.EXPLAIN_PREDICT(MODEL `cdl_ml.penguin_species`,
  (SELECT * FROM `bigquery-public-data.ml_datasets.penguins` WHERE species IS NOT NULL LIMIT 5),
  STRUCT(3 AS top_k_features));
```

For each row, `top_feature_attributions` lists the three features that pushed the prediction most, with an `attribution` value each. This is **explainable AI**: you can show a reviewer why the model made a decision.

## Write three lines

1. Who in a business could build this model, and why BigQuery ML helps them (analysts who know SQL, data stays in BigQuery).
2. The model's accuracy compared with the rule, and what that says about when ML is worth it.
3. One business decision where seeing the top features would matter (for example explaining a declined loan).

## Check your work

You created the `cdl_ml` dataset, trained `penguin_species`, ran `ML.EVALUATE`, `ML.PREDICT` and `ML.EXPLAIN_PREDICT`, and wrote the three lines.

## Clean up

Delete the dataset and the model inside it: in the Explorer, select the three-dot menu next to `cdl_ml` > **Delete**, type `delete` and confirm. Or in Cloud Shell:

```bash
bq rm -r -f -d cdl_ml
```

Keep the project and its budget for the next labs, or shut it down if you made it only for this lab.

## Troubleshooting

- **"Dataset cdl_ml was not found in location …":** the dataset must be in the **US** multi-region, like the public table. Delete it and create it again in **US**.
- **"BigQuery ML is not available" or an edition error:** make sure the project uses on-demand pricing (the default for a new trial project) and has billing linked.
- **`EXPLAIN_PREDICT` gives an error about columns:** pass the same feature columns you trained on; `SELECT *` from the public table works.
