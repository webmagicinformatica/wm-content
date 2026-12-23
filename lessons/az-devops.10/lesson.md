# Pipeline triggers: CI, pull request, scheduled and pipeline-completion triggers

A developer fixes a typo in the README, and twenty minutes of builds and tests run for it. Meanwhile the nightly build you wanted never runs, and nobody can say why. Both problems live in the same few lines at the top of an Azure Pipelines YAML file: the triggers.

## The four kinds of trigger

| Trigger | Keyword | Runs when |
|---|---|---|
| Continuous integration (CI) | `trigger` | Someone pushes to a matching branch or tag |
| Pull request (PR) | `pr` | A pull request is opened or updated (GitHub and Bitbucket Cloud) |
| Scheduled | `schedules` | A cron time arrives |
| Pipeline completion | `resources.pipelines` | Another pipeline finishes a run |

You can also start any pipeline by hand, which matters when you use runtime parameters.

## CI triggers

With no `trigger` section, a YAML pipeline runs on a push to any branch. You usually want to narrow that:

- `branches` with `include` and `exclude` lists, and wildcards such as `releases/*`.
- `paths` with `include` and `exclude`, so a change only under `docs` doesn't start a build.
- `tags` to run when a tag such as `v*` is pushed.
- `batch: true`: while a run is in progress, new pushes wait and then run together as one build, instead of one run per push.

`trigger: none` turns CI off completely. To skip CI for one push, put `[skip ci]` in the commit message.

## Pull request triggers

The `pr` keyword validates pull requests for repositories in **GitHub** and **Bitbucket Cloud**, with the same `branches` and `paths` filters. It does nothing for **Azure Repos**. There, you add a **build validation** branch policy on the target branch, which names the pipeline to run for each pull request. `pr: none` turns PR validation off.

## Scheduled triggers

```yaml
schedules:
- cron: "0 2 * * 1-5"
  displayName: Weeknight build
  branches:
    include:
    - main
  always: true
```

- Cron times are in **UTC**, so convert from your local time zone.
- `branches` says which branches get the scheduled run.
- By default a scheduled run happens only if the branch changed since the last successful scheduled run. `always: true` runs it anyway, which suits nightly security scans.
- A schedule is independent of CI: `trigger: none` with a `schedules` block gives a pipeline that runs only on its schedule.

## Pipeline-completion and resource triggers

When one pipeline should start after another, declare the upstream pipeline as a resource:

```yaml
resources:
  pipelines:
  - pipeline: app-build
    source: octo-app-ci
    trigger:
      branches:
        include:
        - main
```

`source` is the name of the upstream pipeline, and `app-build` is the alias you use in this file, for example to download its artifacts. When `octo-app-ci` completes a run on `main`, this pipeline starts. A common use is to keep build and deployment in separate pipelines.

Other resources can trigger too: `resources.repositories` can start a run when another Azure Repos repository changes, and `resources.containers` can start one when a new image is pushed to Azure Container Registry. Check the current documentation for which repository and registry types support triggers.

## Manual runs and runtime parameters

A pipeline can declare `parameters` with types, defaults and allowed values. When someone selects **Run pipeline**, they fill those in, for example the environment to deploy to. Triggered runs use the defaults.

## When a trigger seems to be ignored

Triggers can also be set in the web UI. Under **Edit > More actions > Triggers**, a pipeline can **override the YAML trigger** for CI or PR, and schedules defined in the UI replace the ones in YAML. If the file says one thing and the pipeline does another, check those settings first. Also check that the YAML on the branch that was pushed contains the trigger you expect: Azure Pipelines reads the trigger from that branch's version of the file.

## Worked example

A team wants builds only for real code changes on `main` and release branches, validation for every GitHub pull request, a weeknight build, and a deployment pipeline that runs after every successful build:

```yaml
trigger:
  batch: true
  branches:
    include:
    - main
    - releases/*
  paths:
    exclude:
    - docs

pr:
  branches:
    include:
    - main
```

The build pipeline has these blocks plus the `schedules` block shown earlier. A separate deployment pipeline sets `trigger: none` and declares the build as a `resources.pipelines` entry with a trigger on `main`.

## Try it

1. In a test pipeline, add a `trigger` with `paths: exclude: - docs`, then push a change only under `docs` and confirm no run starts.
2. Push a code change with `[skip ci]` in the commit message and confirm no run starts.
3. Add a `schedules` block a few minutes ahead in UTC with `always: true`, and watch the scheduled run appear.
4. Clean up: remove the schedule, or delete the test pipeline.

## Exam tips

- For Azure Repos, PR validation is a build validation branch policy, not the `pr` keyword.
- Cron schedules are in UTC; `always: true` runs even with no changes.
- `trigger: none` stops CI; schedules and pipeline-completion triggers still work.
- `batch: true` reduces runs on busy branches.
- When the YAML and the behaviour disagree, look for a UI override.

## Key terms

- **CI trigger**: starts a run when code is pushed.
- **Build validation**: an Azure Repos branch policy that runs a pipeline for each pull request.
- **Pipeline resource**: another pipeline this one consumes and can be triggered by.
- **Batching**: combining pushes made during a run into one later run.
