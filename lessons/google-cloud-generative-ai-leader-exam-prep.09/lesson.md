# The ML lifecycle on Google Cloud: from data to a managed model

A retailer builds a model that predicts which products will run out of stock next week. It works well in the first month. By the third month, its predictions are getting worse, and nobody noticed until shelves were empty. The model was fine; the world changed. That is why machine learning is treated as a **lifecycle**, not a one-off project.

The machine learning (ML) lifecycle has five stages: **data ingestion, data preparation, model training, model deployment and model management**. The exam expects you to name each stage and the Google Cloud tools used there.

## 1. Data ingestion

**Ingestion** means bringing data in from where it is created to where it can be used.

- **Cloud Storage**: object storage for files of any kind, such as images, PDFs, logs and exports.
- **BigQuery**: Google Cloud's data warehouse for analytics data in tables.
- **Pub/Sub**: a messaging service for streams of events that arrive continuously, such as till transactions or sensor readings.

## 2. Data preparation

Raw data is rarely ready. **Preparation** means cleaning it (removing errors and duplicates), labeling it (adding the right answers to examples) and transforming it into the shape a model needs.

- **BigQuery**: clean and transform table data with SQL queries.
- **Dataflow**: a managed service that processes large batch or streaming data pipelines.
- **Dataproc**: managed Spark and Hadoop clusters, for teams that already use those open-source tools.
- **Data labeling**: people add tags to examples, such as "damaged" on a photo.
- **Agent Platform Feature Store**: stores and serves **features**, the prepared input values a model uses (for example "average weekly sales of this product"), so training and live predictions use the same values.

## 3. Model training

**Training** is where the model learns patterns from the prepared data. On **Gemini Enterprise Agent Platform** (formerly Vertex AI), Google Cloud's unified AI platform, you have two main routes:

- **Agent Platform AutoML**: you provide labeled data and the platform trains a model with little or no code.
- **Custom training**: data scientists write their own training code in any framework and run it on managed **GPUs** or **TPUs** (Google's own AI chips).

AutoML suits a team with good data but few data scientists. Custom training suits a team that needs full control.

For gen AI, there is a third route: **tuning** an existing foundation model on your examples, rather than training one from scratch.

## 4. Model deployment

**Deployment** makes the trained model available to applications.

- **Online predictions**: the model sits behind an **endpoint** (a web address an application calls) and answers each request within moments. Use it when a person or system is waiting, such as a product recommendation on a web page.
- **Batch predictions**: the model scores a large set of records in one job. Use it when nobody is waiting, such as forecasting stock for every store overnight.

## 5. Model management

Once live, a model has to be looked after. This is often called **MLOps** (machine learning operations): applying good engineering habits to models.

- **Model Registry**: keeps track of model **versions**, so you know which one is live and can roll back. Without versions, you can't tell which model gave a bad answer, or go back to the last good one.
- **Model Monitoring**: watches for **drift**, when live data starts to differ from the training data and quality falls.
- **Agent Platform Pipelines**: automates the steps (prepare, train, evaluate, deploy) so they can be repeated reliably.

Management feeds back into ingestion: new data arrives, the model is retrained, and the cycle starts again.

## Gen AI and the lifecycle

With gen AI, many teams skip training. They start from a foundation model in **Model Garden**, Google Cloud's catalogue of Google, partner and open models, and adapt it with prompts, grounding or tuning. The same lifecycle thinking still applies: the grounding data must be ingested and prepared, the solution is deployed, and quality is monitored and versioned over time. Even when you never train a model yourself, you still own the data going in and the quality coming out.

## A worked example

The retailer's stock model on Google Cloud:

| Stage | What happens | Tools |
|---|---|---|
| Ingest | Till transactions stream in; supplier files arrive | Pub/Sub, Cloud Storage, BigQuery |
| Prepare | Clean sales, build "weekly sales" features | BigQuery, Dataflow, Feature Store |
| Train | Train a forecasting model | Agent Platform AutoML |
| Deploy | Forecast every store each night | Batch predictions |
| Manage | Track versions, watch for drift, retrain | Model Registry, Model Monitoring, Pipelines |

When Model Monitoring flags drift, the pipeline retrains the model on recent data, and the new version is registered and deployed.

## Try it

1. Draw five boxes in a circle: ingest, prepare, train, deploy, manage.
2. Pick a prediction your own organisation might want, such as late payments or busy days.
3. Under each box, write what would happen at that stage and one Google Cloud tool from this page.
4. Mark which stage you think would take longest. For most teams, it is preparation.

## Exam tips

- Learn the five stages in order: ingestion, preparation, training, deployment, management.
- Streaming events: **Pub/Sub**. Large data processing: **Dataflow**. Existing Spark or Hadoop: **Dataproc**.
- Little code: **AutoML**. Any framework: **custom training**.
- Versions: **Model Registry**. Drift: **Model Monitoring**. Automation: **Pipelines**.
- Gen AI often starts from **Model Garden** instead of training, but the lifecycle still applies.

## Key terms

- **ML lifecycle**: the repeating stages from data to a managed model.
- **Feature**: a prepared input value a model uses.
- **Endpoint**: an address an application calls to get online predictions.
- **Batch prediction**: scoring many records in one job.
- **Drift**: when live data changes so the model's quality falls.
- **MLOps**: engineering practices for running models reliably.
