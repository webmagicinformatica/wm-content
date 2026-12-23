# Domain review: Argo Workflows and Argo CD

Argo Workflows and Argo CD together make up 70% of the CAPA exam. Most of their questions are not hard, but many hide a small trap: a default you assumed, or two fields with similar names. This review walks through the facts to have at your fingertips and the traps that catch people.

## Argo Workflows: the core facts

**The spec.** A `Workflow` (`argoproj.io/v1alpha1`) usually uses `metadata.generateName` for a unique name, so you submit it with `argo submit` or `kubectl create`, not `kubectl apply`. `spec.entrypoint` names the first template; `spec.templates` lists them all; `spec.arguments.parameters` are workflow inputs you override with `argo submit -p name=value`.

**Template types.** Templates that do work: `container`, `script` (a container plus inline source), `resource` (create, apply, patch or delete a Kubernetes object), `suspend` (wait for a resume or a duration), `http` (call an endpoint without a pod), `plugin` and `containerSet` (several containers in one pod). Templates that call others: `steps` and `dag`.

**Steps vs DAG.** A `steps` template is a list of lists: the outer lists run in sequence, the items inside each one run in parallel. A `dag` template lists tasks with `dependencies` or a `depends` expression such as `A.Succeeded && B.Failed`; Argo works out the order and runs independent tasks in parallel.

**Loops and conditions.** `withItems` loops over a fixed list, `withSequence` over a number range, and `withParam` over a JSON list produced at run time. `when` skips a step unless its expression is true.

**Parameters vs artifacts.** Parameters carry small strings and JSON. Artifacts carry files and large data through an **artifact repository** (S3-compatible storage such as MinIO, or GCS, Azure Blob and others), configured in the `workflow-controller-configmap` or an `artifact-repositories` ConfigMap.

**Reuse and schedules.** A `WorkflowTemplate` is a namespaced library of templates; a `ClusterWorkflowTemplate` is the cluster-wide version; `templateRef` calls one template from them. A `CronWorkflow` wraps a workflow spec with a cron schedule and a `concurrencyPolicy` of `Allow`, `Forbid` or `Replace`.

**Reliability.** `retryStrategy` sets `limit`, `retryPolicy` (default `OnFailure`) and `backoff`. `activeDeadlineSeconds` sets a timeout. `onExit` names an exit handler that always runs and can read `{{workflow.status}}`.

## Worked example: a fan-out DAG

```yaml
dag:
  tasks:
    - name: split
      template: list-files
    - name: process
      depends: split
      template: process-file
      withParam: "{{tasks.split.outputs.result}}"
      arguments:
        parameters:
          - name: file
            value: "{{item}}"
    - name: report
      depends: process
      template: summarise
```

`split` prints a JSON list such as `["a.csv", "b.csv"]` to standard output. That output becomes `outputs.result`, `withParam` starts one `process` pod per item, and `report` runs when all of them are done. This is the map-reduce shape behind most data processing questions.

## Argo Workflows traps

- **A `WorkflowTemplate` doesn't run by itself.** You start it with `argo submit --from workflowtemplate/NAME` or a Workflow with `workflowTemplateRef`.
- **`withParam` needs JSON.** A plain line of text is not a list, and the step fails.
- **`outputs.result` is standard output** (up to 256 KB), not a file. Output parameters from a file use `valueFrom.path`.
- **The wait container uploads artifacts.** Each step pod has an `init` container that downloads input artifacts and a `wait` sidecar that saves outputs.

## Argo CD: the core facts

**Components.** `argocd-server` (API, UI and CLI access, auth and RBAC), `argocd-repo-server` (clones Git and renders plain YAML, Helm or Kustomize, with a cache) and `argocd-application-controller` (compares desired with live state, reports status and syncs). Also the ApplicationSet controller, the notifications controller, Redis and optional Dex for SSO.

**The Application.** `spec.source` (`repoURL`, `targetRevision`, `path`, or `chart` for a Helm repository), `spec.destination` (`server` or `name`, plus `namespace`) and `spec.project`. An `AppProject` limits `sourceRepos`, `destinations` and which kinds may be deployed; the `default` project allows everything.

**Status.** Sync status (`Synced`, `OutOfSync`, `Unknown`) and health status (`Healthy`, `Progressing`, `Degraded`, `Suspended`, `Missing`, `Unknown`) are independent.

**Sync.** `syncPolicy.automated` syncs on new commits; `prune` and `selfHeal` are extra switches. Sync options such as `CreateNamespace=true`, `ServerSideApply=true`, `PruneLast=true` and `ApplyOutOfSyncOnly=true` go in `syncPolicy.syncOptions` or a resource annotation. Phases run `PreSync`, `Sync`, `PostSync` (and `SyncFail` on failure); within a phase, the `argocd.argoproj.io/sync-wave` annotation orders resources, lowest first, default `0`.

**Reconciliation patterns.** By default Argo CD polls Git about every three minutes (a 120-second `timeout.reconciliation` plus up to 60 seconds of jitter); a Git webhook refreshes at once. **App of apps** is a parent Application whose path holds child Applications. An **ApplicationSet** generates Applications from generators: List, Cluster, Git, Matrix, Merge, SCM Provider and Pull Request.

## Argo CD traps

- **`prune` and `selfHeal` are off by default**, even with automated sync. Removing a file from Git leaves the resource running until you prune.
- **`helm list` is empty.** Argo CD renders charts with `helm template` and applies the output; it doesn't create Helm releases.
- **Refresh vs hard refresh.** Refresh compares Git with the cluster; a hard refresh also clears the repo server's manifest cache.
- **`ignoreDifferences` only affects the diff.** Add the `RespectIgnoreDifferences=true` sync option so a sync also leaves those fields alone.

## Try it

1. Without notes, write down the nine template types and the three Argo CD components.
2. Write one line each for prune, selfHeal, refresh and hard refresh.
3. Check your answers against this page, and add anything you missed to your gap list.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Run once per item from a list built at run time" means `withParam` with JSON.
- "Files between steps" means artifacts; "a short value" means a parameter.
- "Deleted from Git but still running" means prune is off.
- "Changed by hand and changed back" means selfHeal is on.
- "OutOfSync because an HPA changes replicas" means `ignoreDifferences`.

## Key terms

- **Template**: one step definition inside a workflow spec.
- **Artifact repository**: the storage Argo Workflows uses for artifacts.
- **Prune**: deleting live resources that are no longer in Git.
- **Self-heal**: syncing again when the live state drifts from Git.
