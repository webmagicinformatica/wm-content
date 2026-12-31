# Lab: Have Copilot write a CI workflow, then add a GitHub Agentic Workflow for issue triage

## Goal

Let GitHub Copilot draft a CI workflow, review and harden it, then add a GitHub Agentic Workflow that triages new issues through safe outputs.

## Where and cost

- Your own computer (or a GitHub codespace) with Git, VS Code with GitHub Copilot, and the GitHub CLI (`gh`), plus your GitHub account.
- About 35 minutes.
- Actions minutes are free for public repositories. The agentic workflow's AI engine uses your Copilot plan or another provider's account, which may count against its limits; check your plan before running it often.

## Before you start

Work in your local clone of `az401-app` with the `package.json` from the pipeline lab. Run `gh auth status` to check that the GitHub CLI is signed in.

## Ask Copilot for a CI workflow

1. Create a branch: `git switch -c add-ci`.
2. Open Copilot Chat in **Agent** mode and ask:

   `Create .github/workflows/ci.yml for this Node.js app. Run npm ci or npm install, lint if a lint script exists, and npm test on pushes to main and on pull requests. Use read-only permissions and a job timeout.`

3. Review what it wrote before you keep it. Compare it with this reference and fix any differences that matter:

   ```yaml
   name: CI

   on:
     push:
       branches: [main]
     pull_request:

   permissions:
     contents: read

   jobs:
     test:
       runs-on: ubuntu-latest
       timeout-minutes: 10
       steps:
         - uses: actions/checkout@v7
         - uses: actions/setup-node@v7
           with:
             node-version: '22'
         - run: npm install
         - run: npm run lint --if-present
         - run: npm test
   ```

   Check in particular: `permissions` is `contents: read` (not `write-all`), every action has a version (no `@main`), there is a `timeout-minutes`, and no secret is printed.
4. Commit, push and open a pull request:

   ```bash
   git add .github/workflows/ci.yml
   git commit -m "Add CI workflow"
   git push -u origin add-ci
   gh pr create --fill
   ```

5. On the pull request, the **CI / test** check runs and passes. Merge the pull request.

## Add an agentic triage workflow

1. Update `main` and create a branch:

   ```bash
   git switch main && git pull
   git switch -c add-triage
   ```

2. Install the extension: `gh extension install github/gh-aw`.
3. Run `gh aw add-wizard` and choose an issue triage workflow, or create `.github/workflows/triage.md` yourself:

   ```markdown
   ---
   on:
     issues:
       types: [opened]
   permissions:
     contents: read
     issues: read
   safe-outputs:
     add-comment:
     add-labels:
       allowed: [bug, enhancement, question]
   ---

   # Issue triage

   Read the new issue. Add one label from the allowed list that best fits it,
   and add a short, polite comment that says what information would help the
   maintainers. Don't promise dates or fixes.
   ```

4. Compile it:

   ```bash
   gh aw compile
   ```

   The command creates `.github/workflows/triage.lock.yml`. That is the workflow GitHub Actions runs.
5. Set up the engine. The wizard (or the compile output) tells you which repository secret the engine needs. With the default Copilot engine you need a Copilot plan, and a repository secret named `COPILOT_GITHUB_TOKEN`: a fine-grained personal access token whose resource owner is your own account, with the **Copilot Requests** account permission (read). For another engine, add its API key as a repository secret under **Settings > Secrets and variables > Actions > New repository secret**.
6. Create the labels if they don't exist: **Issues > Labels > New label** for `bug`, `enhancement` and `question`.
7. Commit the files and merge them (`gh aw compile` also writes `.gitattributes`):

   ```bash
   git add .gitattributes .github/workflows/triage.md .github/workflows/triage.lock.yml
   git commit -m "Add agentic issue triage"
   git push -u origin add-triage
   gh pr create --fill
   ```

   Merge the pull request after the CI check passes.

## Try it

1. Open a new issue, for example `The cart total is wrong when a discount is applied`.
2. Go to **Actions** and open the triage run. The agent job runs with read permissions; a separate safe-output job adds the label and comment.
3. Back on the issue, a label and a comment appear.

## Check your work

- The CI workflow passed on a pull request.
- A new issue received a triage comment or label from the agentic workflow.

## Clean up

Disable the triage workflow when you finish (**Actions** > the triage workflow > **...** > **Disable workflow**), delete the engine's token secret, and revoke the personal access token under **Settings > Developer settings > Personal access tokens**. Keep the CI workflow.
