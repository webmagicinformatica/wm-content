# The Workflow spec: entrypoint, templates, arguments and parameters

You open a colleague's Workflow file. It has six templates, a block of arguments and curly-brace expressions everywhere. Which template runs first? Where does the value in `{{inputs.parameters.message}}` come from? And how do you run it with a different message without editing the file? Once you can read the few fields that matter, any Workflow becomes easy to follow.

## The header

Every Workflow starts the same way:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: greet-
```

`generateName` gives each run a unique name, such as `greet-4mz9t`. You can use `name` instead, but then you can only submit the file once until you delete the old run.

## entrypoint and templates

- `spec.templates` is a list of every template in the Workflow. A **template** is a named unit of work: a container to run, a script, a Kubernetes resource to create, or a list of steps or DAG tasks that call other templates.
- `spec.entrypoint` names the template that runs **first**. The controller starts there, and everything else runs only because the entrypoint calls it, directly or through other templates.

A template that nothing calls never runs. If the entrypoint names a template that does not exist, the Workflow fails validation and does not start. You can override the entrypoint at submit time with `argo submit --entrypoint other-template`.

## Arguments and parameters

Parameters are how values flow into a Workflow and between templates.

- **Workflow arguments**, `spec.arguments.parameters`, are the inputs to the whole run. Each has a `name` and usually a `value`.
- **Template inputs**, `inputs.parameters`, declare what a template needs. A parameter can have a `default`, used when the caller passes nothing.
- When the entrypoint template declares an input with the same name as a workflow argument, the argument's value is passed to it.

Inside a template you read values with expressions in double curly braces:

- `{{inputs.parameters.message}}`: the template's own input.
- `{{workflow.parameters.message}}`: the workflow-level argument, readable from any template.
- `{{workflow.name}}`: the name of this run, one of many built-in variables.

Put these expressions in quotes in YAML, because a value that starts with `{` would otherwise be read as a map.

## A worked example

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: greet-
spec:
  entrypoint: main
  arguments:
    parameters:
    - name: message
      value: hello
  templates:
  - name: main
    inputs:
      parameters:
      - name: message
    container:
      image: busybox
      command: [echo, "{{inputs.parameters.message}}"]
```

The value flows in three hops: the workflow argument `message` has the value `hello`; the entrypoint `main` declares an input called `message`, so it receives `hello`; and the container's command uses `{{inputs.parameters.message}}`, so the pod runs `echo hello`.

To change the value without editing the file, override it at submit time:

```bash
argo submit -n argo --watch greet.yaml -p message=capa
```

Now the log shows `capa`. For many parameters, `--parameter-file params.yaml` reads them from a YAML or JSON file.

## Restricting values with enum

A parameter can list its allowed values with `enum`:

```yaml
arguments:
  parameters:
  - name: environment
    value: dev
    enum: [dev, staging, prod]
```

A value outside the list fails validation, and the UI shows the choices as a drop-down list when you submit.

## Other spec fields worth knowing

| Field | What it does |
|---|---|
| `serviceAccountName` | The service account the step pods run as |
| `volumes` | Volumes, such as a ConfigMap or a Secret, that templates can mount |
| `volumeClaimTemplates` | PersistentVolumeClaims created for this run, so steps can share files |
| `nodeSelector` | Schedules all step pods onto matching nodes |
| `activeDeadlineSeconds` | Fails the Workflow if it runs longer than this |
| `parallelism` | The most pods this Workflow runs at the same time |
| `podGC` | When step pods are deleted |
| `ttlStrategy` | When the finished Workflow is deleted |

Finally, an output parameter can set `globalName` to publish its value as a **global output**, readable as `{{workflow.outputs.parameters.<name>}}`.

## Try it

1. Save the worked example as `greet.yaml`.
2. Run `argo submit -n argo --watch greet.yaml` and check `argo logs -n argo @latest`: it prints `hello`.
3. Run it again with `-p message=capa` and check that the log prints `capa`.
4. Change the container's command to use `{{workflow.parameters.message}}` instead, and submit once more. The result is the same.
5. Clean up with `argo delete -n argo --all`.

## Exam tips

- `spec.entrypoint` names the first template to run; `spec.templates` lists them all.
- `argo submit -p name=value` overrides a value in `spec.arguments.parameters`.
- Know the difference between `{{inputs.parameters.x}}` (inside one template) and `{{workflow.parameters.x}}` (the whole Workflow).
- `default` belongs to an input; `value` sets an argument; `enum` limits the allowed values.
- `activeDeadlineSeconds` limits run time, `parallelism` limits concurrent pods.

## Key terms

- **Entrypoint:** the template a Workflow starts with.
- **Template:** a named unit of work in `spec.templates`.
- **Argument:** a value passed in, at workflow level or from one template to another.
- **Input parameter:** a value a template declares that it needs.
- **Global output:** an output parameter published with `globalName` for the whole Workflow.
