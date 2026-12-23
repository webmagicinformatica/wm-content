# Multi-stage pipelines: dependsOn, conditions, parallel jobs and matrix

Your pipeline builds, then tests on Linux, then tests on Windows, then deploys. It takes forty minutes, but the two test runs don't need each other at all. Running them side by side, and deploying to production only from `main`, is a matter of telling Azure Pipelines how your stages and jobs depend on each other.

## Default order

- **Stages** run **one after another**, in the order they appear. Each stage implicitly depends on the one before it.
- **Jobs inside a stage** have no dependencies by default, so they **run in parallel**, as long as there are free agents and free parallel jobs.
- **Steps inside a job** always run in order on one agent.

## dependsOn: fan-out and fan-in

`dependsOn` replaces the default order with the one you declare:

- `dependsOn: Build` on two stages makes both wait for Build and then run side by side: a **fan-out**.
- `dependsOn: [TestLinux, TestWindows]` makes a stage wait for both: a **fan-in**.
- `dependsOn: []` removes all dependencies, so the stage starts at once.

Jobs use the same keyword to run in a set order inside a stage.

```yaml
stages:
- stage: Build
  jobs:
  - job: Build
    steps:
    - script: echo "build"
- stage: TestLinux
  dependsOn: Build
  jobs:
  - job: Test
    pool:
      vmImage: ubuntu-latest
    steps:
    - script: echo "test on Linux"
- stage: TestWindows
  dependsOn: Build
  jobs:
  - job: Test
    pool:
      vmImage: windows-latest
    steps:
    - script: echo "test on Windows"
- stage: DeployStaging
  dependsOn:
  - TestLinux
  - TestWindows
  jobs:
  - job: Deploy
    steps:
    - script: echo "deploy to staging"
- stage: DeployProduction
  dependsOn: DeployStaging
  condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
  jobs:
  - job: Deploy
    steps:
    - script: echo "deploy to production"
```

Read the graph this produces: Build first; the two test stages side by side, each on its own operating system; staging once both tests pass; and production last, only for runs from `main`. A run from a feature branch still builds, tests and deploys to staging, and the production stage shows as skipped. Total time drops to Build plus the slower of the two test stages plus the deployments, instead of the sum of every stage.

## Conditions

Every stage and job has a condition. The default is `succeeded()`: run only if everything it depends on succeeded. You can replace it:

| Condition | Runs when |
|---|---|
| `succeeded()` | Dependencies succeeded (the default) |
| `failed()` | A dependency failed, for example a rollback or notification stage |
| `succeededOrFailed()` | Dependencies finished, unless the run was cancelled |
| `always()` | Always, even after cancellation, for example clean-up |
| `and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))` | Dependencies succeeded and the branch is `main` |

When you write your own condition, include `succeeded()` in it if you still want earlier failures to stop the stage. A condition without it can run after a failure.

## Matrix and parallel strategies

A **matrix** runs the same job once for each combination of values:

```yaml
jobs:
- job: Test
  strategy:
    matrix:
      linux:
        imageName: ubuntu-latest
      windows:
        imageName: windows-latest
    maxParallel: 2
  pool:
    vmImage: $(imageName)
  steps:
  - script: npm test
```

Each entry becomes a copy of the job with its own variables, here a Linux and a Windows run. You can add a runtime version, such as Node 20 and Node 22, in the same way. `maxParallel` limits how many copies run at once.

`strategy: parallel: 4` runs four identical copies of a job. Each copy gets the predefined variables `System.JobPositionInPhase` and `System.TotalJobsInPhase`, which a test runner can use to take its own **slice** of the tests.

## Passing values between jobs and stages

A step can publish an output variable with a name, and a later job reads it through its dependencies:

```yaml
jobs:
- job: Version
  steps:
  - script: echo "##vso[task.setvariable variable=appVersion;isOutput=true]1.4.$(Build.BuildId)"
    name: setver
- job: Package
  dependsOn: Version
  variables:
    appVersion: $[ dependencies.Version.outputs['setver.appVersion'] ]
  steps:
  - script: echo "Packaging $(appVersion)"
```

Across stages, use `stageDependencies.<stage>.<job>.outputs['<step>.<variable>']` in the same way.

## Parallel jobs are what you pay for

Parallel stages, matrix copies and sliced tests only run at the same time if your organization has enough **parallel jobs** and free agents. Otherwise they queue. More parallel jobs mean more concurrent work, so weigh the time saved against the cost on the pricing page.

## Try it

1. In a test pipeline, create stages Build, TestA and TestB, where both tests use `dependsOn: Build`, and a Final stage that depends on both.
2. Run it and look at the stage graph: TestA and TestB sit side by side.
3. Add a condition to Final so it runs only on `main`, then run from another branch and see it skipped.
4. Clean up: delete the test pipeline.

## Exam tips

- Stages are sequential by default; jobs in a stage are parallel by default.
- `dependsOn` with a list creates fan-in; `dependsOn: []` starts a stage immediately.
- Custom conditions replace `succeeded()`, so include it when you need it.
- Matrix for combinations, `maxParallel` to limit them, `parallel` to slice tests.
- Concurrency is capped by your parallel jobs.

## Key terms

- **dependsOn**: declares which stages or jobs must finish first.
- **Fan-out / fan-in**: one stage starting several, and several feeding one.
- **Matrix**: a strategy that runs a job once per set of values.
- **Output variable**: a value a step publishes for later jobs or stages.
