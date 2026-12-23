# Sensors: dependencies, filters, parameters and triggers

A webhook fires many times a day, but you only want a workflow when the message says "deploy", and you want the message itself inside the workflow. Another job should run only after two events have both arrived. All of this lives in one resource: the Sensor. It decides which events count and what happens next.

## What a Sensor holds

A `Sensor` (`argoproj.io/v1alpha1`) has two main lists:

- `dependencies`: the events it waits for
- `triggers`: the actions it runs when those events arrive

It also has a `template` for its pod, where `serviceAccountName` sets the identity its triggers act with.

## Dependencies

Each dependency names one event:

| Field | Meaning |
|---|---|
| `name` | your name for this dependency, used in conditions and parameters |
| `eventSourceName` | the `metadata.name` of the EventSource |
| `eventName` | the event's key inside that EventSource |

A Sensor can listen to one dependency or many.

### Conditions

By default a trigger runs only when **all** of the Sensor's dependencies have resolved. To change that, set `conditions` on the trigger template, a boolean expression of dependency names with `&&` and `||`:

```yaml
triggers:
  - template:
      name: both
      conditions: "dep01 && dep02"
  - template:
      name: either
      conditions: "(dep01 || dep02) && dep03"
```

`conditionsReset` can clear half-met conditions, for example at the end of each day.

## Filters

Filters sit on a dependency and decide whether an event counts, before any trigger runs. An event that fails its filters is simply dropped. There are five types:

- `data`: compare a field in the event data, by JSON path, type and value
- `exprs`: an expression over named fields, such as `a == "b" || c == 10`
- `context`: match CloudEvents context fields, such as `source` or `type`
- `time`: accept events only between a `start` and a `stop` time
- `script`: a small Lua script that returns true or false

The Sensor evaluates them in order (expr, data, context, time), and all must pass by default. Set `filtersLogicalOperator: or` on the dependency to accept an event when any one passes. An error, such as a missing path, counts as false.

```yaml
dependencies:
  - name: test-dep
    eventSourceName: webhook
    eventName: example
    filters:
      data:
        - path: body.message
          type: string
          value:
            - "hello"
            - "hey"
```

## Triggers

Each trigger has a `template` with a `name` and one trigger type:

- `argoWorkflow`: runs an Argo CLI operation on a workflow, with `operation: submit` (also `submit-from`, `resubmit`, `resume`, `retry`, `suspend`, `terminate`, `stop`)
- `k8s`: creates (or updates, patches, deletes) any Kubernetes resource, with `operation: create`
- `http`: calls a URL
- others: AWS Lambda, Kafka, NATS, Slack, Argo Rollouts, log and more

The resource a trigger creates comes from `source`. It can be inline (`resource`), in a ConfigMap (`configmap` with `name` and `key`), at a URL (`url`), in a Git repository (`git`) or in a file.

## Parameters: passing event data in

Parameters copy values from the event into the trigger's resource before it is created:

- `src.dependencyName`: which dependency's event to read
- `src.dataKey`: a path in the event data, such as `body.message`; `src.contextKey` reads the context instead, and `src.value` gives a default
- `dest`: the path in the resource to overwrite, such as `spec.arguments.parameters.0.value`
- `operation`: `overwrite` (the default), `append` or `prepend`

A worked example: the webhook receives `{"message":"hello events"}`, and the workflow prints it.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Sensor
metadata:
  name: webhook
spec:
  template:
    serviceAccountName: operate-workflow-sa
  dependencies:
    - name: test-dep
      eventSourceName: webhook
      eventName: example
  triggers:
    - template:
        name: hello-workflow
        argoWorkflow:
          operation: submit
          source:
            resource:
              apiVersion: argoproj.io/v1alpha1
              kind: Workflow
              metadata:
                generateName: hello-events-
              spec:
                entrypoint: print
                arguments:
                  parameters:
                    - name: message
                      value: placeholder
                templates:
                  - name: print
                    inputs:
                      parameters:
                        - name: message
                    container:
                      image: busybox
                      command: [echo]
                      args: ["{{inputs.parameters.message}}"]
          parameters:
            - src:
                dependencyName: test-dep
                dataKey: body.message
              dest: spec.arguments.parameters.0.value
```

The value `placeholder` is replaced by `hello events` before the workflow is submitted. With `dataKey: body`, you would get the whole body as JSON instead.

## Retries, rate limits and policies

These sit on each trigger, next to `template`:

- `retryStrategy`: `steps` (how many tries), `duration`, `factor` and `jitter` for back-off
- `rateLimit`: `unit` (`Second`, `Minute` or `Hour`) and `requestsPerUnit`; there's no limit unless you set one
- `policy`: how to decide the trigger succeeded, for example `k8s` labels such as `workflows.argoproj.io/phase: Succeeded` with a back-off, or allowed `status` codes for HTTP

## Try it

With the webhook EventSource, an EventBus and Argo Workflows installed (see the webhook lab):

1. Save the Sensor above as `sensor.yaml` and apply it in `argo-events`.
2. Port-forward the webhook Service and send `{"message":"hello events"}`.
3. Run `argo logs -n argo-events @latest` and see `hello events`.
4. Clean up: `kubectl delete sensor webhook -n argo-events` and `argo delete -n argo-events --all`.

## Exam tips

- A dependency is `name` plus `eventSourceName` plus `eventName`.
- With no `conditions`, a trigger waits for all dependencies; use `&&` and `||` to change that.
- Filters run on the dependency, before triggers: data, exprs, context, time, script.
- Parameters copy `src.dataKey` (such as `body.message`) into `dest` in the resource.
- `argoWorkflow` with `operation: submit` starts a workflow; `k8s` with `operation: create` creates any object.

## Key terms

- **Dependency**: an event a Sensor waits for.
- **Condition**: a boolean expression that combines dependencies for one trigger.
- **Filter**: a rule that drops events that don't match.
- **Parameter**: a mapping from event data to a field in the trigger's resource.
