# WorkflowTemplate, ClusterWorkflowTemplate and templateRef

Five teams each have a workflow that ends by sending a message to chat. Each team copied the same `notify` template into its own YAML. Now the message format has to change, and you must find and edit five copies. Argo Workflows avoids this with **WorkflowTemplates**: shared templates stored in the cluster that any workflow can call.

## A template and a WorkflowTemplate are different things

The names are confusing, so keep them apart:

- A **template** (lower case) is an entry in the `templates` list of a spec: a container, script, steps, DAG, resource or suspend definition. Every Workflow has at least one.
- A **WorkflowTemplate** is a Kubernetes **resource** (`kind: WorkflowTemplate`) that stores a workflow spec in the cluster. It holds templates of its own.

Creating a WorkflowTemplate runs nothing. It is a library entry. Pods only start when a Workflow uses it.

## What a WorkflowTemplate looks like

A WorkflowTemplate takes the same spec fields as a Workflow (the docs list `priority` as the exception). In fact, you can turn most Workflows into one by changing `kind: Workflow` to `kind: WorkflowTemplate` and giving it a fixed `name`:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: WorkflowTemplate
metadata:
  name: notify
  namespace: argo
spec:
  entrypoint: send
  arguments:
    parameters:
    - name: text
      value: "build finished"     # default for direct submits
  templates:
  - name: send
    inputs:
      parameters:
      - name: text
    container:
      image: busybox
      command: [echo]
      args: ["notify: {{inputs.parameters.text}}"]
```

WorkflowTemplates are **namespaced**: this one lives in `argo`, and workflows in `argo` can use it. You manage them with `argo template create`, `list`, `get` and `delete`, or with `kubectl get wftmpl`.

## Two ways to run one

**1. Submit the whole template as a workflow.** This needs an `entrypoint`:

```bash
argo submit -n argo --from workflowtemplate/notify -p text="deploy done"
```

Or write a small Workflow that points at it with `workflowTemplateRef`. Arguments you give are merged with the template's own:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: notify-
spec:
  workflowTemplateRef:
    name: notify
```

**2. Call one template from it with `templateRef`.** Inside a steps or DAG template, a step can use `templateRef` instead of `template`:

```yaml
- - name: tell-team
    templateRef:
      name: notify        # the WorkflowTemplate resource
      template: send      # the template inside it
    arguments:
      parameters:
      - name: text
        value: "tests passed"
```

`templateRef.name` is the resource, and `templateRef.template` is the template inside it. Arguments are passed as usual.

## ClusterWorkflowTemplate

A **ClusterWorkflowTemplate** is the same idea at **cluster scope**, like a ClusterRole compared with a Role. It has no namespace, and workflows in every namespace can use it.

To use one, add `clusterScope: true`:

```yaml
templateRef:
  name: notify-everyone
  template: send
  clusterScope: true
```

The same flag works on `workflowTemplateRef`. Manage them with `argo cluster-template` commands or `kubectl get cwft`.

| | WorkflowTemplate | ClusterWorkflowTemplate |
|---|---|---|
| Scope | One namespace | The whole cluster |
| Used by | Workflows in that namespace | Workflows in any namespace |
| templateRef | `name` and `template` | `name`, `template` and `clusterScope: true` |
| CLI | `argo template` | `argo cluster-template` |

## Worked example: one change, every caller

Say two workflows, `build-api` and `build-web`, both end with the `tell-team` step shown above. Both reach the same `send` template in `notify`.

1. You change the message format in `notify.yaml`, for example to `args: ["[ci] {{inputs.parameters.text}}"]`.
2. You apply it with `argo template update -n argo notify.yaml` (or Argo CD syncs it from Git).
3. The next run of `build-api` and the next run of `build-web` both print the new format. Neither workflow file changed.

Workflows that are already running keep the version they started with, because Argo stores the resolved spec in each Workflow when it starts. Only new runs pick up the change. If a workflow names a template that doesn't exist, it won't run, so check names with `argo template get` when something looks wrong.

## Defaults, parameters and versioning

- **Parameter defaults**: a `value` on an input parameter, or in `spec.arguments.parameters`, is the default. Callers and `-p` override it. An `enum` list on a parameter gives a drop-down when submitting from the UI.
- **`templateDefaults`**: a spec field that sets values such as `timeout` or `retryStrategy` for every template in the spec.
- **Versioning**: keep your WorkflowTemplates in Git and let Argo CD sync them into the cluster. Changes then go through review, and you can roll back.

## Try it

You need Argo Workflows in the `argo` namespace from the earlier labs.

1. Save the `notify` WorkflowTemplate above as `notify.yaml` and run `argo template create -n argo notify.yaml`.
2. Run `argo template list -n argo` and see `notify`.
3. Submit it directly: `argo submit -n argo --watch --from workflowtemplate/notify -p text=hello`.
4. Clean up: `argo delete -n argo --all` and `argo template delete -n argo notify`.

## Exam tips

- A template is an entry in a spec; a WorkflowTemplate is a namespaced resource that stores templates.
- `argo submit --from workflowtemplate/NAME` and `workflowTemplateRef` run a whole WorkflowTemplate; `templateRef` calls one template inside it.
- `templateRef` has `name`, `template` and, for a ClusterWorkflowTemplate, `clusterScope: true`.
- A ClusterWorkflowTemplate is cluster-scoped and usable from every namespace.

## Key terms

- **WorkflowTemplate**: a namespaced resource holding a reusable workflow spec.
- **ClusterWorkflowTemplate**: a cluster-scoped WorkflowTemplate.
- **templateRef**: a step or task field that calls a template in another WorkflowTemplate.
- **workflowTemplateRef**: a Workflow field that runs a whole WorkflowTemplate.
- **clusterScope**: set to `true` to point a reference at a ClusterWorkflowTemplate.
