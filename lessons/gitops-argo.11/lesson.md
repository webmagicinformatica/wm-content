# Argo CD and Helm: charts, values and parameters

Your team already packages its app as a Helm chart. Now Argo CD will deploy it, and someone asks: "Do we still run `helm install`?" The answer is no. Argo CD uses Helm only to turn the chart into plain Kubernetes manifests. Argo CD then applies and tracks those manifests itself. That one fact explains where your values go, why `helm list` looks empty, and how hooks behave.

## How Argo CD picks a tool

When an Application points at a path in a Git repository, the repo server looks at the files in that path and decides how to render them.

| What it finds in the path | Tool it uses |
|---|---|
| A `Chart.yaml` file | Helm |
| A `kustomization.yaml` (or `kustomization.yml`, `Kustomization`) | Kustomize |
| Anything else | Plain YAML, called a directory source |

You can also choose the tool yourself by adding a `helm`, `kustomize` or `directory` block under `spec.source`.

## What happens to a chart

The repo server renders the chart with `helm template`, using the values you set on the Application. The output is ordinary manifests. The application controller compares them with the live cluster and applies them, exactly as it does for plain YAML.

This has some consequences:

- **No Helm release.** Helm never installs anything, so `helm list` shows nothing for the app. Argo CD keeps the history (`argocd app history`) and handles rollback.
- **Release name.** Helm still needs a release name while templating. It defaults to the Application's name; `releaseName` changes it.
- **Hooks are mapped.** Argo CD maps Helm hook annotations to its own hooks: `pre-install` and `pre-upgrade` become PreSync, `post-install` and `post-upgrade` become PostSync, and `hook-weight` becomes a sync wave. Some Helm hooks, such as test hooks, have no equivalent and are ignored. If a chart uses Argo CD hook annotations, all Helm hooks are ignored.
- **Every operation is a sync.** Argo CD can't tell a first install from an upgrade, so `pre-install` and `pre-upgrade` hooks run at the same time.

## Two places a chart can come from

| | Chart in a Git repository | Chart in a Helm repository |
|---|---|---|
| `repoURL` | The Git repository | The Helm chart repository (OCI registries work too) |
| Where the chart is | `path`: the chart's folder | `chart`: the chart's name |
| `targetRevision` | A branch, tag or commit | The chart version |

```yaml
source:
  repoURL: https://charts.example.com
  chart: my-app
  targetRevision: 1.4.0
```

For OCI registries, check the current documentation for the exact form of the address.

## The helm block

Values go in `spec.source.helm`:

- `valueFiles`: a list of values files, relative to the chart folder. They are applied in order, so the last file wins.
- `values`: inline values as one multi-line string.
- `valuesObject`: inline values as real YAML. This is easier to read and to diff.
- `parameters`: single name and value pairs, like `helm template --set`.
- `releaseName`: the release name used while templating.
- `skipCrds`: skip the custom resource definitions in the chart's `crds` folder.

## Which value wins

When the same key is set in several places, Argo CD applies a fixed order of precedence:

1. `parameters` (highest)
2. `valuesObject`
3. `values`
4. `valueFiles` (among them, the last file listed wins)
5. the chart's own `values.yaml` (lowest)

If you set both `valuesObject` and `values`, `valuesObject` wins and `values` is ignored.

## Chart from one place, values from another

A common need: the chart comes from a public Helm repository, but your values belong in your own Git repository, where they are reviewed and versioned. Use `spec.sources` (plural) instead of `spec.source`:

```yaml
spec:
  sources:
    - repoURL: https://charts.example.com
      chart: my-app
      targetRevision: 1.4.0
      helm:
        valueFiles:
          - $values/my-app/values-prod.yaml
    - repoURL: https://github.com/my-org/config.git
      targetRevision: main
      ref: values
```

The second source has `ref: values`, so `$values` in the first source means "the root of that repository". `$values` can only appear at the start of a path. When `sources` is set, Argo CD ignores `source`.

## Worked example

This Application deploys the `helm-guestbook` chart from the public Argo CD example apps repository:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: guestbook
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/argoproj/argocd-example-apps.git
    targetRevision: HEAD
    path: helm-guestbook
    helm:
      valueFiles:
        - values-production.yaml
      valuesObject:
        replicaCount: 3
      parameters:
        - name: replicaCount
          value: "2"
  destination:
    server: https://kubernetes.default.svc
    namespace: guestbook
```

Walk through it:

- The path has a `Chart.yaml`, so Argo CD uses Helm.
- `values-production.yaml` sets the Service type to `LoadBalancer`. Nothing else sets it, so that value stays.
- `valuesObject` asks for 3 replicas, but the parameter asks for 2. Parameters win, so 2 replicas run.
- The release name is `guestbook`, the Application's name.

## Try it

You need a cluster with Argo CD and a logged-in `argocd` CLI.

1. Create an app from the chart, with one parameter:
   ```bash
   argocd app create helm-demo \
     --repo https://github.com/argoproj/argocd-example-apps.git \
     --path helm-guestbook \
     --dest-server https://kubernetes.default.svc \
     --dest-namespace helm-demo \
     --sync-option CreateNamespace=true \
     --helm-set replicaCount=2
   ```
2. Sync it with `argocd app sync helm-demo`.
3. Run `kubectl get deploy -n helm-demo`. The Deployment shows 2 ready replicas.
4. Run `helm list -A`. The app doesn't appear, because Helm only rendered it.
5. Clean up: `argocd app delete helm-demo --yes`, then `kubectl delete namespace helm-demo`.

## Exam tips

- A `Chart.yaml` in the path means Helm; a `kustomization.yaml` means Kustomize; otherwise plain YAML.
- Argo CD renders charts with `helm template` in the repo server, so `helm list` is empty.
- Precedence: `parameters` > `valuesObject` > `values` > `valueFiles` > the chart's `values.yaml`.
- For a chart from a Helm repository, use `chart` instead of `path`, and `targetRevision` is the chart version.
- `ref` on one source and `$values` in another source's `valueFiles` bring values from a separate Git repository.

## Key terms

- **Repo server**: the Argo CD component that fetches sources and renders manifests.
- **Value file**: a YAML file of chart values, listed in `valueFiles`.
- **Parameter**: a single key and value that overrides chart values, like `--set`.
- **Multiple sources**: `spec.sources`, a list of sources combined into one Application.
- **`$values`**: a reference to the root of the source whose `ref` is `values`.
