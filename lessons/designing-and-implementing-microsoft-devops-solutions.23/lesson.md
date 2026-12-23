# Preventing leaks in pipelines: masking, forks, logs and artifacts

A developer adds a debug step that prints a connection string in base64, "just to check it". The log shows a long string of letters, not `***`, and anyone who can read the run can decode it. Pipelines handle your most sensitive values, and they write logs, upload files and run code from other people. Each of those is a place a secret can leak. This page walks through four leak points and the control that plugs each one.

## Leak point 1: logs

Azure Pipelines and GitHub Actions **mask** secret values in logs: when the exact value appears, the log shows `***` instead. Masking is a last line of defence, not a plan.

- It only matches the exact string. A **transformed** secret, such as base64 encoded, URL encoded, split into substrings or embedded in JSON, is not masked.
- Values you create during a run, such as a token you fetch, aren't masked unless you register them. In GitHub Actions, run `echo "::add-mask::$TOKEN"`; in Azure Pipelines, use the `task.setsecret` logging command or set the variable with `issecret=true`.
- Verbose or debug logging of tools can print headers and request bodies.

**The control**: never echo, print or transform secrets. Pass them to tools through environment variables or files, and keep debug logging off in production runs.

## Leak point 2: forks

A pull request from a fork runs code that someone outside your team wrote.

- **GitHub Actions** doesn't pass repository secrets to workflows triggered by `pull_request` from a fork, and the `GITHUB_TOKEN` is read-only there.
- **Azure Pipelines** building a GitHub repository has a setting to make secrets available to builds of forks. It is off by default; keep it off.
- `pull_request_target` is the exception: it runs in the context of the **base** repository, **with** secrets and a write-capable token. It's meant for labelling or commenting. Never check out and build the pull request's code in it, because that code then runs with your secrets.

**The control**: keep fork builds secret-free, and treat `pull_request_target` as privileged code.

## Leak point 3: untrusted input

Issue titles, pull request titles, branch names and commit messages are written by users. In GitHub Actions, an expression such as `${{ github.event.issue.title }}` placed directly in a `run` script is pasted into the script before it runs, so a title containing shell commands is executed.

**The control**: pass untrusted values through environment variables, which the shell treats as data:

```yaml
- name: Show the title safely
  env:
    TITLE: ${{ github.event.issue.title }}
  run: echo "Issue: $TITLE"
```

The same rule applies to Azure Pipelines: don't paste values a user controls, such as a branch name, straight into a script.

## Leak point 4: artifacts and caches

An artifact or cache is a copy of files from the runner. If the build writes a `.env` file, a credentials file or a config with a connection string into the folder you upload, everyone who can download the artifact gets it, for as long as it is kept.

**The control**:

- Upload only the output folder you need, such as `dist/`, and make sure secrets are never written there.
- Recent versions of `actions/upload-artifact` skip hidden files such as `.env` by default; check the documentation for your version, and don't rely on it alone.
- Set a short retention for artifacts that don't need to live long, for example `retention-days` in GitHub Actions or a retention policy in Azure Pipelines.

## Least privilege everywhere

Even if something leaks, limit what it can do:

- **`GITHUB_TOKEN` permissions**: set `permissions:` at the top of each workflow, for example `contents: read`, and add write scopes only to the jobs that need them.
- **Job authorization scope** in Azure Pipelines: limit the job access token to the current project, and protect service connections, variable groups and secure files with pipeline permissions.
- **Environment-scoped secrets**: put production secrets on a `production` environment with required reviewers (GitHub) or approvals and checks (Azure Pipelines). Only jobs that target that environment, after approval, can read them.

## Detect and respond

- Turn on **secret scanning** and **push protection**, part of GitHub Secret Protection on GitHub and of GitHub Advanced Security for Azure DevOps on Azure Repos. Push protection blocks a commit that contains a recognised secret before it lands.
- When a secret is exposed in a log, artifact or commit, **rotate it** first, then clean up. Deleting the log doesn't un-leak the value: someone may already have copied it.

## Worked example: a hardened workflow

```yaml
on: pull_request
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - name: Build
      env:
        PR_TITLE: ${{ github.event.pull_request.title }}
      run: |
        echo "Building: $PR_TITLE"
        npm ci && npm run build
    - uses: actions/upload-artifact@v4
      with:
        name: site
        path: dist/
        retention-days: 5
```

It runs on `pull_request`, so forks get no secrets. The token can only read. The title reaches the script as an environment variable. The artifact holds only `dist/` and expires after five days.

## Try it

1. In your practice repository, add a workflow that runs on `issues` with a step that prints the issue title through an environment variable, as above.
2. Open an issue with a title such as `test $(whoami)` and confirm the log prints the text and doesn't run the command.
3. Under **Settings > Code security**, check whether secret scanning and push protection are on for the repository.
4. Clean up: close the issue and delete the workflow file.

## Exam tips

- Masking misses transformed secrets; never echo secrets, and register runtime secrets with `add-mask` or `task.setsecret`.
- Fork pull requests get no secrets by default; `pull_request_target` has them, so never build untrusted code in it.
- Pass untrusted input through environment variables, not inline expressions.
- Use least-privilege `permissions:`, limited job authorization scope and environment-scoped secrets with approvals.
- Exposed secret: rotate first, then clean up.

## Key terms

- **Masking**: replacing a known secret value with `***` in logs.
- **Fork pull request**: a pull request from a copy of the repository owned by someone else.
- **`pull_request_target`**: a trigger that runs in the base repository's context, with secrets.
- **Push protection**: blocking a push that contains a recognised secret.
- **Rotation**: replacing a credential with a new one and revoking the old one.
