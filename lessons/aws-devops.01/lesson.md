# Pipeline sources and triggers: AWS CodeConnections, GitHub, GitLab, AWS CodeCommit and Amazon S3

A developer merges a fix into `main` and waits. Nothing happens. The pipeline still shows yesterday's run, because nobody connected the repository to it properly, or because it is waiting for a polling interval that should no longer exist. Every pipeline starts with a source, and getting the source and its trigger right decides how quickly and how safely changes reach your environments.

## Where your code can live

AWS pipelines can start from several kinds of source:

| Source | How AWS reaches it | How a change starts the pipeline |
|---|---|---|
| GitHub, GitHub Enterprise Server, GitLab, Bitbucket | An **AWS CodeConnections** connection | A webhook from the provider |
| AWS CodeCommit | Directly, with IAM | An Amazon EventBridge rule on repository changes |
| Amazon S3 (a versioned bucket and object key) | Directly, with IAM | An EventBridge rule on new objects |
| Amazon ECR (an image tag) | Directly, with IAM | An EventBridge rule on image pushes |

**AWS CodeConnections** was called AWS CodeStar Connections, and you will still see the old name in older templates and in the `codestar-connections` permission prefix. A connection is an AWS resource that holds the link to your Git provider. You create it once, it starts in the `PENDING` state, and it becomes `AVAILABLE` after someone with rights in the Git provider installs and authorises the AWS app. After that, CodePipeline, CodeBuild and other services can use the same connection.

**AWS CodeCommit** is generally available again, so you may meet it in new and existing setups. Many teams still keep code in GitHub or GitLab and connect it with CodeConnections.

## Event-driven, not polling

Older pipelines checked the source on a timer. That is called polling. It is slow, it wastes API calls, and AWS recommends moving pipelines to event-based change detection. With connections, the provider sends a webhook. With CodeCommit, S3 and ECR, an EventBridge rule notices the change and starts the pipeline. If a question describes a pipeline that starts minutes late, polling is a likely cause.

## What the source stage hands to the build

By default, the source action produces a zip of the files at that commit. It has no Git history. That is fine for most builds, but some builds need Git metadata, such as tags for version numbers or history for a changelog. For those, choose the **full clone** output format. CodeBuild then clones the repository itself, so its service role needs permission to use the connection (`codeconnections:UseConnection`).

## Pull request checks before a merge

You want tests to run before code reaches `main`, not after. AWS CodeBuild can do this on its own, without a pipeline: a CodeBuild **webhook** on the repository starts a build for pull request events, and **filter groups** decide which events count. A filter group can match the event type (for example `PULL_REQUEST_CREATED` and `PULL_REQUEST_UPDATED`), the base branch, the head branch, file paths and commit messages. CodeBuild reports the result back to the pull request as a status check, and the Git provider can require that check to pass before anyone can merge.

## Branching models and pipelines

- **Trunk-based development**: short-lived branches merge into `main` often, and unfinished features hide behind feature flags. One pipeline from `main` promotes the same build through each environment.
- **GitFlow and long-lived branches**: separate `develop`, `release` and `main` branches, often with a pipeline per branch or per environment. It gives more control but more merging and drift between branches.
- **Tags for releases**: a Git tag such as `v2.4.0` can start the production path, so a release is a clear, repeatable event.

Whatever the model, protect `main` in the Git provider: required reviews, required status checks and no direct pushes.

## A worked example

A team keeps an application in GitHub. They create one connection, `github-main`, and approve it in GitHub. Their CodeBuild project has a webhook with a filter group for pull request events against `main`, so every pull request gets a test run and a status check. Their pipeline uses the connection as its source on `main`, and a second trigger on tags matching `v*` starts the release path to production.

## Try it

1. In the CodePipeline console, open **Settings > Connections** and choose **Create connection**.
2. Pick your Git provider, name the connection `lab-connection` and follow the prompts to install the AWS app in a test organization or account.
3. Check that the connection status is **Available**.
4. Clean up: delete the connection, and remove the AWS app from your Git provider if you installed it only for this test.

## Exam tips

- "Connect GitHub, GitLab or Bitbucket to CodePipeline" points to **AWS CodeConnections**; a connection created by the CLI or CloudFormation stays `PENDING` until it is completed in the console.
- If a build needs Git tags or history, the answer is the **full clone** option plus `UseConnection` permission for the CodeBuild role.
- Pipelines that start late usually still use **polling**; the fix is event-based change detection with webhooks or EventBridge.
- Tests on every pull request before merge: a **CodeBuild webhook with filter groups**, with the status check required in the Git provider.

## Key terms

- **Connection**: an AWS resource that links a third-party Git provider to AWS services.
- **Webhook**: a message a Git provider sends when something happens in a repository.
- **Filter group**: CodeBuild webhook rules that decide which events start a build.
- **Full clone**: a source output that lets the build clone the repository with its Git metadata.
