# GitHub Advanced Security for Azure DevOps

A developer commits a cloud access key to an Azure Repos repository by mistake, deletes it in the next commit, and thinks the problem is gone. It isn't: the key is still in Git history. The same repository also depends on an open-source package with a known vulnerability, and nobody has noticed. **GitHub Advanced Security for Azure DevOps** brings GitHub's secret, dependency and code scanning into Azure Repos and Azure Pipelines.

## Two products

Since 2025, Advanced Security for Azure DevOps comes as two products you can buy separately:

| | **GitHub Secret Protection for Azure DevOps** | **GitHub Code Security for Azure DevOps** |
|---|---|---|
| What it does | Push protection and secret scanning alerts | Dependency scanning and code scanning with CodeQL |
| Where it runs | Automatically in Azure Repos | Through tasks in Azure Pipelines |

- Both are billed per **active committer**, to an Azure subscription you link. Check the current pricing page.
- You turn them on per **repository** (**Project settings > Repos > Repositories**, select the repository, toggle the product, then **Begin billing**), per **project** (**Project settings > Repos**, **Settings** tab, **Enable all**) or for the whole **organization** (**Organization settings > Repositories**, **Enable all**). Project and organization settings can also turn them on automatically for new repositories or new projects.

## Secret protection

- **Push protection** checks each push for known secret types, such as cloud keys and tokens. A push that contains one is **blocked** before the secret reaches the server. A developer who is sure it is safe can bypass the block in a way the documentation describes; the bypass is recorded.
- **Secret scanning alerts**: when you turn the product on, it scans the repository's **history** too, and raises an alert for every secret it finds, even in old or deleted commits.
- An alert means the secret is exposed. Deleting the commit doesn't help: **revoke and rotate** the secret, then close the alert.

## Dependency scanning

The **AdvancedSecurity-Dependency-Scanning@1** task finds the open-source packages your build uses, directly and through other packages, and checks them against known vulnerabilities. Each vulnerable package becomes an alert with its severity and the version that fixes it.

## Code scanning

**Code scanning** uses **CodeQL**, which treats code as data and queries it for patterns such as SQL injection. It takes three steps in a pipeline:

1. **AdvancedSecurity-Codeql-Init@1** prepares CodeQL for the languages you list.
2. **The build**: your own build steps, or **AdvancedSecurity-Codeql-Autobuild@1** for compiled languages. Interpreted languages such as JavaScript and Python need no build.
3. **AdvancedSecurity-Codeql-Analyze@1** runs the queries and uploads the results.

Both scanning tasks need Code Security turned on for the repository.

This is the **advanced setup**. For a quicker start, Code Security also offers a **default setup**: CodeQL default setup detects the repository's languages and runs scheduled scans through Azure Pipelines with no YAML to write, and dependency scanning default setup adds the scanning task to pipelines that build the default branch. Move to the tasks when you need more control, such as custom build steps or scanning other branches.

## Alerts, dismissals and permissions

- All results appear in the repository's **Advanced Security** tab under **Repos**, filtered by tool: secrets, dependencies or code scanning.
- **Dismiss** an alert with a reason, such as a false positive or an accepted risk, so the decision is recorded.
- Repository **security permissions** control who can read alerts, dismiss them and manage Advanced Security settings.
- **Pull request annotations**: when the scanning pipeline runs as a build validation policy, new dependency and code scanning findings appear as comments on the pull request, so they are fixed before merge.

## A single view in Microsoft Defender for Cloud

Connect your Azure DevOps organization to **Microsoft Defender for Cloud**, and it reads these results alongside your cloud findings. Security teams see exposed secrets, vulnerable dependencies and code findings across all repositories in one console.

## Worked example

A JavaScript repository turns on both products. Its pipeline:

```yaml
trigger:
- main

pool:
  vmImage: ubuntu-latest

steps:
- task: AdvancedSecurity-Codeql-Init@1
  inputs:
    languages: javascript
- script: npm ci
- task: AdvancedSecurity-Dependency-Scanning@1
- task: AdvancedSecurity-Codeql-Analyze@1
```

JavaScript needs no build, so `npm ci` only installs the packages that dependency scanning inspects. The same pipeline runs as build validation on pull requests into `main`, so new findings appear as annotations. Meanwhile push protection blocks a developer's push that contains a storage key, and the history scan finds an older token, which the team revokes.

## Try it

1. In a test project, turn on **GitHub Secret Protection** and **GitHub Code Security** for one test repository, and check the cost estimate first.
2. Add the pipeline above to a small JavaScript repository and run it.
3. Open **Repos > Advanced Security** and review any alerts. Dismiss one with a reason.
4. Clean up: turn both products off for the repository so you stop paying for its committers, and delete the pipeline.

## Exam tips

- Two products: Secret Protection (push protection and secret alerts) and Code Security (dependency and code scanning), each turned on per repository, project or organization and billed per active committer.
- Push protection blocks new secrets; scanning history finds old ones. Rotate exposed secrets.
- Dependency scanning uses `AdvancedSecurity-Dependency-Scanning@1`; code scanning uses Codeql-Init, a build or Autobuild, then Codeql-Analyze.
- Findings appear in the Advanced Security tab and, through build validation, as pull request annotations.
- Microsoft Defender for Cloud reads these results for a single view across repositories.

## Key terms

- **Push protection**: blocking a push that contains a known secret type.
- **Active committer**: a person who committed to a repository with the product on, the unit of billing.
- **CodeQL**: GitHub's code analysis engine, which queries code for vulnerable patterns.
- **Pull request annotation**: a scanning finding shown on the changed lines of a pull request.
