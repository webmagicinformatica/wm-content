# Writing pipelines with GitHub Copilot: YAML for Azure Pipelines and GitHub Actions

You ask GitHub Copilot for "a CI workflow for this Node.js app", and ten seconds later you have forty lines of YAML that look right. They may even pass. But does the workflow use an action at a moving version? Does its token have write access to everything? Will a stuck test run for six hours? Copilot writes pipelines quickly; your job is to give it the right context and to check what it writes before it runs.

## Copilot in the IDE

In VS Code or Visual Studio, you can work with Copilot in three ways:

- **Describe it in a comment** at the top of an empty `azure-pipelines.yml` or workflow file, and accept the suggestions as you go.
- **Ask in chat**: "Create a GitHub Actions workflow that runs npm test on pull requests to main."
- **Agent mode**: Copilot creates or edits the file itself, can run commands such as a linter, reads the errors and tries again. You review each change before you keep it.

Iterate in small steps: ask for the build job first, check it, then add tests, caching and deployment.

## Copilot on GitHub.com

When a GitHub Actions run fails, open the failed job's log and ask Copilot to explain the error. It reads the log and the workflow, explains the cause in plain words and suggests a fix, which you can apply in a pull request. Treat the suggestion like any other change: read it and test it.

## Give Copilot context

Copilot copies the patterns it can see. Give it good ones:

- **Existing templates**: open your shared Azure Pipelines templates or reusable workflows, or mention them by name, so it calls them instead of inventing new steps.
- **Instructions files**: put your pipeline conventions in `.github/copilot-instructions.md`, or in a path-specific file that applies only to workflow files:

```markdown
---
applyTo: ".github/workflows/**"
---
- Set `permissions` explicitly; default to `contents: read`.
- Add `timeout-minutes` to every job.
- Pin actions to a full commit SHA or a release tag, never a branch.
- Use secrets by name (for example `secrets.AZURE_CLIENT_ID`); never write values.
- Deploy to Azure with `azure/login@v2` and OpenID Connect.
```

Save it as `.github/instructions/pipelines.instructions.md`.

- **Target environment**: name the cloud, the service (for example Azure App Service), the environment names and the secret names, so the YAML refers to real things.

## Verify what Copilot writes

Check every generated pipeline against this list:

| Check | What to look for |
|---|---|
| Pinned versions | Actions pinned to a release tag or a full commit SHA, not `@main`; Azure Pipelines tasks with a major version, such as `AzureCLI@2` |
| Least privilege | An explicit `permissions` block in GitHub Actions; service connections scoped to one resource group |
| No secrets in YAML | Secrets referenced by name, never written as values |
| Triggers | The right branches, paths and events; no `pull_request_target` unless you understand it |
| Caching | Dependency caches, such as `cache: npm` in `actions/setup-node` |
| Timeouts | `timeout-minutes` (GitHub Actions) or `timeoutInMinutes` (Azure Pipelines) on each job |

## Worked example

Copilot's first draft used `actions/checkout@main`, set `permissions: write-all` and had no timeout. After review, the workflow looks like this:

```yaml
name: ci
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
          cache: npm
      - run: npm ci
      - run: npm test
```

Three fixes: the checkout action is pinned to a release instead of a branch, the token can only read the repository, and the job stops after 15 minutes. Where your policy requires it, pin each action to a full commit SHA.

## Validate before you merge

- **Azure Pipelines**: in the pipeline YAML editor, use **Validate** (in the editor's menu) to check the syntax, including templates, before you save.
- **GitHub Actions**: run **actionlint** locally or as a check. It catches bad syntax, unknown inputs, wrong expression types and shell script mistakes.
- **A pull request run**: let the pipeline run on the pull request itself. A green run on a branch is the real proof.

## Copilot cloud agent writes it for you

You can also open an issue such as "Add a CI workflow that runs lint and tests on pull requests" and assign it to Copilot cloud agent. It works on a `copilot/` branch and opens a draft pull request. Review the YAML against the same checklist; remember that workflows on its pull request wait until someone with write access approves them to run.

## Try it

1. In a test repository with a small Node.js or Python app, ask Copilot chat in agent mode for a CI workflow.
2. Compare the result with the checklist and fix what fails.
3. Run `actionlint` on the file, then open a pull request and watch the run.
4. Clean up: close the pull request and delete the branch if you don't want to keep the workflow.

## Exam tips

- Copilot can create and fix YAML for both Azure Pipelines and GitHub Actions; you remain responsible for reviewing it.
- Instructions files give Copilot your pipeline conventions; `applyTo` targets workflow files.
- Review generated YAML for pinned versions, least-privilege permissions, secrets, triggers, caching and timeouts.
- Validate with the Azure Pipelines editor's Validate, actionlint and a pull request run.

## Key terms

- **Agent mode**: a Copilot mode in the IDE that edits files and runs commands to finish a task.
- **Instructions file**: a Markdown file with rules Copilot follows in a repository or path.
- **actionlint**: a linter for GitHub Actions workflow files.
- **Least privilege**: giving a job only the permissions it needs.
