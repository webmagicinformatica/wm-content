# Lab: Train, evaluate and serve a model with BigQuery ML and register it in Agent Platform

**Goal:** walk through the ML lifecycle where the data already lives. You train a regression model with SQL in BigQuery ML, evaluate it, use it for batch predictions, and register it in the Agent Platform Model Registry so an MLOps team can find, version and deploy it. This is the simplest end-to-end path an architect can recommend when data is in BigQuery and the team knows SQL.

**Where and cost:** your `pca-lab` project, in the BigQuery console and Cloud Shell. About 25 minutes. The BigQuery free tier includes 10 GiB a month of model training data processed for this model type and 1 TiB of queries; the dataset here is a few kilobytes, so it normally costs nothing. Registering a model costs nothing; you don't deploy it to an endpoint.

**Before you start:** watch the lesson "End-to-end ML on Agent Platform: pipelines, data integration and MLOps". Continue in the project from the first lab. Lab 07-1 enabled the Agent Platform API; step 1 enables it again in case you skipped that lab.

## Step 1: Create a dataset and look at the data

1. In Cloud Shell, create a dataset in the `US` multi-region, where the public sample data lives:

   ```bash
   gcloud services enable aiplatform.googleapis.com
   export PROJECT_ID=$(gcloud config get-value project)
   bq --location=US mk --dataset ${PROJECT_ID}:pca_ml
   ```

2. Look at the public penguins table. You will predict a penguin's body mass from its species, island, sex and measurements:

   ```bash
   bq query --use_legacy_sql=false \
     'SELECT * FROM `bigquery-public-data.ml_datasets.penguins` LIMIT 5'
   ```

   You see columns such as `species`, `island`, `culmen_length_mm`, `flipper_length_mm`, `body_mass_g` and `sex`.

## Step 2: Train the model

Open **BigQuery** in the console and run this in a new query tab. It trains a linear regression, keeps 20% of rows aside for evaluation, and registers the model in the Agent Platform Model Registry:

```sql
CREATE OR REPLACE MODEL `pca_ml.penguin_mass`
OPTIONS (
  model_type = 'linear_reg',
  input_label_cols = ['body_mass_g'],
  data_split_method = 'RANDOM',
  data_split_eval_fraction = 0.2,
  model_registry = 'VERTEX_AI',
  vertex_ai_model_version_aliases = ['experimental']
) AS
SELECT *
FROM `bigquery-public-data.ml_datasets.penguins`
WHERE body_mass_g IS NOT NULL;
```

Training takes one or two minutes. When it finishes, `penguin_mass` appears under `pca_ml` in the explorer. Open it: the **Details** tab shows the model type and options, and the **Evaluation** tab shows the metrics. A small linear regression is solved in one pass, so the **Training** tab shows a single iteration.

**CLI alternative:** paste the same statement into `bq query --use_legacy_sql=false '...'`.

## Step 3: Evaluate the model

Run:

```sql
SELECT mean_absolute_error, r2_score
FROM ML.EVALUATE(MODEL `pca_ml.penguin_mass`);
```

You get one row. `mean_absolute_error` is about 300 grams and `r2_score` is around 0.8 to 0.9: the model explains most of the variation in body mass. Your exact numbers differ because the split is random.

Ask yourself the architect's question: is an error of about 300 g good enough for the business use? The metric only means something next to a requirement.

## Step 4: Make batch predictions

Predict the mass of three penguins whose mass you "don't know":

```sql
SELECT species, island, sex, flipper_length_mm,
       ROUND(predicted_body_mass_g) AS predicted_g, body_mass_g AS actual_g
FROM ML.PREDICT(
  MODEL `pca_ml.penguin_mass`,
  (SELECT * FROM `bigquery-public-data.ml_datasets.penguins`
   WHERE body_mass_g IS NOT NULL LIMIT 3));
```

Each row shows a predicted and an actual mass, usually a few hundred grams apart. Batch prediction in SQL is often all a reporting use case needs: no serving infrastructure at all.

## Step 5: Find the model in the Agent Platform Model Registry

1. In the console, open **Agent Platform > Model Registry** (search for "Model Registry"). Choose region `us-central1` if asked; BigQuery ML models from the `US` multi-region are listed there.
2. Find `penguin_mass`. Its source is BigQuery, and version 1 has the alias `experimental`.

   **CLI alternative:**

   ```bash
   gcloud ai models list --region=us-central1 --filter="displayName=penguin_mass"
   ```

   The output lists the model with its id.

3. Note what the registry gives the team: one place to see versions and aliases, compare evaluations, and, when online predictions are needed, deploy a version to an endpoint. You don't deploy here, because an endpoint bills by the hour.

4. Write two lines for your notes: when BigQuery ML is enough (tabular data already in BigQuery, SQL skills, batch scoring) and when you would move to custom training with Agent Platform Pipelines (custom code, large unstructured data, repeatable multi-step workflows with approvals).

## Check your work

- `ML.EVALUATE` returns a row with `mean_absolute_error` and `r2_score`.
- `ML.PREDICT` returns predicted masses next to actual ones.
- The Model Registry lists `penguin_mass` with the alias `experimental`.

## Clean up

Deleting the BigQuery model also removes it from the Model Registry. Delete the dataset with everything in it:

```bash
bq rm -r -f pca_ml
```

Check after a minute that `gcloud ai models list --region=us-central1 --filter="displayName=penguin_mass"` prints `Listed 0 items.` If it is still listed, wait a few minutes: the registry entry is removed automatically when the BigQuery model is deleted.

## Troubleshooting

- **`Not found: Dataset ... was not found in location US`.** Create the dataset with `--location=US`; the model must be in the same location as the training data.
- **An error about `model_registry` or the Agent Platform API.** Enable `aiplatform.googleapis.com` and run the `CREATE MODEL` again. To skip registration, remove the two `model_registry` and `vertex_ai_model_version_aliases` lines.
- **The model isn't in the Model Registry.** Check the region selector on the Model Registry page and try `us-central1`.
