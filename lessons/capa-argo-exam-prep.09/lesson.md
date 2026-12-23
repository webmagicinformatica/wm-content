# Steps: running templates in sequence and in parallel

You have three jobs to run. First you fetch some data. Then you want two checks to run on that data at the same time, because neither needs the other. Last, you publish a report. A single container template can't express that order. A **steps** template can, and it does it with a shape that is easy to read once you know the trick.

## What a steps template is

A steps template is one of the template types in an Argo Workflows spec. Instead of running a container itself, it calls other templates in a set order.

The `steps` field is a **list of lists**:

- Each item of the **outer list** is a **step group**. Step groups run one after another, in order.
- Each item of an **inner list** is a **step**. All steps in the same group start together and run in parallel.
- The next group starts only when every step in the current group has finished.

So "sequence" comes from the outer list and "parallel" comes from the inner lists.

## Each step names a template and passes arguments

A step has a `name`, the `template` it runs, and optional `arguments`:

```yaml
- name: check-a
  template: run-check
  arguments:
    parameters:
    - name: target
      value: "a"
```

The step name must be unique within the template. The template it calls can be a container, a script, another steps template or a DAG. It can also live in a WorkflowTemplate, which you reach with `templateRef`.

## The double-dash syntax

This is the part that trips people up. In YAML, a list inside a list can be written on one line with two dashes:

```yaml
steps:
- - name: fetch          # "- -" starts a new group
    template: fetch-data
- - name: check-a        # new group: runs after fetch
    template: run-check
  - name: check-b        # single dash: same group as check-a
    template: run-check
- - name: publish        # new group: runs after both checks
    template: publish-report
```

Read it like this:

- **`- -` (double dash)**: start a new step group, so this step runs after the previous group.
- **`-` (single dash), indented under a group**: add another step to the same group, so it runs in parallel with the others.

A common mistake is to write every step with a single dash under one group. Then all of them run at once. Another is to put a double dash in front of a step that should run in parallel, which silently makes it wait. When a workflow runs in the wrong order, check the dashes first.

## Worked example: fetch, two checks, publish

Here is a complete workflow for the situation at the start:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: steps-demo-
spec:
  entrypoint: main
  templates:
  - name: main
    steps:
    - - name: fetch
        template: say
        arguments: {parameters: [{name: msg, value: fetch}]}
    - - name: check-a
        template: say
        arguments: {parameters: [{name: msg, value: check-a}]}
      - name: check-b
        template: say
        arguments: {parameters: [{name: msg, value: check-b}]}
    - - name: publish
        template: say
        arguments: {parameters: [{name: msg, value: publish}]}
  - name: say
    inputs:
      parameters:
      - name: msg
    container:
      image: busybox
      command: [echo]
      args: ["{{inputs.parameters.msg}}"]
```

Drawn as rows, it has one box in the first row, two boxes side by side in the second and one box in the third. `argo get` shows the same tree: `check-a` and `check-b` hang off one group and start at about the same time.

## Step status and continueOn

Each step ends with a phase such as `Succeeded`, `Failed` or `Error`. By default, if a step fails, its group fails, the groups after it do not run (they show as `Omitted`), and the workflow ends `Failed`.

You can change that per step with `continueOn`:

```yaml
- - name: optional-lint
    template: lint
    continueOn:
      failed: true     # carry on if the step fails (non-zero exit code)
      error: true      # carry on if the step has an error, such as a pod problem
```

- `failed: true` covers a step that ran and exited with a non-zero code.
- `error: true` covers errors other than a non-zero exit, for example when the pod could not be created.
- The step itself still shows `Failed` or `Error`, but its group counts as passed, so the next group runs and the workflow can still end `Succeeded`.

Use `continueOn` for work that is useful but not essential, such as an optional lint or a notification.

## When steps are clearer than a DAG

Steps and DAGs can describe the same work. Steps suit **simple, mostly linear pipelines with a few parallel parts**, because the YAML reads top to bottom like the run itself. When many tasks depend on different combinations of other tasks, a DAG is easier to maintain, because you only state each task's dependencies.

## Try it

You need the Argo Workflows install in the `argo` namespace from the earlier labs.

1. Save the worked example as `steps-demo.yaml`.
2. Submit it and watch it: `argo submit -n argo --watch steps-demo.yaml`.
3. Run `argo get -n argo @latest` and check that `check-a` and `check-b` sit in the same group.
4. Change the dash in front of `check-b` to a double dash, submit again and see that it now runs after `check-a`.
5. Clean up: `argo delete -n argo --all`.

## Exam tips

- `steps` is a list of lists: outer items run in sequence, inner items run in parallel.
- `- -` starts a new step group; a single `-` under it adds a parallel step to the same group.
- Without `continueOn`, a failed step stops later groups and the workflow ends `Failed`.
- `continueOn.failed` covers a non-zero exit code; `continueOn.error` covers other errors.

## Key terms

- **Steps template**: a template that runs other templates in ordered groups.
- **Step group**: one item of the outer list; its steps run in parallel.
- **Step**: one call to a template, with a name and optional arguments.
- **continueOn**: a step setting that lets the template carry on after the step fails or errors.
- **Omitted**: the phase of steps that never ran because an earlier group failed.
