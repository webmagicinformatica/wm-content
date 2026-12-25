# Lab: Control when pipelines run: path filters, schedules, runtime parameters, variable groups and a pipeline-completion trigger

## Goal

Write a second YAML pipeline that shows each kind of trigger and variable the exam asks about: CI and PR triggers with path filters, a scheduled run, runtime parameters, a variable group with a secret, a runtime expression, an `extends` template, and a pipeline that starts when another one finishes.

## Where and cost

- Your Azure DevOps project `az401-lab` and the `az401-app` repository on GitHub, in the browser.
- About 35 minutes. Nothing here costs money (it uses your free parallel job).

## Before you start

- Lab 06-1 is done: the pipeline built from `azure-pipelines.yml` exists. Pipelines created from GitHub are often named `<your-account>.az401-app`; if yours is, open it, select **More actions (...) > Rename/move** and rename it to `az401-app`. Later labs refer to it by that name.
- You have a Microsoft-hosted parallel job, or a self-hosted agent as described in lab 06-1.
- Working alone? Lab 04-1's `protect-main` ruleset needs an approval you can't give yourself: add **Repository admin** to its **Bypass list** and merge with **Merge without waiting for requirements to be met**.
- Watch the lessons on triggers, expressions, variables and templates in this section.

## Step 1: Create a variable group with a secret

1. In `az401-lab`, go to **Pipelines > Library > + Variable group**.
2. **Variable group name:** `az401-shared`.
3. Add two variables:
   - `appName` = `az401-app`
   - `demoToken` = `not-a-real-token-123`, then select the lock icon to make it secret
4. Select **Save**. Open **Pipeline permissions** for the group and leave it restricted: you'll permit the pipeline on its first run.

## Step 2: Add an extends template

In `az401-app`, on a branch, create `templates/secure-job.yml`. A pipeline that `extends` a template can only add what the template allows, which is how platform teams enforce a standard shape:

```yaml
parameters:
  - name: steps
    type: stepList
    default: []

jobs:
  - job: Guarded
    pool:
      vmImage: ubuntu-latest
    steps:
      - script: echo "Standard pre-step from the template"
        displayName: 'Template: pre-step'
      - ${{ parameters.steps }}
      - script: echo "Standard post-step from the template"
        displayName: 'Template: post-step'
```

## Step 3: Write the triggers pipeline

Create `pipelines/triggers-demo.yml` on the same branch:

```yaml
trigger:
  branches:
    include:
      - main
  paths:
    include:
      - src/*
      - pipelines/triggers-demo.yml

pr:
  branches:
    include:
      - main
  paths:
    include:
      - src/*

schedules:
  - cron: '30 2 * * 1'
    displayName: Weekly Monday 02:30 UTC
    branches:
      include:
        - main
    always: false

parameters:
  - name: targetEnv
    displayName: Target environment
    type: string
    default: dev
    values:
      - dev
      - test
  - name: runSlowTests
    displayName: Run slow tests
    type: boolean
    default: false

variables:
  - group: az401-shared
  - name: buildConfig
    value: release
  - name: isMain
    value: $[eq(variables['Build.SourceBranch'], 'refs/heads/main')]

pool:
  vmImage: ubuntu-latest

stages:
  - stage: Show
    jobs:
      - job: Variables
        steps:
          - script: |
              echo "App: $(appName), config: $(buildConfig), target: ${{ parameters.targetEnv }}"
              echo "Is main: $(isMain)"
              echo "Reason: $(Build.Reason)"
            displayName: Print variables
          - script: echo "Secret length is ${#DEMO_TOKEN}"
            env:
              DEMO_TOKEN: $(demoToken)
            displayName: Use the secret
          - script: echo "Only on main"
            condition: eq(variables.isMain, 'true')
            displayName: Main-only step
          - ${{ if eq(parameters.runSlowTests, true) }}:
              - script: echo "Running slow tests"
                displayName: Slow tests
```

What each syntax does:

- `${{ }}` (template expression) is resolved when the pipeline is compiled, so the slow-tests step isn't even in the plan unless you tick the box.
- `$[ ]` (runtime expression) is evaluated when the job starts; `isMain` holds `True` or `False`.
- `$( )` (macro) is replaced just before a step runs.
- Secret variables aren't put into scripts' environment automatically: you map them with `env`.

Commit both files, open a pull request and merge it into `main`.

## Step 4: Create and run the pipeline with parameters

1. Go to **Pipelines > New pipeline > GitHub (YAML)**, pick `az401-app`, then **Existing Azure Pipelines YAML file**, branch `main`, path `/pipelines/triggers-demo.yml`. Select **Continue**, then the arrow next to **Run** > **Save**.
2. Open the pipeline's **More actions (...) > Rename/move** and name it `az401-triggers`.
3. Select **Run pipeline**. The form shows **Target environment** (dev/test) and **Run slow tests**. Pick `test`, tick **Run slow tests** and select **Run**.
4. The first run waits for permission to use `az401-shared`: select **View > Permit > Permit**.
5. Open the job's log:
   - **Print variables** shows `App: az401-app, config: release, target: test`, `Is main: True` and `Reason: Manual`.
   - **Use the secret** prints `Secret length is 20`, and the value never appears.
   - **Slow tests** ran because you ticked the box. Run again without ticking it: the step is gone from the job, not just skipped.

## Step 5: See the path filter work

1. In GitHub, edit `README.md` on `main` (or through a pull request). No `az401-triggers` run starts, because `README.md` isn't under `src/` or the pipeline file. The `az401-app` pipeline from lab 06-1 does run.
2. Add a file `src/version.txt` containing `1` through a pull request. The pull request shows an `az401-triggers` check (the `pr` trigger), and after merging a CI run starts.

## Step 6: Start a pipeline when another one finishes

1. On a branch, create `pipelines/after-ci.yml`. Replace `az401-app` in `source` if your lab 06-1 pipeline has another name:

   ```yaml
   trigger: none
   pr: none

   resources:
     pipelines:
       - pipeline: ci
         source: az401-app
         trigger:
           branches:
             include:
               - main

   extends:
     template: ../templates/secure-job.yml
     parameters:
       steps:
         - script: |
             echo "Triggered by: $(resources.pipeline.ci.pipelineName) run $(resources.pipeline.ci.runName)"
           displayName: Show the upstream run
   ```

2. Merge it, then create a pipeline from it as in step 4 and name it `az401-after-ci`.
3. Run the `az401-app` pipeline on `main` (approve its Deploy stage if lab 06-1's approval is still on). When it finishes, `az401-after-ci` starts by itself.
4. Its log shows **Template: pre-step**, **Show the upstream run** with the upstream pipeline's name and run number, and **Template: post-step**.

## Check your work

- `az401-triggers` showed the runtime parameter form, masked the secret, and left out the slow-tests step when the box wasn't ticked.
- A `README.md` change didn't start `az401-triggers`; a change under `src/` did.
- `az401-after-ci` started automatically after `az401-app` finished, and its log has the template's pre- and post-steps.
- **Pipelines > az401-triggers > More actions > Scheduled runs** lists the Monday 02:30 UTC schedule.

## Clean up

Keep the pipelines and the variable group for later labs. If you don't want a weekly run, the `always: false` setting already skips it when nothing has changed; you can also delete the `schedules` block. Nothing here costs money.

## Troubleshooting

- **"Variable group was not found or is not authorized":** open the waiting run and select **Permit**, or add the pipeline under the group's **Pipeline permissions**.
- **`az401-after-ci` never starts:** the `source` must be the exact pipeline name shown in **Pipelines**, and the upstream run must be on a branch in `include`. Pipeline-completion triggers use the YAML from the default branch.
- **The template isn't found:** template paths in `extends` are relative to the file that references them; `../templates/secure-job.yml` works from `pipelines/`.
- **Schedules not listed:** schedules are read from the YAML on the branches in `branches.include`; make sure the file is on `main`.
