# Variables, variable groups, runtime parameters and expressions

You copy a pipeline for a second app and change the app name in six places. A week later someone changes it in five. Variables and parameters fix that, but Azure Pipelines has three ways to read a variable, and each is evaluated at a different moment. Knowing which moment is the difference between a value that works and a blank one.

## Where variables come from

- **Defined in YAML** at pipeline, stage or job scope. A job-level value overrides a stage-level one, which overrides a pipeline-level one.
- **Predefined variables** that Azure Pipelines sets for every run, such as `Build.SourceBranch` (for example `refs/heads/main`), `Build.BuildId` and `System.DefaultWorkingDirectory`.
- **Variable groups** in **Pipelines > Library**, shared by many pipelines.
- **Set during the run** by a script, with a logging command.

## Three syntaxes, three moments

| Syntax | Example | Evaluated | Typical use |
|---|---|---|---|
| Macro | `$(appName)` | At runtime, just before a task runs | Task inputs and scripts |
| Template expression | `${{ variables.appName }}` | At compile time, before the run starts | Templates, parameters, conditional structure |
| Runtime expression | `$[variables.appName]` | At runtime | Conditions and variable values |

- A **macro** that can't be resolved stays as the literal text `$(appName)`, which is a useful clue when debugging.
- A **template expression** is expanded when the YAML is compiled, so it can't see values set by an earlier step. It is the only syntax that can change the shape of the pipeline.
- A **runtime expression** is evaluated as the run reaches it. It must be the whole right-hand side of a variable value.

## Variable groups and secrets

A **variable group** holds values that several pipelines share, such as an app name or a resource group. Reference it with `- group: octo-app-settings`. A group can also be **linked to Azure Key Vault**, so the values are read from the vault at run time instead of being stored in Azure DevOps.

Mark sensitive values as **secret** (the lock icon). Secret values are:

- masked as `***` in logs;
- not mapped into scripts' environment automatically: pass them explicitly with `env:`;
- not passed to pipeline runs triggered by pull requests from forks, by default.

Variable groups and Key Vault links also have security and pipeline permissions, so only approved pipelines can use them.

## Runtime parameters

Parameters are declared at the top of the file with a **type**, a **default** and optional **allowed values**:

```yaml
parameters:
- name: environment
  type: string
  default: staging
  values:
  - staging
  - production
```

When someone selects **Run pipeline**, they choose a value from a list. Parameters are fixed when the run is queued and can't change during it, and they are read with template expressions, such as `${{ parameters.environment }}`. Types include `string`, `number`, `boolean` and `object`, plus types for steps, jobs and stages that templates use.

## Conditions and output variables

A `condition` decides whether a step, job or stage runs. Common functions:

- `succeeded()` and `failed()` check the state of earlier work; `always()` runs regardless.
- `eq()`, `ne()`, `and()`, `or()`, `not()` and `contains()` build tests.

A script can set a variable for later steps with a logging command:

```bash
echo "##vso[task.setvariable variable=appVersion]1.4.$(Build.BuildId)"
```

Add `isOutput=true` and name the step to make it an **output variable** that later jobs and stages can read through their dependencies.

## Worked example

```yaml
variables:
- group: octo-app-settings
- name: buildConfiguration
  value: Release
- name: isMain
  value: $[eq(variables['Build.SourceBranch'], 'refs/heads/main')]

steps:
- script: echo "Building $(buildConfiguration) for ${{ parameters.environment }}"
- script: ./deploy.sh
  condition: and(succeeded(), eq(variables.isMain, 'true'))
  env:
    API_KEY: $(apiKey)
```

With the `environment` parameter above at the top of the file, this pipeline reads shared values from a group, uses a macro for the build configuration and a template expression for the parameter, works out `isMain` at runtime, and deploys only from `main`. The secret `apiKey` from the group reaches the script only through `env:`.

## Queue-time overrides

Variables defined in the pipeline's settings in the web UI can be marked **Let users override this value when running this pipeline**. That is convenient, but anyone who can queue the pipeline could then change it. Keep it off for anything sensitive, use runtime parameters with allowed values instead, and consider the project setting that limits which variables can be set at queue time.

## Try it

1. Create a variable group named `demo-settings` in **Pipelines > Library** with one plain value and one secret.
2. Reference it from a test pipeline and print the plain value with `$(name)`; print the secret and see `***` in the log.
3. Add a runtime parameter with two allowed values, then run the pipeline and choose one.
4. Clean up: delete the variable group and the test pipeline.

## Exam tips

- Macro `$( )` at runtime before a task; template `${{ }}` at compile time; runtime `$[ ]` for conditions.
- Template expressions can't read variables set during the run.
- Secrets are masked, need `env:` mapping in scripts, and aren't given to fork builds by default.
- Link a variable group to Azure Key Vault to keep secrets out of Azure DevOps.
- Use runtime parameters with allowed values instead of queue-time variable overrides.

## Key terms

- **Predefined variable**: set by Azure Pipelines for every run.
- **Variable group**: a shared set of variables in the Library.
- **Runtime parameter**: a typed value chosen when the run is queued.
- **Output variable**: a variable a step sets for later jobs or stages.
