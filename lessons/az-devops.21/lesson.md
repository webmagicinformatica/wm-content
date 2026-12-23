# Building GitHub repositories with Azure Pipelines

A team keeps its code in GitHub, but its deployments, environments and approvals are already in Azure Pipelines, including releases to Windows servers in its own data centre. Moving everything to GitHub Actions at once is a big job. Azure Pipelines can build a GitHub repository directly: it runs on every push and pull request and reports its result back to the pull request in GitHub.

## Connecting GitHub to Azure Pipelines

You choose how Azure Pipelines authenticates to GitHub:

| Option | Identity | Reports to GitHub as |
|---|---|---|
| **Azure Pipelines GitHub app** (recommended) | The app, installed on the repository or organization | **Check runs** through the Checks API |
| **OAuth** | Your own GitHub user | Commit statuses |
| **Personal access token** | The user who owns the token, through a GitHub service connection | Commit statuses |

With the app, builds don't depend on one person's account, and results appear as rich check runs with details. When you create a pipeline with **Pipelines > New pipeline > GitHub**, Azure DevOps takes you to GitHub to install the **Azure Pipelines** app and choose the repositories it can see.

## The YAML lives in GitHub

The pipeline definition, usually `azure-pipelines.yml`, is a file in the GitHub repository. Changes to it go through pull requests like any other code. The `trigger` and `pr` sections work for GitHub repositories:

- `trigger` runs the pipeline on pushes to the branches you list.
- `pr` runs it on pull requests that target the branches you list. (For Azure Repos, pull request builds come from branch policies instead.)

## Status checks

When a run starts for a pull request, Azure Pipelines posts a **check run** to it. The pull request's checks list shows it as queued, in progress, passed or failed, with a link to the run.

To block merging until the build passes, create a **ruleset** or branch protection rule on the target branch with **Require status checks to pass**, and select the Azure Pipelines check. The check only appears in the list after it has run at least once.

## Pull requests from forks

Public repositories get pull requests from forks, which means code you haven't reviewed. Azure Pipelines protects you with settings on the pipeline's **Triggers > Pull request validation** page:

- **Secrets aren't given to fork builds** unless you turn that on, and fork builds don't get the same permissions as regular builds by default.
- You can **require a team member's comment** before a fork pull request is built, for every pull request or only those from people outside the team.

Keep secrets off for forks. A fork pull request can change the YAML, so anything a fork build can read, its author can read.

## Comment triggers and badges

- People with write access to the repository can comment **`/azp run`** on a pull request to run all its pipelines, or `/azp run octo-app-ci` to run one. `/azp help` lists the commands.
- A **status badge** shows the latest result of a branch in your `README.md`. Copy the Markdown from the pipeline's **Status badge** menu.

## Worked example

A pipeline for a Node.js app in a GitHub repository:

```yaml
trigger:
  branches:
    include:
    - main

pr:
  branches:
    include:
    - main

pool:
  vmImage: ubuntu-latest

steps:
- script: npm ci
- script: npm test
```

A push to `main` starts a run. A pull request into `main` starts a run too, and the pull request shows an Azure Pipelines check run. A ruleset on `main` requires that check, so a failing build blocks the merge. A contributor's fork pull request waits for a team member's `/azp run` comment, and runs without secrets.

## When to choose this

Build GitHub repositories with Azure Pipelines when:

- You already have Azure Pipelines templates, environments, approvals and service connections you want to keep.
- You plan and track work in **Azure Boards** and want builds linked to it.
- You deploy to **Windows** or **on-premises** targets through self-hosted agents and deployment groups you already run.

For new projects whose code and team already live in GitHub, GitHub Actions keeps everything in one place. Many teams also mix the two during a move.

## Try it

1. In Azure DevOps, select **Pipelines > New pipeline > GitHub**, install the Azure Pipelines app on one test repository, and save the YAML above.
2. Open a pull request in GitHub and watch the check run appear in its checks list.
3. Add a ruleset on `main` that requires the check, then comment `/azp run` on the pull request.
4. Clean up: delete the pipeline and the ruleset, and remove the app from the repository under the GitHub settings for installed apps if you don't need it.

## Exam tips

- The Azure Pipelines GitHub app is the recommended connection; it posts check runs, while OAuth and PATs act as a user.
- `trigger` and `pr` in YAML work for GitHub repositories; Azure Repos uses branch policies for pull request builds.
- Require the Azure Pipelines check in a ruleset or branch protection rule to block merges on failure.
- Fork builds get no secrets by default, and you can require a team member's comment before building.
- `/azp run` comments re-run pipelines on a pull request.

## Key terms

- **Check run**: a result posted to a GitHub pull request through the Checks API.
- **Ruleset**: GitHub rules for branches, such as required status checks.
- **Fork**: a copy of a repository under another account, the source of outside pull requests.
- **Comment trigger**: a pull request comment, such as `/azp run`, that starts a pipeline.
