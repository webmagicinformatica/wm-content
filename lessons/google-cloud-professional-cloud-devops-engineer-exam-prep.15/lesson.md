# Pipelines for infrastructure and ML workloads

Your application has tests, reviews and a careful rollout. Meanwhile, someone changes a firewall rule by running `terraform apply` from their laptop, and a data scientist copies a newly trained model straight to production because "the accuracy looked fine". Infrastructure and machine learning (ML) models change production just as much as code does, so they need pipelines with gates too.

## The same idea, three kinds of change

Every pipeline follows one pattern: **propose, check, review, promote**. What changes is what you check.

| Workload | What changes | Main checks |
|---|---|---|
| Application | Code | Unit and integration tests, scans |
| Infrastructure | Terraform configuration | Format, validate, plan, policy checks on the plan |
| ML model | Data, training code and the model | Data validation, model evaluation, serving tests |

## Infrastructure pipelines

A Terraform pipeline usually has two triggers:

1. **On a pull request**: run `terraform fmt -check`, `terraform init`, `terraform validate` and `terraform plan`. Post the plan where reviewers can read it, so they review the actual changes, not only the code.
2. **On merge to `main`**: run `plan` again and then `apply`, from the pipeline only. People never apply from their laptops.

Add a **policy check on the plan**. Convert the plan to JSON with `terraform show -json` and test it against your organization's rules, for example with `gcloud beta terraform vet` and a policy library, or with Open Policy Agent. A plan that creates a public bucket or a resource in a forbidden region then fails before anyone applies it.

Other good practices:

- Keep state in a Cloud Storage backend with versioning, which also locks the state during a run.
- Use two service accounts: one for plan that can only read, and one for apply that can change resources and runs only on `main`.
- Keep changes small. A plan with three changes gets a real review; a plan with three hundred does not.

```yaml
steps:
  - id: fmt
    name: hashicorp/terraform:1.17.3
    args: ["fmt", "-check", "-recursive"]
  - id: init
    name: hashicorp/terraform:1.17.3
    args: ["init", "-input=false"]
  - id: validate
    name: hashicorp/terraform:1.17.3
    args: ["validate"]
  - id: plan
    name: hashicorp/terraform:1.17.3
    args: ["plan", "-input=false", "-out=tfplan"]
options:
  logging: CLOUD_LOGGING_ONLY
```

Pin the Terraform version your team uses (1.17.3 was current when this was written; check the latest release). Each step fails the build on a problem, so a badly formatted or invalid configuration never reaches the plan.

### Infrastructure Manager previews

If you use **Infrastructure Manager**, Google's managed service that runs Terraform for you, the equivalent of a plan is a **preview**. A pull request pipeline creates a preview of the deployment (`gcloud infra-manager previews create`), reviewers read its result, and the merge pipeline applies the deployment. Infrastructure Manager keeps the state and a revision history for you. Check the current documentation for the exact flags.

## ML pipelines

An ML system has more moving parts: the data, the training code, the trained model and the serving setup. **Vertex AI Pipelines** runs ML workflows as a series of steps, written with the Kubeflow Pipelines SDK. Vertex AI is now part of Gemini Enterprise Agent Platform, so the console may show the newer name; check the current documentation.

A typical training pipeline:

1. **Validate the data**: check the schema, missing values and whether the distribution has shifted from what the model was trained on.
2. **Train** the model.
3. **Evaluate** it on held-out data, the data the model never saw during training.
4. **Gate**: compare the new model's metrics with a fixed threshold and with the model in production. If it isn't better, the pipeline stops.
5. **Register** the passing model as a new version in the **Model Registry**, which keeps versions, their metrics and aliases.
6. **Deploy** it to an endpoint, ideally as a canary that takes a small share of traffic first.

### Continuous training and continuous delivery

- **Continuous training (CT)** reruns the training pipeline automatically, on a schedule, when new data arrives or when monitoring detects drift. Its output is a new model version.
- **Continuous delivery (CD) of the model** moves a registered version through staging and production with the same gates and approvals as an application.
- **CI/CD of the pipeline itself** tests and deploys the training code and pipeline definition, like any other code.

## Success metrics from ML telemetry

An evaluation gate before deployment is not enough. After a rollout, ML telemetry tells you whether to continue:

- **Quality**: accuracy, precision or a business metric, compared with the previous model.
- **Drift and skew**: model monitoring compares live prediction inputs with the training data.
- **Latency and errors**: serving latency and error rate, as for any service.

Agree on thresholds before the rollout. For example, roll back if latency rises above the agreed limit or if accuracy on labelled live data falls below the old model's.

## Worked example

A bank retrains a fraud model weekly. The pipeline validates the new week's data, trains, and evaluates on held-out data. The gate requires recall at least as good as the production model and stable precision. A passing model is registered and deployed to 10% of traffic. After a day, if latency and the fraud catch rate stay within limits, it receives all traffic; if not, the previous version is restored.

## Try it

You only read here; nothing is created.

1. In any Terraform folder you have, run `terraform fmt -check -recursive` and `terraform validate`, and note which of them would fail a pipeline.
2. Run `terraform plan -out=tfplan`, then `terraform show -json tfplan > plan.json` and look at the `resource_changes` list: this is what a policy check reads.
3. Write down three thresholds you would use as an evaluation gate for a model you know.
4. Clean up: delete `tfplan` and `plan.json`.

## Exam tips

- "Review infrastructure changes before they happen" points to plan (or an Infrastructure Manager preview) on pull request and apply on merge.
- "Enforce organization rules on Terraform changes" points to policy checks against the plan, before apply.
- "Only promote a model that beats the current one" points to an evaluation gate in the pipeline, then the Model Registry.
- "Retrain automatically when data changes" is continuous training; promoting a version through environments is continuous delivery.
- Rollout decisions for models use telemetry: quality, drift and latency thresholds agreed in advance.

## Key terms

- **Plan**: Terraform's list of the changes it would make.
- **Policy check**: an automated test of a plan against organization rules.
- **Preview**: Infrastructure Manager's equivalent of a plan.
- **Evaluation gate**: a pipeline step that stops a model that doesn't meet its targets.
- **Model Registry**: the store of model versions, metrics and aliases.
- **Continuous training (CT)**: automatically retraining a model when data or schedules call for it.
- **Drift**: a change in live data compared with the data a model was trained on.
