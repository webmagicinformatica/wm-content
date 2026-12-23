# Reusable pipelines: step, job and stage templates, extends templates and task groups

Twelve teams each have a pipeline that installs Node.js, restores packages, runs tests and scans the code. When the security team asks for one more scan, someone edits twelve files, and two are missed. YAML templates solve this: write the steps once, use them everywhere, and, with extends templates, make sure every pipeline that deploys to production actually uses the approved version.

## Include templates

A template is a YAML file that holds part of a pipeline. There are four kinds, by what they contain:

- **Steps** templates, inserted into a job's `steps`.
- **Jobs** templates, inserted into a stage's `jobs`.
- **Stages** templates, inserted into `stages`.
- **Variables** templates, inserted into `variables`.

A template declares typed **parameters**, and the caller passes values:

```yaml
# templates/node-build.yml
parameters:
- name: nodeVersion
  type: string
  default: '20.x'
- name: runTests
  type: boolean
  default: true

steps:
- task: NodeTool@0
  inputs:
    versionSpec: ${{ parameters.nodeVersion }}
- script: npm ci
- ${{ if eq(parameters.runTests, true) }}:
  - script: npm test
```

```yaml
# azure-pipelines.yml
steps:
- template: templates/node-build.yml
  parameters:
    nodeVersion: '22.x'
```

Templates are expanded when the pipeline is compiled, before the run starts. The run view shows the expanded steps, as if you had written them in one file.

## Template expressions

Inside templates you use template expressions, `${{ }}`:

- `${{ parameters.name }}` reads a parameter.
- `${{ if ... }}` inserts a block only when a condition is true, as with `runTests` above. `${{ else }}` and `${{ elseif ... }}` also exist.
- `${{ each item in parameters.list }}` repeats a block for every item, for example one deployment stage per region.

Because they run at compile time, these expressions can change the shape of the pipeline: which steps, jobs and stages exist at all.

## Templates from another repository

Shared templates usually live in their own repository. Declare it as a resource, then add `@alias` to the path:

```yaml
resources:
  repositories:
  - repository: templates
    type: git
    name: platform/pipeline-templates
    ref: refs/tags/v2.1.0

steps:
- template: steps/node-build.yml@templates
```

`type: git` means an Azure Repos repository named `project/repository`; for GitHub use `type: github` with a service connection. The `ref` **pins the version**: a tag or commit means a change to the templates can't silently change every pipeline. Without `ref`, the default branch is used.

## Extends templates

An include template adds pieces to your pipeline. An **extends template** works the other way round: your pipeline becomes a set of parameters passed to an approved template, which decides the overall structure.

```yaml
extends:
  template: secure-pipeline.yml@templates
  parameters:
    buildSteps:
    - script: npm ci
    - script: npm run build
```

The template can wrap your steps with mandatory ones, such as a credential scan before and a publish step after, and can use `${{ each }}` and `${{ if }}` to reject steps it doesn't allow.

To **enforce** it, add a **Required template** check to a protected resource, such as the production environment or a service connection. Any run that uses the resource must extend the named template from the named repository and ref, or the check fails and the stage doesn't run.

## Task groups

**Task groups** are the classic-pipeline way to reuse a sequence of tasks, created in the web UI from selected tasks. They aren't available in YAML pipelines. In YAML, step templates do the same job, with versioning and review through pull requests.

## Versioning and testing shared templates

- Tag releases of the template repository, such as `v2.1.0`, and have pipelines pin to a tag.
- Make changes on a branch and test them by pointing one pipeline's `ref` at that branch.
- Protect the template repository with branch policies, because a change to it changes every pipeline that follows it.
- Announce breaking changes and give teams time to move to the new tag.

## Worked example

A platform team keeps `pipeline-templates` with a steps template for Node.js builds and an extends template, `secure-pipeline.yml`, that adds a secret scan and an approved deployment stage. Application pipelines extend it at tag `v2.1.0`. The production environment has a Required template check for that file, so a pipeline that skips the template can still build, but it can't deploy to production.

## Try it

1. In a test repository, create `templates/hello.yml` with one parameter and a `script` step that prints it.
2. Call it twice from `azure-pipelines.yml` with different parameter values, run it, and see both steps in the log.
3. Add a boolean parameter and a `${{ if }}` block, run again with it set to false, and confirm the step is gone.
4. Clean up: delete the test pipeline and the files.

## Exam tips

- Reuse steps, jobs, stages or variables with include templates; reuse structure and enforce it with extends templates.
- Required template check plus extends template is how you force pipelines through an approved template.
- Reference another repository's template with `resources.repositories` and `file.yml@alias`; pin with `ref`.
- Task groups are classic only; templates replace them in YAML.
- `${{ if }}` and `${{ each }}` run at compile time.

## Key terms

- **Include template**: a file inserted into a pipeline's steps, jobs, stages or variables.
- **Extends template**: an approved template a pipeline is built on.
- **Required template check**: a check that blocks runs not built on a named template.
- **Task group**: a classic-pipeline set of reusable tasks.
