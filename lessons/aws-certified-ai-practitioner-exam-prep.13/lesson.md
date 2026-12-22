# MLOps basics: experiments, repeatable pipelines, monitoring and retraining

A data scientist trains a model in a notebook, and the test results look good. The model goes live. Months later, its predictions are slowly getting worse. Nobody can say exactly which data and code produced it, and the only person who knows the steps to retrain it has moved to another team. MLOps exists to prevent this.

## What MLOps is and why it matters

**MLOps** (machine learning operations) applies DevOps practices to machine learning. DevOps practices include automation, version control, testing and monitoring. The aim is that a model moves from experiment to production reliably, and stays useful once it is there.

Machine learning needs this more than ordinary software does. A normal program behaves the same until someone changes its code. A model can get worse with no code change at all, because the world it learned from has changed.

MLOps adds five habits to an ML project:

- **Experiment tracking**: every training run records its data, code, settings and results, so you can compare runs and repeat the best one.
- **Repeatable, automated pipelines**: the steps from raw data to a trained, evaluated model run the same way every time, with no manual clicks.
- **Model versioning and approval**: each trained model is stored as a numbered version, with its metrics and an approval status.
- **Scalable systems**: training and serving run on managed infrastructure that grows with data and traffic.
- **Monitoring and retraining**: production models are watched, and retraining is a planned, normal step.

## How it works on SageMaker AI

Think of an assembly line that turns a notebook experiment into a versioned, monitored model.

| Practice | What it means | Amazon SageMaker AI feature |
|---|---|---|
| Experiment tracking | Record each run's inputs and results | Experiment tracking tools in SageMaker AI (check the current documentation, for example the managed MLflow option) |
| Repeatable pipelines | Process data, train, evaluate in a fixed, automated order | SageMaker Pipelines |
| Versioning and approval | Store each model as a version with metrics and an approval status | SageMaker Model Registry |
| Deployment | Serve predictions | SageMaker AI endpoints or batch jobs |
| Monitoring | Compare live data and predictions with a baseline | SageMaker Model Monitor |
| Retraining | Run the pipeline again when quality drops | An alarm or a schedule starts SageMaker Pipelines |

The flow is a loop:

1. **SageMaker Pipelines** runs the steps: prepare the data, train, evaluate.
2. If the model passes evaluation, the pipeline **registers** it in the **Model Registry** as a new version.
3. A person or an automated check **approves** the version, and only then is it deployed.
4. **SageMaker Model Monitor** compares live data and predictions with a **baseline** captured from the training data, and publishes metrics to Amazon CloudWatch.
5. When it detects drift, a **CloudWatch alarm** can start the pipeline again, for example through an Amazon EventBridge rule.

## Drift: why production models need watching

Model Monitor can check data quality, model quality, bias drift and feature attribution drift. Two kinds of drift are worth keeping apart:

| Data drift | Model quality drift |
|---|---|
| The inputs have changed (new customers, products, seasons) | The predictions are getting worse |
| Compared with the training baseline | Compared with real outcomes |
| No labels needed | Needs ground truth labels, which often arrive later |

**Ground truth** means the true answers, for example whether a transaction really was fraud. Model Monitor detects and reports drift. It does not fix the model: retraining does that.

## Technical debt in ML

**Technical debt** is the cost of shortcuts that are cheap now and expensive later. ML projects collect it quickly:

- **Hidden data dependencies**: the model quietly relies on a table or a data feed. Someone changes it, and predictions break with no error message.
- **Manual steps**: retraining depends on one person running notebook cells in the right order, so it doesn't happen reliably.
- **Untracked versions**: nobody can say which data and code produced the model that is live right now.

Experiment tracking, pipelines and a model registry pay this debt down.

## A production readiness checklist

Before a model goes live, check that:

- the data, code and model are **versioned**;
- the pipeline can **rebuild** the model from scratch, end to end;
- the model was **approved**, with its evaluation metrics recorded;
- it runs on infrastructure that **scales** with traffic;
- **monitoring** is switched on, with a clear owner and a retraining plan.

## Worked example: Asha's demand forecast

Asha's online shop forecasts daily demand for each product with a model served from a SageMaker AI endpoint.

1. Model Monitor runs a scheduled check on the new sales data.
2. During a holiday season, order patterns shift, and the check reports data drift.
3. The drift metric crosses a threshold, so a CloudWatch alarm fires and, through an EventBridge rule, starts the retraining pipeline.
4. SageMaker Pipelines trains on recent data, evaluates the result and registers version 4 in the Model Registry, pending approval.
5. A reviewer compares version 4's metrics with the live version, approves it, and it is deployed.

No one had to remember the steps. If version 4 misbehaves, the registry shows exactly which version to roll back to.

## Try it

This exercise creates nothing that costs money.

1. Sign in to the AWS console, set the Region to US East (N. Virginia) us-east-1 and open Amazon SageMaker AI.
2. Find where Pipelines, the Model Registry and Model Monitor live. Some of these open inside SageMaker Studio. Menus change, so if a name has moved, use the console search or check the current documentation. If the console asks you to create a domain, stop there: this exercise doesn't need one.
3. Pick a model idea (for example a delivery-time predictor) and write one line for each checklist item above saying how you would meet it.
4. Clean up: nothing was created, so there is nothing to delete.

## Exam tips

- Match the clue to the feature: "repeatable, automated workflow" points to **SageMaker Pipelines**; "version, catalog and approve models" to the **Model Registry**; "detect drift in production" to **SageMaker Model Monitor**.
- Model Monitor detects drift; it doesn't retrain. Retraining is the pipeline running again.
- Data drift is about changed inputs; model quality drift needs ground truth labels to measure.
- Watch for distractors: SageMaker Ground Truth labels data and SageMaker Canvas is no-code ML. Neither monitors a live model.
- You are expected to know what MLOps is for, not to build pipelines yourself.

## Key terms

- **MLOps**: DevOps practices applied to machine learning.
- **Experiment tracking**: recording each training run's inputs and results.
- **SageMaker Pipelines**: automated, repeatable ML workflows.
- **Model Registry**: versioned catalog of models with approval status.
- **SageMaker Model Monitor**: checks live data and predictions against a baseline.
- **Data drift**: production inputs differ from the training data.
- **Model quality drift**: predictions get worse compared with real outcomes.
- **Technical debt**: shortcuts that cost more to fix later than they saved.
