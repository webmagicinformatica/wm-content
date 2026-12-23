# AWS CodePipeline V2 in depth: triggers, variables, execution modes and stage conditions

Two developers push to the same repository a minute apart. One wants the change to reach production, the other is only updating documentation. Your pipeline starts twice, the second run cancels the first while it waits for approval, and a deployment that was half tested goes out anyway after someone clicks approve on the wrong run. CodePipeline V2 gives you the controls to stop this: trigger filters, variables, execution modes and stage conditions.

## V1 and V2 pipelines

AWS CodePipeline has two pipeline types. **V1** is the original type, billed per active pipeline per month. **V2** adds triggers with filters, pipeline-level variables, more execution modes and stage conditions, and is billed by action execution time instead. New pipelines should be V2, and you can change a V1 pipeline to V2. Check the current pricing page for the rates.

## Triggers and filters

A V2 pipeline with a source from AWS CodeConnections can have **triggers** that decide which Git events start it:

- **Push** events, filtered by **branch**, **tag** and **file path** (include and exclude patterns such as `main`, `release/*`, `v*` or `docs/**`).
- **Pull request** events (opened, updated, closed), filtered by source and destination branch and file path.

Filters let one repository drive several pipelines. A pipeline for the payments service can ignore changes outside `services/payments/**`, and a release pipeline can run only for tags that start with `v`.

## Variables

- **Action output variables**: each action can have a namespace, and later actions read its outputs, such as `#{SourceVariables.CommitId}` or `#{SourceVariables.BranchName}`.
- **CodeBuild exported variables**: list environment variables under `env: exported-variables:` in the buildspec, and later actions read them as `#{BuildVariables.IMAGE_TAG}`.
- **Pipeline-level variables**: defined on the pipeline with default values, overridable when a run is started by hand or through the API, and read as `#{variables.TargetEnv}`.

```yaml
version: 0.2
env:
  exported-variables:
    - IMAGE_TAG
phases:
  build:
    commands:
      - export IMAGE_TAG=$(echo $CODEBUILD_RESOLVED_SOURCE_VERSION | cut -c1-7)
      - echo "Building image $IMAGE_TAG"
```

## Execution modes

| Mode | What happens when a new run starts | Use it when |
|---|---|---|
| **SUPERSEDED** (default) | A newer run can replace an older run that is waiting to enter a stage | Only the latest change matters |
| **QUEUED** | Runs wait and go through one at a time, in order | Every change must be deployed in order |
| **PARALLEL** | Runs are independent and don't wait for each other | Each run is separate, such as one per branch |

In the opening story, `QUEUED` mode would have kept the two runs apart, and the half-tested change would not have been replaced while waiting.

## Stage conditions

Conditions add rules at the edges of a stage:

- **Entry conditions** check before a stage starts: for example, a CloudWatch alarm must not be in alarm, or the time must be inside a deployment window. The result can fail or skip the stage.
- **On-success conditions** check after a stage succeeds, for example an alarm that watches the newly deployed version. If the rule fails, the stage can be **rolled back**.
- **On-failure conditions** decide what happens when a stage fails: **roll back** the stage to the last successful execution, or **retry** the failed actions automatically.

Rollback redeploys the source revision from the last successful run of that stage, so the environment returns to a known good state without a person in the loop.

## Approvals and action types

A **manual approval** action pauses the run, can notify an Amazon SNS topic and show a URL to review, and times out if no one responds within seven days. Other action types are source, build, test, deploy and invoke (an AWS Lambda function or an AWS Step Functions state machine). The **Commands** action runs a few shell commands without a separate CodeBuild project.

## Try it

1. Open an existing V2 pipeline in the CodePipeline console and choose **Edit**.
2. Under **Edit: Variables**, add a pipeline variable `TargetEnv` with the default `staging`.
3. Under **Execution mode**, select **QUEUED** and save.
4. Choose **Release change**, override `TargetEnv` for this run, and look at the variables on the run's details page.
5. Clean up: set the execution mode and variables back if this pipeline is shared.

## Exam tips

- "Only start for changes under one folder" or "only for tags": **V2 trigger filters**.
- "Deploy every commit in order and never skip one": **QUEUED** mode; "only the latest matters": **SUPERSEDED**.
- "Automatically return to the last good version when an alarm fires after deploy": a stage **on-success or on-failure condition with rollback**.
- "Block deployments during business hours or while an alarm is active": an **entry condition**.
- Passing a value from a build to a later action: **exported variables** in the buildspec and an action namespace.

## Key terms

- **Trigger filter**: a rule on branches, tags, file paths or pull request events that decides whether a run starts.
- **Execution mode**: how a pipeline treats runs that overlap.
- **Stage condition**: a rule checked on entry to a stage, or after it succeeds or fails.
- **Namespace**: the name under which an action publishes its output variables.
