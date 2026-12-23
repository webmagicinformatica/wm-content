# AWS CodePipeline: sources, stages, actions, approvals and multi-environment releases

A team builds their app three times: once for test, once for staging and once for production. A library update lands between the staging and production builds, and production runs code nobody tested. **AWS CodePipeline** fixes this by building **once** and moving the **same artifact** through every environment, with checks and approvals between them.

## Pipelines, stages and actions

- A **pipeline** is a series of **stages** (Source, Build, Test, Deploy-Staging, Approve, Deploy-Prod).
- Each stage holds one or more **actions**, which can run in sequence or in parallel.
- Actions pass **artifacts** to each other through an **Amazon S3 artifact store** (encrypted with KMS). The Build action's output artifact becomes the Deploy action's input.
- By default a stage runs one execution at a time; **execution modes** on V2 pipelines decide what happens when a new change arrives: **superseded** (newer replaces older), **queued** (one by one), or **parallel**.

**Pipeline type V2** adds **variables** (values passed between actions or supplied at start), and **triggers** with filters.

## Sources and triggers

Source actions include:

- **AWS CodeConnections** (formerly CodeStar Connections) for GitHub, GitLab and Bitbucket;
- **AWS CodeCommit**, which is generally available again to new customers since November 2025;
- **Amazon S3** (a versioned object) and **Amazon ECR** (an image push).

V2 triggers can filter on **push or pull request** events, on **branches** and file paths, and on **Git tags**. A common release pattern: commits to `main` deploy to staging, and pushing a tag like `v1.4.0` (a **semantic version**) starts the production release.

## Build, test and deploy actions

- **Build and test**: AWS CodeBuild (with test reports), or other providers.
- **Deploy**: AWS CloudFormation (create or update a stack, or run a change set), AWS CodeDeploy, Amazon ECS (rolling or blue/green), AWS Elastic Beanstalk, Amazon S3 (static sites) and more.
- **Invoke**: a Lambda function for custom steps.

## Promoting across environments

Build once, then deploy the same artifact to dev, staging and prod stages, changing only configuration (parameters per stage). Production often lives in a **separate AWS account**: the deploy action assumes a **cross-account role** in the target account, and the artifact bucket's KMS key and bucket policy must let that account read the artifact.

## Approvals and safety

- A **manual approval** action pauses the pipeline and notifies reviewers through an **Amazon SNS** topic; someone approves or rejects in the console or by API.
- **Stage conditions** can check rules before a stage starts, or after it finishes, and **roll back** the stage automatically, for example when a CloudWatch alarm goes off after a deployment.
- A failed action stops the execution; you can **retry** the failed actions in a stage once the cause is fixed.

## Troubleshooting

The **execution history** shows each run, the source revision, and which action failed, with a link to the build log or deployment. Common causes: the pipeline's service role can't pass a role or read an artifact, a cross-account role isn't trusted, or the KMS key policy doesn't allow the target account.

## Worked example

The team's new pipeline: Source (GitHub through CodeConnections) → Build (CodeBuild, runs tests, outputs a SAM package) → Deploy-Staging (CloudFormation change set, then execute) → Approve (manual, SNS email) → Deploy-Prod (the same package, in the production account with a cross-account role). Production now runs exactly what staging tested.

## Try it

1. Put a small `index.html` in a versioned S3 bucket as `site.zip`.
2. Create a V2 pipeline with an S3 source, skip build, and a Manual approval stage, then an S3 deploy action to a second bucket with "extract file" turned on.
3. Upload a new `site.zip`, approve the run and check the second bucket.
4. Clean up: delete the pipeline, empty and delete both buckets and the artifact bucket CodePipeline created.

## Exam tips

- Same code everywhere: **build once**, promote the **same artifact** through stages.
- Human sign-off before production: a **manual approval** action, with **SNS** notifications.
- Deploying to another account: a **cross-account role**, plus KMS key and bucket permissions for the artifact.
- Release on a tag: V2 **triggers** with Git tag filters.

## Key terms

- **Stage / action**: a step of the pipeline and the work done in it.
- **Artifact store**: the S3 bucket holding inputs and outputs between actions.
- **Execution mode**: how a V2 pipeline handles overlapping runs.
- **Manual approval**: an action that waits for a person.
