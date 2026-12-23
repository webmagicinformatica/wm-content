# The Application resource: source, destination and project

Argo CD is installed and you want it to deploy something. You have to tell it three things: where the manifests are, where they should run, and which set of rules applies. You say all of that in one small YAML file, an **Application**. Once you can read and write one, most of Argo CD makes sense.

## What an Application is

An Application is a Kubernetes **custom resource** that Argo CD adds to the cluster:

- `apiVersion: argoproj.io/v1alpha1`
- `kind: Application`
- it lives in the `argocd` namespace by default, the namespace where Argo CD is installed. (Argo CD can be set up to accept Applications in other namespaces, but that is an opt-in feature.)

The namespace of the Application object itself is not where your app runs. That is set by the destination.

## The main fields

### spec.source: where the manifests come from

| Field | Meaning |
|---|---|
| `repoURL` | The Git repository (or Helm repository) URL |
| `targetRevision` | What to deploy: a branch, a tag or a commit SHA. `HEAD` means the default branch. For a Helm repository, it is the chart version. |
| `path` | The folder inside the Git repository that holds the manifests |
| `chart` | Instead of `path`: the chart name, when `repoURL` is a Helm chart repository |

A branch moves when new commits arrive, so Argo CD follows it. A tag or a commit SHA pins the app to one exact version.

For a chart in a Helm repository, the source looks like this:

```yaml
  source:
    repoURL: https://charts.example.com
    chart: my-chart
    targetRevision: 1.2.0
```

### spec.destination: where it runs

- `server`: the API server URL of the target cluster. **`https://kubernetes.default.svc`** is the cluster Argo CD itself runs in.
- or `name`: the cluster's name as registered in Argo CD. The cluster Argo CD runs in is called `in-cluster`. Use `server` or `name`, not both.
- `namespace`: the namespace for namespaced resources that don't set their own.

Other clusters must first be registered, for example with `argocd cluster add`.

### spec.project: which rules apply

`project` names the **AppProject** the Application belongs to. The project limits which repositories, clusters, namespaces and kinds it may use. The built-in `default` project allows everything.

## Worked example: the guestbook

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: guestbook
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: https://github.com/my-org/argocd-example-apps.git
    targetRevision: HEAD
    path: guestbook
  destination:
    server: https://kubernetes.default.svc
    namespace: guestbook
```

Read it top to bottom:

1. It is an Application called `guestbook`, stored in the `argocd` namespace.
2. It belongs to the `default` project.
3. Its manifests are the `guestbook` folder of the repository, at the latest commit on the default branch.
4. It deploys them to the same cluster, into the `guestbook` namespace.
5. The finalizer means that deleting it also deletes what it deployed (see below).

A new Application starts **OutOfSync**: Argo CD has compared Git with the cluster, but has not applied anything yet. You sync it to deploy.

## Three ways to create one

- **The web UI**: **+ New App**, then fill in the General, Source and Destination sections.
- **The CLI**:
  ```bash
  argocd app create guestbook \
    --repo https://github.com/my-org/argocd-example-apps.git \
    --path guestbook \
    --dest-server https://kubernetes.default.svc \
    --dest-namespace guestbook
  ```
- **Declaratively**: `kubectl apply -n argocd -f guestbook-app.yaml`. This is the GitOps way: the Application manifest itself can live in Git and be reviewed like anything else.

All three create the same Kubernetes object, which you can see with `kubectl get applications -n argocd`.

## The resources finalizer and deletion

What happens to the Deployment and Service when you delete an Application depends on the finalizer `resources-finalizer.argocd.argoproj.io`:

| | With the finalizer | Without it |
|---|---|---|
| Delete the Application | Argo CD first deletes the resources it deployed (a cascading delete), then the Application | Only the Application goes; the deployed resources keep running |

`argocd app delete` cascades by default and adds the finalizer for you; `--cascade=false` keeps the resources. With `kubectl delete`, the finalizer on the object decides. There is also a `resources-finalizer.argocd.argoproj.io/background` variant that uses background cascading deletion.

## Try it

On a test cluster with Argo CD:

1. Save the guestbook YAML above as `guestbook-app.yaml`, with `repoURL` pointing at `https://github.com/argoproj/argocd-example-apps.git` or your own fork.
2. Run `kubectl create namespace guestbook` and `kubectl apply -n argocd -f guestbook-app.yaml`.
3. Run `argocd app get guestbook` and see Sync Status OutOfSync.
4. Run `argocd app sync guestbook`, then `kubectl get all -n guestbook`.
5. Clean up: `argocd app delete guestbook --yes` (the finalizer removes the Deployment and Service), then `kubectl delete namespace guestbook`.

## Exam tips

- An Application is `argoproj.io/v1alpha1`, `kind: Application`, normally in the `argocd` namespace.
- `targetRevision` is a branch, a tag or a commit; for a Helm repository it is the chart version.
- `https://kubernetes.default.svc` (name `in-cluster`) means the cluster Argo CD runs in.
- No project set in the UI or CLI means the `default` project.
- With `resources-finalizer.argocd.argoproj.io`, deleting the Application deletes its resources; without it, they stay.

## Key terms

- **Application**: the Argo CD resource that links a source to a destination.
- **Source**: the repository, revision and path (or chart) of the manifests.
- **Destination**: the cluster and namespace to deploy to.
- **AppProject**: a group of Applications with shared limits.
- **Cascading delete**: deleting an object together with the objects it owns.
