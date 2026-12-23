# Azure Pipelines YAML: stages, jobs, steps and tasks

You open a repository and find a file called `azure-pipelines.yml`. It is forty lines long, and somewhere in it is the reason the last build failed. Reading that file quickly comes down to one idea: every Azure Pipelines definition is a tree of stages, jobs and steps, and each level has one clear job to do.

## The hierarchy

A pipeline is built from four levels:

- **Pipeline**: the whole file. It holds triggers, variables and one or more stages.
- **Stage**: a major phase, such as Build, Test or Deploy. Stages run one after another by default.
- **Job**: a unit of work that runs on one agent. The jobs in a stage can run in parallel when agents are free.
- **Step**: one action inside a job. Steps run in order, on the same agent, in the same workspace.

You don't have to write every level. A pipeline with one stage can list `jobs:` at the top, and a pipeline with a single job can list `steps:` at the top. Azure Pipelines fills in the missing stage and job for you, which is why many small pipelines are only a trigger, a pool and a list of steps.

## Kinds of step

| Step | What it does |
|---|---|
| `task` | Runs a packaged action, named with a major version, such as `DotNetCoreCLI@2` or `AzureWebApp@1` |
| `script` | Runs a command line in the agent's default shell (Bash on Linux and macOS, cmd on Windows) |
| `bash`, `pwsh` | Runs a script in Bash or PowerShell Core, whatever the operating system |
| `checkout` | Fetches a repository; a regular job checks out its own repository by default, and `checkout: none` skips it |
| `publish`, `download` | Uploads or fetches a pipeline artifact |

A **task** is a tested building block with named inputs. The number after `@` is the major version: `@2` and `@1` can take different inputs, so check the task reference when you change it.

## Where the pipeline runs

The `pool` keyword chooses the agent:

- `pool: vmImage: ubuntu-latest` (or `windows-latest`, `macOS-latest`) uses a **Microsoft-hosted agent**: a fresh virtual machine for each job, thrown away afterwards.
- `pool: name: my-pool` uses a **self-hosted** agent pool that you or your platform team run.

You can set `pool` once for the whole pipeline, or per stage or job when one job needs Windows and another needs Linux.

## Passing files between stages with artifacts

Each job may run on a different machine, so files don't carry over by themselves. Publish what a later stage needs as a **pipeline artifact**, then download it where you need it. In a regular job, `download: current` fetches artifacts from the current run into `$(Pipeline.Workspace)`. Deployment jobs, which you'll meet with environments, download them automatically.

## Worked example

A small web app is built in one stage and deployed in the next:

```yaml
trigger:
- main

pool:
  vmImage: ubuntu-latest

stages:
- stage: Build
  jobs:
  - job: BuildApp
    steps:
    - task: DotNetCoreCLI@2
      inputs:
        command: publish
        publishWebProjects: true
        arguments: --configuration Release --output $(Build.ArtifactStagingDirectory)
    - publish: $(Build.ArtifactStagingDirectory)
      artifact: drop

- stage: Deploy
  jobs:
  - job: DeployApp
    steps:
    - checkout: none
    - download: current
      artifact: drop
    - task: AzureWebApp@1
      inputs:
        azureSubscription: my-service-connection
        appType: webAppLinux
        appName: octo-app
        package: $(Pipeline.Workspace)/drop/**/*.zip
```

Read it from the top. A push to `main` starts the run. Both stages use a Microsoft-hosted Ubuntu agent. The Build stage publishes the app as a zip and uploads it as the artifact `drop`. The Deploy stage starts only after Build succeeds, skips the checkout, downloads `drop` and deploys the zip to a web app through a service connection. In the run view you'll see exactly this shape: two stages, one job each, and the steps listed inside each job.

## Editing and validating

The file lives in your repository, so it is versioned with the code and changes through pull requests like any other file. In Azure DevOps, **Pipelines > Edit** opens a YAML editor with IntelliSense, a **task assistant** that writes a task's YAML from a form, and a **Validate** option that checks the file before you run it. A pull request that changes the pipeline gets the same review as a change to the code.

## Classic pipelines

Older projects may still use **classic** build and release pipelines, designed in the web UI. They still run, but new features arrive in YAML, and an organization or project setting under **Pipelines > Settings** can turn off creating new classic pipelines. Treat YAML as the way forward.

## Try it

1. In a test project, create a pipeline from a repository you own and choose **Starter pipeline**.
2. Wrap the steps in a `Build` stage and job, add a `publish` step, then add a `Deploy` stage that downloads the artifact and lists the files with `script: ls -R $(Pipeline.Workspace)`.
3. Use **Validate**, save, and open the run to see both stages and their steps.
4. Clean up: delete the pipeline under its **More actions** menu, and the branch if you made one.

## Exam tips

- Know the order: pipeline, stages, jobs, steps. Steps in a job share one agent; jobs may not.
- `vmImage` means Microsoft-hosted; `name` means a self-hosted pool.
- Files move between jobs and stages through pipeline artifacts, not the agent's disk.
- Tasks are pinned to a major version with `@`.
- YAML pipelines are code: reviewed in pull requests and versioned with the app.

## Key terms

- **Stage**: a major phase of a pipeline; stages run in sequence by default.
- **Job**: steps that run on one agent.
- **Task**: a packaged, versioned step with named inputs.
- **Pipeline artifact**: files published by one job for later jobs and stages.
- **Agent pool**: a set of agents a job can run on.
