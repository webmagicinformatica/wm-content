# Passing outputs between steps: output parameters and results

A build step works out a version number, such as `1.4.2`. The next step needs that number to tag an image, and a later step needs it to write release notes. Each step runs in its own pod, so they share no memory and no variables. Argo Workflows passes small values between steps with **output parameters** and **results**.

## Two ways a step can produce a value

| | Output parameter | Result |
|---|---|---|
| Comes from | A file in the container, or a field of a resource | The step's standard output |
| How many | As many as you declare | One per step |
| Declared with | `outputs.parameters` | Nothing: it's automatic for script and container templates |
| Read as | `outputs.parameters.NAME` | `outputs.result` |

## Output parameters from a file

You declare an output parameter in the template's `outputs` section. `valueFrom.path` names a file inside the container. When the container finishes, Argo reads the file and stores its contents as the parameter value.

```yaml
- name: get-version
  container:
    image: busybox
    command: [sh, -c]
    args: ["echo -n 1.4.2 > /tmp/version.txt"]
  outputs:
    parameters:
    - name: version
      valueFrom:
        path: /tmp/version.txt
```

A few details:

- Use `echo -n` (or `printf`) so the value has no trailing newline.
- If the file might be missing, add `valueFrom.default`. Without a default, a missing file fails the step.
- For a **resource template**, which creates a Kubernetes object, you can read a field of that object with `valueFrom.jsonPath`, for example `'{.metadata.name}'`.

## Results from standard output

For script and container templates, Argo captures standard output as `outputs.result`. You don't declare anything. The coin-flip script that prints `heads` is the classic case.

Results are meant for small values. The docs state that `result` captures up to 256 kilobytes of standard output; check the current documentation for the limit in your version. Keep logs and debug messages off standard output in steps whose result you use, or the extra text ends up in the value.

## Referencing outputs

A later step reads an output with a template tag. The prefix depends on the template type:

| In a | Parameter | Result |
|---|---|---|
| Steps template | `{{steps.NAME.outputs.parameters.P}}` | `{{steps.NAME.outputs.result}}` |
| DAG template | `{{tasks.NAME.outputs.parameters.P}}` | `{{tasks.NAME.outputs.result}}` |

`NAME` is the name of the step or task, not the name of the template it runs. That's the most common mistake.

## Worked example: pass a version to the next step

```yaml
- name: main
  steps:
  - - name: version
      template: get-version
  - - name: tag
      template: tag-image
      arguments:
        parameters:
        - name: v
          value: "{{steps.version.outputs.parameters.version}}"
- name: tag-image
  inputs:
    parameters:
    - name: v
  container:
    image: busybox
    command: [echo]
    args: ["tagging my-app:{{inputs.parameters.v}}"]
```

The `version` step writes `1.4.2` to a file. Argo reads the file and stores it. Before the `tag` step starts, Argo replaces the tag with `1.4.2`, and the second container prints `tagging my-app:1.4.2`. In the UI, the outputs appear on the node's summary.

## Global output parameters

Sometimes a value is needed far away, for example in an exit handler. Add `globalName` to the output parameter:

```yaml
outputs:
  parameters:
  - name: version
    globalName: release-version
    valueFrom:
      path: /tmp/version.txt
```

Any template can now read `{{workflow.outputs.parameters.release-version}}`, and the value appears in the workflow's status outputs.

## Exit codes for decisions

Each finished container or script step also has an exit code, read as `{{steps.NAME.exitCode}}` or `{{tasks.NAME.exitCode}}`. Combine it with `continueOn` (so the workflow carries on after a non-zero exit) and a `when` condition to choose what runs next.

## When a value is too big

Parameters and results are for small values: an ID, a version, a short JSON list. For files, reports or datasets, use an **artifact**, which is stored in an artifact repository instead of in the workflow object.

## Try it

You need Argo Workflows in the `argo` namespace from the earlier labs.

1. Save the worked example in a workflow with entrypoint `main`, plus the `get-version` template.
2. Submit it: `argo submit -n argo --watch outputs.yaml`.
3. Run `argo logs -n argo @latest` and find `tagging my-app:1.4.2`.
4. Open the workflow in the UI and look at the outputs of the `version` node.
5. Clean up: `argo delete -n argo --all`.

## Exam tips

- `valueFrom.path` reads an output parameter from a file in the container; `valueFrom.jsonPath` reads one from a resource.
- `outputs.result` is a script or container step's standard output, for small values only.
- Reference outputs as `steps.NAME...` in steps templates and `tasks.NAME...` in DAGs, using the step or task name.
- `globalName` makes an output readable as `workflow.outputs.parameters.NAME`.

## Key terms

- **Output parameter**: a named value a template exports, often read from a file.
- **Result**: the captured standard output of a script or container step.
- **valueFrom**: where an output parameter's value comes from (`path`, `jsonPath`, `default` and others).
- **globalName**: exports an output parameter to the whole workflow.
- **Artifact**: a file or directory passed between steps through an artifact repository.
