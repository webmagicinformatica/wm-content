# End-to-end ML on Agent Platform: pipelines, data integration and MLOps

A data science team trains a demand forecasting model in a notebook. It works, and the business loves it. Three months later the forecasts drift, nobody remembers which data version trained the live model, and retraining means someone rerunning cells by hand. The model was fine; the lifecycle around it wasn't. **MLOps** on **Gemini Enterprise Agent Platform** (formerly Vertex AI) turns one-off experiments into a repeatable, monitored system.

## The ML lifecycle

1. **Data:** collect, clean and prepare features.
2. **Training:** fit a model.
3. **Evaluation:** check it against a baseline and fairness or quality thresholds.
4. **Deployment:** serve it online or in batches.
5. **Monitoring:** watch for skew, drift and errors.
6. **Retraining:** repeat when data changes or quality drops.

## Agent Platform Pipelines

**Agent Platform Pipelines** runs ML workflows defined with the **Kubeflow Pipelines** SDK or **TensorFlow Extended (TFX)**:

- Each step (prepare, train, evaluate, deploy) is a **component** running in a container.
- Runs are **reproducible** and can be **scheduled** or triggered by events, such as new data.
- **ML Metadata** records each run's inputs, parameters and outputs, so you get **lineage**: which data and code produced which model.
- Serverless: you don't manage a cluster.

## Preparing for data integration

- **BigQuery** is the usual source for structured training data; queries can feed training directly.
- **Dataflow** prepares large or streaming data, such as joining events and computing features.
- **Feature Store** (on BigQuery) keeps features consistent between training and online serving, so the model sees the same definitions in both.
- **Managed datasets** hold labelled image, text or tabular data for training.
- Images and files live in **Cloud Storage**.

## Training options

| Option | When |
|---|---|
| **AutoML** | Tabular, image or video tasks where you want a good model with little ML code (for text tasks, prompt or tune a Gemini model) |
| **Custom training jobs** | Your own code in TensorFlow, PyTorch, scikit-learn or XGBoost, with chosen machine types and accelerators |
| **Tuning foundation models** | Adapting a model such as Gemini to your task with your examples |

**Hyperparameter tuning** jobs search for the best settings automatically.

## Registry, deployment and prediction

- **Model Registry** stores versions of each model, with aliases such as `default` or `champion`, and links to their evaluations.
- **Endpoints** serve **online predictions** with autoscaling; you can split traffic between versions for a canary.
- **Batch prediction** scores large datasets in BigQuery or Cloud Storage when nobody is waiting.

## Monitoring

- **Training-serving skew:** production inputs differ from training data.
- **Prediction drift:** production inputs change over time.
- **Model monitoring** compares distributions and alerts when they move past thresholds; alerts can trigger a retraining pipeline.
- **Continuous evaluation:** compare predictions with real outcomes once they're known.

## Cost and governance

- **Labels** on pipelines, jobs and endpoints for cost reporting.
- A dedicated **service account per pipeline** with least privilege.
- **VPC Service Controls** around BigQuery, Cloud Storage and Agent Platform to keep training data inside a perimeter.
- **CMEK** where keys must be controlled.

## Worked example

A retailer's demand forecast:

1. Sales data lands in BigQuery daily; Dataflow builds weekly features into Feature Store.
2. A pipeline scheduled every Sunday trains a custom model, evaluates it against the current champion, and registers it.
3. If it wins, it's deployed to the endpoint with 10% of traffic, then promoted.
4. Model monitoring watches for drift and starts the pipeline early if a threshold is crossed.

## Try it

1. Enable the API: `gcloud services enable aiplatform.googleapis.com`
2. List custom training jobs in a region (empty in a new project): `gcloud ai custom-jobs list --region=us-central1`
3. In the console, open **Pipelines** and look at a template from the template gallery. Nothing to clean up.

## Exam tips

- Reproducible, scheduled ML workflows with lineage: Agent Platform Pipelines.
- Same features in training and serving: Feature Store.
- Little ML expertise, standard tabular, image or video task: AutoML. Text tasks: prompt or tune Gemini.
- Inputs changing in production: model monitoring for skew and drift, with retraining.
- Large offline scoring: batch prediction.

## Key terms

- **MLOps:** practices that apply DevOps ideas to ML.
- **Lineage:** the record of which data and code produced a model.
- **Skew:** difference between training and serving data.
- **Drift:** change in serving data over time.
