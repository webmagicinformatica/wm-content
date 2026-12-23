# Lab: Build and deploy with a multi-stage YAML pipeline, a template and an environment approval

## Goal

Build `az401-app` from GitHub with Azure Pipelines, using a step template, a test matrix and a deployment job that waits for your approval.

## Where and cost

- Your free Azure DevOps organization and GitHub account, in the browser.
- About 40 minutes. Nothing here costs money.
- You need a Microsoft-hosted parallel job (from the free grant). If you don't have one yet, register a self-hosted agent on your computer (**Project settings > Agent pools > Default > New agent** shows the steps) and use `pool: name: Default` instead of `vmImage`.

## Before you start

Continue with `az401-lab` and `az401-app`. The repository needs a `package.json`; if it has none, create one in GitHub with:

```json
{
  "name": "az401-app",
  "version": "0.1.0",
  "scripts": {
    "build": "echo build ok",
    "test": "echo tests ok"
  }
}
```

## Create the pipeline from GitHub

1. In `az401-lab`, go to **Pipelines > New pipeline**.
2. Choose **GitHub (YAML)** and authorize if asked. Select `az401-app`.
3. If GitHub asks you to install the **Azure Pipelines** app, choose **Only select repositories**, pick `az401-app` and select **Approve and install**.
4. On **Configure your pipeline**, choose **Node.js**. Don't run it yet: select the arrow next to **Save and run** and choose **Save**. The file `azure-pipelines.yml` is committed to `main` (or to a branch through a pull request if your ruleset requires it).

## Add a step template

In GitHub, create `templates/build-steps.yml`:

```yaml
parameters:
  - name: nodeVersion
    type: string
    default: '22.x'

steps:
  - task: NodeTool@0
    inputs:
      versionSpec: ${{ parameters.nodeVersion }}
    displayName: 'Use Node.js ${{ parameters.nodeVersion }}'
  - script: npm install
    displayName: 'npm install'
  - script: npm run build
    displayName: 'npm run build'
```

## Write the stages

Replace the contents of `azure-pipelines.yml` with:

```yaml
trigger:
  branches:
    include:
      - main

pool:
  vmImage: ubuntu-latest

stages:
  - stage: Build
    jobs:
      - job: Build
        steps:
          - template: templates/build-steps.yml
            parameters:
              nodeVersion: '22.x'

  - stage: Test
    dependsOn: Build
    jobs:
      - job: Test
        strategy:
          matrix:
            node22:
              nodeVersion: '22.x'
            node24:
              nodeVersion: '24.x'
        steps:
          - task: NodeTool@0
            inputs:
              versionSpec: $(nodeVersion)
          - script: npm install && npm test
            displayName: 'npm test on Node.js $(nodeVersion)'

  - stage: Deploy
    dependsOn: Test
    jobs:
      - deployment: DeployStaging
        environment: staging
        strategy:
          runOnce:
            deploy:
              steps:
                - script: echo "Deploying build $(Build.BuildNumber) to staging"
```

Commit the change. The matrix job uses a macro variable because matrix values are set at run time.

## Add an approval on the environment

1. The first run creates the `staging` environment automatically. To add the check first, go to **Pipelines > Environments > New environment**, name it `staging`, choose **None** and select **Create**.
2. Open `staging`, select **More actions (...)** > **Approvals and checks** > **+** > **Approvals**.
3. Add yourself under **Approvers** and select **Create**.

## Run and approve

1. Go to **Pipelines**, open the pipeline and select **Run pipeline > Run**.
2. Watch **Build**, then **Test** with two jobs, `node22` and `node24`.
3. **Deploy** shows **Waiting**. Select **Review**, then **Approve**. The deployment job runs and prints the build number.
4. The first time, you may also need to select **Permit** so the pipeline can use the environment.

## See the check on GitHub

1. In GitHub, edit `README.md` on a new branch and open a pull request.
2. In the pull request's checks area, an **Azure Pipelines** check appears and runs.

## Check your work

- A run shows three stages and two matrix jobs in **Test**.
- **Deploy** waited for your approval and then succeeded.
- The GitHub pull request lists the Azure Pipelines check.

## Clean up

Keep the pipeline and the `staging` environment: later labs use them. Nothing here costs money.
