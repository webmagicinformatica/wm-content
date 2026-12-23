# Installing Argo Workflows and running workflows with the CLI and the UI

A teammate asks you to rerun last night's failed data job, but only the step that broke, not the two hours of work before it. Another wants the same job run again with a different date. A third asks why the cluster has thousands of old pods. The `argo` CLI and the web UI answer all three, once you know which command does what.

## Installing Argo Workflows

Argo Workflows installs into a namespace, usually `argo`, from the manifests attached to each release:

```bash
ARGO_WORKFLOWS_VERSION="vX.Y.Z"   # choose a release on the releases page
kubectl create namespace argo
kubectl apply --server-side -n argo -f "https://github.com/argoproj/argo-workflows/releases/download/${ARGO_WORKFLOWS_VERSION}/quick-start-minimal.yaml"
```

- The **quick-start** manifest is for trying things out. It adds a MinIO artifact repository and sample permissions, and lets the UI open without a login.
- For real clusters, use `install.yaml` (cluster install) or `namespace-install.yaml`, then set up permissions and logins. The release's custom resource definitions are large, so the documentation uses `--server-side`.

Check the current quick-start documentation for the exact file names. Install the `argo` CLI from the release page as well.

## Submitting and watching workflows

| Command | What it does |
|---|---|
| `argo submit wf.yaml` | Creates a Workflow from a file |
| `argo submit --watch wf.yaml` | Creates it and shows progress until it finishes |
| `argo submit -p message=hi wf.yaml` | Overrides a workflow parameter |
| `argo submit --from workflowtemplate/my-tmpl` | Starts a run from an existing WorkflowTemplate |
| `argo list` | Lists Workflows with their status, age and duration |
| `argo get NAME` | Shows one Workflow and the tree of its steps |
| `argo logs NAME` | Prints the logs of its pods (`-f` to follow) |
| `argo watch NAME` | Follows a running Workflow |

Add `-n argo` to choose the namespace. Anywhere a Workflow name is expected, `@latest` means the most recent one.

## Changing a run

- `argo retry NAME`: reruns the **failed** steps of a finished Workflow. The same Workflow object is reused, and steps that already succeeded are kept.
- `argo resubmit NAME`: creates a **new** Workflow from the same spec and runs everything again. You can override parameters with `-p`.
- `argo stop NAME`: stops a running Workflow but still runs its **exit handlers**.
- `argo terminate NAME`: stops it immediately and does **not** run exit handlers.
- `argo suspend NAME` and `argo resume NAME`: pause a running Workflow and continue it later.
- `argo delete NAME`: deletes the Workflow and its pods. `argo delete --all` deletes every Workflow in the namespace.

## generateName, and why `kubectl apply` fails

Most Workflows use `metadata.generateName: hello-` instead of `name`. Kubernetes adds random characters, so every run gets a unique name such as `hello-x7k2p`. You can submit the same file many times.

`kubectl apply` needs a fixed name to compare with what is already in the cluster, so it refuses a manifest with only `generateName`. Use `argo submit` or `kubectl create -f wf.yaml` instead. The `argo` CLI also validates the YAML and can pass parameters, which `kubectl` cannot.

## The UI

Reach the Argo Server with a port-forward and open `https://localhost:2746` (the certificate is self-signed in a lab):

```bash
kubectl -n argo port-forward svc/argo-server 2746:2746
```

The Workflows page lists runs, and **Submit New Workflow** starts one. Click a run to see its **graph**: one node per step, coloured by phase. Click a node to open its panel: **SUMMARY** (phase, pod name, duration, and buttons for **LOGS** and **EVENTS**), **CONTAINERS** and **INPUTS/OUTPUTS**. Retry, resubmit, stop, terminate, suspend, resume and delete are buttons at the top of the run's page.

## Cleaning up automatically

By default, Argo deletes neither finished Workflows nor their pods. Two spec fields change that:

```yaml
spec:
  ttlStrategy:
    secondsAfterCompletion: 3600   # delete the Workflow 1 hour after it ends
    secondsAfterFailure: 86400     # keep failed runs longer for debugging
  podGC:
    strategy: OnPodCompletion      # delete each pod as soon as it finishes
```

- `ttlStrategy` deletes the **Workflow** object after a delay: `secondsAfterCompletion` (any end), `secondsAfterSuccess` or `secondsAfterFailure`.
- `podGC` deletes the **pods**. `strategy` is `OnPodCompletion`, `OnPodSuccess`, `OnWorkflowCompletion` or `OnWorkflowSuccess`. A `labelSelector` can limit which pods are removed.

Deleting a Workflow also deletes its pods. To set these for every Workflow, put them in `workflowDefaults` in the controller's ConfigMap. If you use the workflow archive, deleted Workflows stay visible there.

## Try it

With the quick-start install in the `argo` namespace and the port-forward running:

1. `argo submit -n argo --watch https://raw.githubusercontent.com/argoproj/argo-workflows/main/examples/hello-world.yaml`
2. `argo list -n argo`, then `argo get -n argo @latest` and `argo logs -n argo @latest`.
3. Open the UI, click the run and open the node's **LOGS**.
4. Run `argo resubmit -n argo @latest` and watch a second run appear in `argo list`.
5. Clean up with `argo delete -n argo --all`.

## Exam tips

- `argo retry` reruns failed steps in the same Workflow; `argo resubmit` creates a new Workflow.
- `argo stop` runs exit handlers; `argo terminate` does not.
- `-p name=value` on `argo submit` overrides a workflow parameter at submit time.
- A manifest with `generateName` needs `argo submit` or `kubectl create`, not `kubectl apply`.
- `ttlStrategy` deletes Workflows; `podGC` deletes pods. Nothing is deleted by default.

## Key terms

- **`@latest`:** a shortcut for the most recent Workflow in the namespace.
- **generateName:** a name prefix that Kubernetes completes with random characters.
- **Exit handler:** a template that runs when a Workflow ends, whatever the result.
- **ttlStrategy:** how long a finished Workflow is kept.
- **podGC:** when a Workflow's pods are deleted.
