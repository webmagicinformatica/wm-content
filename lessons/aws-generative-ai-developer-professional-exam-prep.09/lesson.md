# Lifecycle of customized models: LoRA adapters, the SageMaker Model Registry and safe rollout

A team ships version 3 of its fine-tuned support model on a Friday. By Monday, complaints show that it invents refund rules version 2 never did. Nobody is sure which endpoint runs which version, who approved it or how to go back. Training a customized model is only the start. You also need to **version** it, **approve** it, **roll it out** safely, **roll it back** fast and eventually **retire** it.

## Parameter-efficient fine-tuning: LoRA and adapters

Full fine-tuning updates every weight of a large model, which needs a lot of GPU memory and produces a full-size copy for every task. **Parameter-efficient fine-tuning (PEFT)** trains only a small set of extra weights and freezes the base model. The best-known method is **LoRA** (low-rank adaptation): small matrices added to some layers that adjust the model's behaviour.

Think of LoRA adapters as **lenses on one camera body**: you swap the lens for each job instead of buying a new camera.

- An adapter is a small fraction of the base model's size, so it is quick to train, cheap to store and fast to load.
- **Many adapters can share one base model.** On Amazon SageMaker AI, inference components let you load a base model once and serve several adapters on the same endpoint, each with its own traffic.
- Each adapter is versioned on its own, so a legal-summary adapter can move to version 4 while the support adapter stays on version 2.

## The SageMaker Model Registry

The **SageMaker Model Registry** is the catalog of record for your models:

- A **model package group** holds every version of one model, for example `support-summariser`.
- Each **model package version** records the model artifacts in Amazon S3, the inference container image, training metrics, evaluation results and any metadata you add, such as the training dataset version.
- Each version has an **approval status**: `PendingManualApproval`, `Approved` or `Rejected`.

A status change emits an **Amazon EventBridge** event. That makes approval the trigger for deployment: a reviewer (or an automated gate) sets a version to `Approved`, and a rule starts the deployment pipeline. Setting a version back to `Rejected` and redeploying the previous approved version is a clean, auditable rollback.

## Automated pipelines with quality gates

Nobody should deploy a model by hand from a notebook. A pipeline, built with **SageMaker Pipelines** or **AWS CodePipeline**, runs the same steps every time:

1. **Train** or fine-tune on a versioned dataset.
2. **Evaluate** on a fixed evaluation set: task accuracy, format errors, safety checks, latency.
3. **Register** the version in the Model Registry with its metrics.
4. **Gate**: a condition step compares the metrics with thresholds and with the current production version. Only a version that passes is registered as `PendingManualApproval` or `Approved`.
5. **Deploy** to staging, run tests, then to production.

## Safe rollout

SageMaker AI **deployment guardrails** update a real-time endpoint without a big-bang switch. They create a new fleet next to the old one (**blue/green**) and shift traffic in one of three ways:

| Mode | How traffic moves | When to use |
|---|---|---|
| All at once | Everything moves after the new fleet is healthy | Low-risk changes |
| Canary | A small share first (for example 10%), then the rest | Most model updates |
| Linear | Equal steps over time | Very cautious rollouts |

During each **baking period**, Amazon CloudWatch alarms watch error rates, latency or your own quality metrics. If an alarm fires, SageMaker AI **rolls back automatically** to the old fleet.

**Shadow testing** goes one step further: a shadow variant receives a copy of live requests, but its responses are only logged, never returned to users. You compare the two before any user sees the new model.

## Worked example

The Friday failure, done properly. The pipeline trains version 3, evaluates it, and registers it with its scores. A reviewer approves it, and EventBridge starts the deployment:

```python
import boto3

sm = boto3.client("sagemaker", region_name="us-east-1")

sm.update_model_package(ModelPackageArn="<model-package-v3-arn>", ModelApprovalStatus="Approved")

sm.update_endpoint(
    EndpointName="support-summariser",
    EndpointConfigName="support-summariser-v3",
    DeploymentConfig={
        "BlueGreenUpdatePolicy": {
            "TrafficRoutingConfiguration": {
                "Type": "CANARY",
                "CanarySize": {"Type": "CAPACITY_PERCENT", "Value": 10},
                "WaitIntervalInSeconds": 600,
            },
        },
        "AutoRollbackConfiguration": {"Alarms": [{"AlarmName": "support-summariser-errors"}]},
    },
)
```

Ten percent of capacity moves to version 3. A CloudWatch alarm on a hallucination metric from online evaluation fires during the wait, so the endpoint returns to version 2 on its own. The team sets version 3 to `Rejected`, with a note on why.

## Retiring and replacing models

Models have an end of life too. Foundation models on Amazon Bedrock move from **Active** to **Legacy** to **End-of-Life**, and a custom model built on a base model follows that base model's timeline. Keep an inventory of which applications use which model and version (Model Registry metadata and tags help), pin model IDs instead of using "latest", watch for lifecycle notices, and test the replacement with the same evaluation set well before the end-of-life date.

## Try it

1. Open **Amazon SageMaker AI** in the console (or SageMaker Studio) and find **Model registry** (labels may differ).
2. Create a model package group named `lab-registry-demo`. It costs nothing on its own.
3. Read the fields a model version records and the approval statuses.
4. Clean up: delete the `lab-registry-demo` model package group.

## Exam tips

- "Many task-specific variants of one base model, cheaply" points to **LoRA adapters** sharing a base model, not separate full fine-tunes.
- "Track versions, metrics and who approved a model" points to the **SageMaker Model Registry** and its approval status.
- "Deploy automatically only when quality thresholds pass" points to a pipeline with a **condition step** or gate.
- "Shift 10% of traffic and roll back on errors" points to **canary** deployment guardrails with **CloudWatch alarms**.
- "Test with live traffic without affecting users" points to **shadow testing**.

## Key terms

- **LoRA**: a parameter-efficient method that trains small added weights on a frozen base model.
- **Adapter**: the small set of trained weights for one task.
- **Model package group**: all versions of one model in the registry.
- **Approval status**: PendingManualApproval, Approved or Rejected.
- **Canary deployment**: sending a small share of traffic to the new version first.
- **Shadow test**: running a new version on copied traffic without returning its responses.
