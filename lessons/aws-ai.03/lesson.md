# Amazon SageMaker AI: one place for the ML lifecycle

Picture a team with a good idea for a model. Before anyone sees a prediction, they need clean data, often labels, somewhere to train, a way to serve the model, and a way to notice when it stops working. Doing this with separate tools means more set-up, more hand-offs and more places for mistakes.

Amazon SageMaker AI is the AWS service that brings these stages together. It is not one tool. It is a family of features, and each one supports a stage of the machine learning (ML) lifecycle. If you know which stage a feature belongs to, most "which feature should the team use" questions become simple.

## What it is and why it matters

SageMaker AI is a **managed** service. Managed means AWS runs the servers, storage and software for you. You choose what to run, and you pay for the resources your jobs and endpoints use while they run. Check the current pricing page for details.

There are two main ways in:

- **SageMaker AI Studio**: a web-based workspace for ML teams. Notebooks, data tools, training jobs, models and endpoints are all reachable from one place.
- **SageMaker Canvas**: a point-and-click interface for business analysts who don't write code. They can prepare data, build a model and get predictions without programming.

## How it works: a feature for each stage

The ML pipeline runs from data, through building and training, to deployment and monitoring, and then back to data when things change. Here is where each feature sits.

| Stage | SageMaker AI feature | What it does |
|---|---|---|
| Data | Data Wrangler | Explore, clean and transform data, mostly with visual steps |
| Data | Ground Truth | Label data at scale with human workers |
| Data | Feature Store | Store features once and reuse them for training and inference |
| Build and train | Built-in algorithms | Ready-made algorithms for common tasks |
| Build and train | Training jobs | Run training on managed compute |
| Build and train | Automatic model tuning | Try many hyperparameter settings and keep the best |
| Build and train | Autopilot | AutoML: builds and ranks candidate models for you |
| Build and train | JumpStart | Pre-trained and foundation models to deploy or fine-tune |
| Deploy and operate | Endpoints | Serve predictions to applications |
| Deploy and operate | Pipelines | Automate the steps as a repeatable workflow |
| Deploy and operate | Model Registry | Version models and track approval |
| Deploy and operate | Model Monitor | Watch production for drift |
| Responsible AI | Clarify | Detect bias and explain predictions |
| Responsible AI | Model Cards | Document a model's use, data, results and limits |

### Data

- **SageMaker Data Wrangler** helps you explore, clean, join and transform data, mostly through visual steps instead of code.
- **SageMaker Ground Truth** helps you label data at scale. People do the labeling (your own team or an external workforce), and the service manages the work. It can also use automated labeling to reduce the manual effort.
- **SageMaker Feature Store** keeps prepared model inputs, called **features**, in one place. Training and live predictions can then use the same values, and other teams can reuse them.

### Build and train

- **Built-in algorithms** cover common tasks such as classification and regression, so you don't start from nothing.
- A **training job** runs your code or algorithm on compute that SageMaker AI starts for you and releases when training ends.
- **Automatic model tuning** runs many training jobs with different **hyperparameters** (settings chosen before training, such as how fast the model learns) and keeps the best result.
- **SageMaker Autopilot** is **AutoML** (automated machine learning): it tries algorithms and settings for you and ranks the resulting models.
- **SageMaker JumpStart** is a catalog of pre-trained models and foundation models. You can deploy one as it is, or fine-tune it on your own data.

AWS has been bringing some of these capabilities, such as Autopilot and Data Wrangler, into Canvas. Check the current documentation for where each feature lives in the console today.

### Deploy and operate

- An **endpoint** serves a deployed model. Your application sends data to it and gets a prediction back. (Real-time, serverless, asynchronous and batch options are covered when we look at inference options.)
- **SageMaker Pipelines** turns the steps, from data preparation to training and evaluation, into a repeatable workflow.
- **SageMaker Model Registry** stores each model version with its metrics and an approval status, so you know what is in production.
- **SageMaker Model Monitor** compares live data with the training data and alerts you when they drift apart. It can watch data quality, model quality, bias drift and changes in which features matter. **Drift** means the world has changed since the model was trained.

### Responsible AI

- **SageMaker Clarify** checks for bias in the training data and in a trained model's predictions. It also explains predictions by showing which features mattered most.
- **SageMaker Model Cards** document a model: its intended use, training data, evaluation results and known limits.

## Related: AWS Glue and Glue DataBrew

Not all data preparation happens inside SageMaker AI. **AWS Glue** is a serverless service to extract, transform and move data, usually with code, and it includes a Data Catalog. **AWS Glue DataBrew** is a visual tool for cleaning and preparing data without code, aimed at analysts. Both are common upstream of ML.

## Worked example: predicting cancellations

A subscription service wants to predict which customers will cancel next month. That is a classification problem.

1. The team cleans and joins customer records with **Data Wrangler**.
2. They save the features in **Feature Store**.
3. A **training job** builds the model.
4. **Model Registry** records it as version one, waiting for approval.
5. Once approved, it is deployed to an **endpoint**.
6. **Model Monitor** watches for drift as customer behaviour changes. When drift appears, the team retrains, and the loop starts again.

## Try it

This tour only looks at the console. Browsing costs nothing, but creating a Studio domain creates resources such as storage, and deploying a model starts paid compute.

1. Sign in to the AWS console and open **Amazon SageMaker AI** in your usual Region.
2. In the left menu, find where Studio, Canvas, Ground Truth, Pipelines, Model Registry and Model Monitor appear. Menu names change, so check the current documentation if one is missing.
3. Find **JumpStart** and open one model card. Note the provider, licence and supported tasks. Do not click **Deploy**.
4. Write one line per stage: which feature supports data, training, deployment and monitoring.
5. Clean up: if the console made you create a domain, delete its apps and spaces, then its user profiles, then the domain itself (choose to delete its storage too). Follow "Delete a domain" in the current SageMaker AI documentation. You can confirm nothing is left with:

```bash
aws sagemaker list-domains --region us-east-1
```

Change the Region to the one you used. An empty `Domains` list means no domain remains.

## Exam tips

- "Label images or text with human workers" points to **Ground Truth**, not Clarify or Feature Store.
- "Detect bias" or "explain which features drove a prediction" points to **Clarify**; "alert when production data drifts" points to **Model Monitor**.
- "No-code ML for business analysts" points to **Canvas**; "AutoML" points to **Autopilot**.
- "Pre-trained or foundation models to deploy or fine-tune with full control" points to **JumpStart**.
- "Version and approve models" points to **Model Registry**; "repeatable, automated ML workflow" points to **Pipelines**.

## Key terms

- **Managed service**: AWS runs the infrastructure; you configure and use it.
- **Feature**: a prepared input value a model learns from.
- **Hyperparameter**: a setting chosen before training that shapes how a model learns.
- **AutoML**: automated selection of algorithms and settings.
- **Endpoint**: a hosted model that returns predictions on request.
- **Drift**: a change between live data and the data a model was trained on.
- **Model card**: a document describing a model's purpose, data, results and limits.
