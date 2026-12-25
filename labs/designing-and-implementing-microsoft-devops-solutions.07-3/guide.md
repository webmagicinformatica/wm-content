# Lab: Build once with a reusable workflow, deploy through a protected GitHub environment, and control concurrency

## Goal

Move the CI steps into a reusable workflow, call it from a release workflow with a Node.js matrix, gate the deploy job behind a `production` environment that needs your approval and only accepts `main`, and stop overlapping runs with `concurrency`.

## Where and cost

- Your `az401-app` repository on GitHub, in the browser or a local clone.
- About 30 minutes. Free: GitHub-hosted runner minutes are free on public repositories, and environments with required reviewers are available on public repositories on every plan.

## Before you start

- Lab 07-1 is done (`ci.yml` exists and `npm test` works in the repository).
- Working alone? Lab 04-1's `protect-main` ruleset needs an approval you can't give yourself: add **Repository admin** to its **Bypass list** and merge with **Merge without waiting for requirements to be met**.
- Watch the lessons on GitHub Actions and reusable workflows in this section.

## Step 1: Create the production environment

1. In `az401-app`, open **Settings > Environments > New environment**, name it `production` and select **Configure environment**.
2. Tick **Required reviewers**, add your own account and select **Save protection rules**. Leave **Prevent self-review** cleared so you can approve your own deployment in this lab.
3. Under **Deployment branches and tags**, choose **Selected branches and tags** > **Add deployment branch or tag rule**, enter `main` and select **Add rule**.
4. Under **Environment variables**, add `SITE_NAME` = `az401-prod`.

## Step 2: Write a reusable workflow

On a branch, create `.github/workflows/reusable-build.yml`:

```yaml
name: reusable build

on:
  workflow_call:
    inputs:
      node-version:
        description: Node.js version to build with
        type: string
        required: true
    outputs:
      artifact-name:
        description: Name of the uploaded build artifact
        value: ${{ jobs.build.outputs.artifact-name }}

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest
    outputs:
      artifact-name: ${{ steps.name.outputs.name }}
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v5
        with:
          node-version: ${{ inputs.node-version }}
      - run: npm install
      - run: npm test
      - id: name
        run: echo "name=app-node${{ inputs.node-version }}-${{ github.run_number }}" >> "$GITHUB_OUTPUT"
      - uses: actions/upload-artifact@v4
        with:
          name: ${{ steps.name.outputs.name }}
          path: |
            package.json
            *.js
```

## Step 3: Call it from a release workflow

Create `.github/workflows/release.yml`:

```yaml
name: release

on:
  push:
    branches: [main]
  workflow_dispatch:

concurrency:
  group: release-${{ github.ref }}
  cancel-in-progress: false

permissions:
  contents: read

jobs:
  build:
    strategy:
      matrix:
        node: ['22', '24']
    uses: ./.github/workflows/reusable-build.yml
    with:
      node-version: ${{ matrix.node }}

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: production
      url: https://example.com/${{ vars.SITE_NAME }}
    steps:
      - run: echo "Deploying run ${{ github.run_number }} to ${{ vars.SITE_NAME }}"
```

- `uses:` at job level calls a reusable workflow; the matrix calls it twice.
- `environment: production` makes the job wait for the protection rules, and gives it the environment's variables (`vars.SITE_NAME`).
- `concurrency` lets only one `release` run per branch run at a time. With `cancel-in-progress: false`, a new run waits (pending) instead of cancelling the one that's running.

Commit both files, open a pull request and merge it into `main`.

## Step 4: Approve the deployment

1. Open **Actions > release**. The run shows two **build** jobs (`build (22)` and `build (24)`), then **deploy** with **Waiting**.
2. Select **Review deployments**, tick `production`, optionally add a comment, and select **Approve and deploy**.
3. The deploy job prints `Deploying run <n> to az401-prod`. The run summary shows a `production` link with the URL.
4. On the repository's home page, the **Deployments** section lists `production`.

## Step 5: See the branch rule and concurrency work

1. **Branch rule:** create a branch `try-deploy`, then **Actions > release > Run workflow**, choose `try-deploy` and run it. The builds run, but **deploy** fails at once with a message that the branch isn't allowed to deploy to `production`.
2. **Concurrency:** select **Run workflow** on `main` twice in a row. While the first run waits for approval, the second shows **Pending** with a note that it's waiting for a run in the same concurrency group. Approve the first; then the second starts. Reject the second (**Review deployments > Reject**) if you don't need it.

## Check your work

- The release run has two matrix build jobs from the reusable workflow and two uploaded artifacts (`app-node22-<n>` and `app-node24-<n>`).
- The deploy job waited for your approval and used the `SITE_NAME` environment variable.
- A run from `try-deploy` couldn't deploy to `production`.
- A second run on `main` waited for the first.

## Clean up

Delete the `try-deploy` branch. `release.yml` runs on every push to `main`, so each later merge would start a run that waits for approval: open **Actions > release > ... > Disable workflow** (or remove its `push` trigger) and enable it again when you want to practise. After lab 08-1 adds a private-feed `.npmrc`, `npm install` in GitHub-hosted runs needs a feed token too. Nothing here costs money.

## Troubleshooting

- **`error parsing called workflow`:** a reusable workflow must have `on: workflow_call` and live in `.github/workflows/`. Reference it as `./.github/workflows/<file>.yml` from the same repository.
- **No Review deployments button:** you must be one of the required reviewers. If you ticked **Prevent self-review**, you can't approve runs you started.
- **`vars.SITE_NAME` is empty:** environment variables are only available to jobs that reference the environment.
- **Artifact name clash:** artifact names must be unique within a run, which is why the name includes the Node.js version.
