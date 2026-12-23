# Template types: container, script, resource, suspend, HTTP and plugin

Your pipeline needs four new steps: run a short Python calculation, create a ConfigMap for the next job, wait for a manager to approve the release, and call a chat webhook when it is done. You could build a container image for each one. Argo Workflows offers a better fit for every case, because a template can be more than "run this image".

## Two families of templates

Every entry in `spec.templates` has a `name` and exactly one type field. The types fall into two groups.

**Template definitions** do the work:

- `container`, `script`, `resource`, `suspend`, `http`, `plugin` and `containerSet`.

**Template invocators** call other templates and control the order:

- `steps`: a list of step groups. Groups run one after another; steps inside a group run in parallel.
- `dag`: a set of tasks with dependencies between them.

Steps and DAGs have their own topics. Here we look at the definitions.

## container

The most common type. You give an image, a command and arguments, exactly like a container in a pod spec.

```yaml
- name: hello
  container:
    image: busybox
    command: [echo, "hello argo"]
```

The container's standard output is saved as `outputs.result`, up to a size limit.

## script

A `script` is a container plus inline source code. Argo writes the `source` to a temporary file and passes that file to the `command`, which should be an interpreter such as `python` or `bash`.

```yaml
- name: random
  script:
    image: python:3.12-alpine
    command: [python]
    source: |
      import random
      print(random.randint(1, 100))
```

Whatever the script prints to standard output becomes `outputs.result`. A later step can read it as `{{steps.random.outputs.result}}`. Choose `script` when the logic is a few lines and you do not want to build an image for it.

## resource

A `resource` template creates or changes a Kubernetes object, as if `kubectl` ran inside the workflow. `action` is one of `create`, `apply`, `patch`, `delete`, `replace` or `get`.

```yaml
- name: make-config
  resource:
    action: create
    manifest: |
      apiVersion: v1
      kind: ConfigMap
      metadata:
        name: "{{workflow.name}}"
      data:
        source: argo
```

For objects that run for a while, such as a Job, add `successCondition` and `failureCondition`, for example `successCondition: status.succeeded > 0`. The step waits until one of them is true. The pod's service account needs permission for the action, and objects created this way are not deleted with the workflow unless you set an owner reference.

## suspend

A `suspend` template pauses the workflow. With `suspend: {}` it waits until someone runs `argo resume` or clicks **Resume** in the UI. With a duration it waits and then continues on its own:

```yaml
- name: approve
  suspend: {}
- name: wait-a-bit
  suspend:
    duration: "5m"
```

A suspend step creates no pod.

## http

An `http` template calls an HTTP endpoint without creating a pod for the step. The request is made by the **agent**, one extra pod per workflow that handles all its HTTP and plugin steps.

```yaml
- name: notify
  http:
    url: https://example.com/hooks/build
    method: POST
    body: "build done"
    successCondition: "response.statusCode == 200"
```

The response body becomes `outputs.result`. The agent needs its own permissions, which the quick-start manifests include.

## plugin

A `plugin` template runs an **executor plugin**: a small service, written in any language, that extends Argo with new step types such as sending a chat message. Plugins also run in the agent pod. They are turned off by default, and an administrator enables and installs them; check the current documentation.

## containerSet

A `containerSet` runs several containers inside **one** pod. They can share an `emptyDir` volume and can depend on each other. Use it for many small, fast steps where starting a new pod for each would cost more time than the work itself.

## A quick matching drill

| You need to... | Choose |
|---|---|
| Run a container image you already have | `container` |
| Run a short Python or bash snippet | `script` |
| Create a ConfigMap, a Job or another object | `resource` |
| Wait for a person to approve | `suspend` |
| Call a webhook or an API | `http` |
| Use a capability someone packaged as a plugin | `plugin` |
| Run several fast containers in one pod | `containerSet` |

## Try it

1. In a workflow with `entrypoint: main`, write a `main` template with `steps` that calls `random` (the script above) and then `approve` (`suspend: {}`).
2. Submit it with `argo submit -n argo hello-types.yaml`, then run `argo get -n argo @latest`. The workflow shows Running at the `approve` step.
3. Run `argo resume -n argo @latest` and watch it finish.
4. Clean up with `argo delete -n argo @latest`.

## Exam tips

- "Run inline Python" points to `script`; its standard output becomes `outputs.result`.
- "Create, patch or delete a Kubernetes object" points to `resource`, with `successCondition` and `failureCondition` for long-running objects.
- "Wait for approval" points to `suspend`; resume it with `argo resume`.
- `http` and `plugin` steps run in the agent, not in a pod of their own.
- `steps` and `dag` call other templates; they do no work themselves.

## Key terms

- **Template definition:** a template that does work, such as `container` or `script`.
- **Template invocator:** a template that calls others, `steps` or `dag`.
- **outputs.result:** a step's standard output, or an HTTP response body.
- **Agent:** the per-workflow pod that runs HTTP and plugin steps.
- **Executor plugin:** a service that adds a new template type.
