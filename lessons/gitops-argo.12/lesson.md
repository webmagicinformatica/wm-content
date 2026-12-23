# Argo CD and Kustomize: bases, overlays, images and patches

You run the same app in dev, staging and production. The three copies differ in a few places: the number of replicas, the image tag, a label or two. If you copy the whole folder of YAML three times, the copies drift apart, and a fix made in one is forgotten in the others. Kustomize solves this with one shared base and a small overlay per environment. Argo CD has Kustomize built in, so each overlay can become its own Application.

## Kustomize in a minute

Kustomize builds manifests from a folder that contains a `kustomization.yaml` file. That file lists the resources to include and the changes to make to them.

```text
my-app/
  base/
    kustomization.yaml      # resources: deployment.yaml, service.yaml
    deployment.yaml
    service.yaml
  overlays/
    dev/kustomization.yaml
    staging/kustomization.yaml
    prod/kustomization.yaml
```

- The **base** holds the manifests every environment shares.
- Each **overlay** points at the base and adds its own changes: patches, a name prefix, an image tag, labels.

```yaml
# overlays/prod/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
namePrefix: prod-
images:
  - name: my-registry.example.com/my-app
    newTag: "1.4.0"
patches:
  - path: replicas.yaml
```

You can render an overlay yourself with `kubectl kustomize overlays/prod`. Argo CD's repo server does the same thing during a sync.

## One Application per overlay

Argo CD sees the `kustomization.yaml` in the path and uses Kustomize automatically. To deploy three environments, create three Applications, each pointing at its overlay:

| Application | `path` | Destination namespace |
|---|---|---|
| `my-app-dev` | `my-app/overlays/dev` | `dev` |
| `my-app-staging` | `my-app/overlays/staging` | `staging` |
| `my-app-prod` | `my-app/overlays/prod` | `prod` |

Each Application syncs, reports health and rolls back on its own. A change to the base reaches every environment; a change to one overlay reaches only that one.

## Kustomize options in the Application

You can also set Kustomize options in the Application itself, under `spec.source.kustomize`. They are applied on top of the overlay's `kustomization.yaml`:

- `namePrefix` and `nameSuffix`: added to every resource name. They override the prefix or suffix in `kustomization.yaml`.
- `images`: image overrides, such as `my-registry.example.com/my-app:1.4.1`.
- `commonLabels` and `commonAnnotations`: labels and annotations added to every resource.
- `namespace`: the namespace set on the resources.
- `replicas`: replica counts by resource name.
- `patches`: inline patches, written the same way as in `kustomization.yaml`.

## Worked example

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: my-app-prod
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/my-org/my-app.git
    targetRevision: main
    path: my-app/overlays/prod
    kustomize:
      images:
        - my-registry.example.com/my-app:1.4.1
      commonLabels:
        team: payments
      patches:
        - target:
            kind: Deployment
            name: my-app
          patch: |-
            - op: replace
              path: /spec/replicas
              value: 3
  destination:
    server: https://kubernetes.default.svc
    namespace: prod
```

The overlay sets tag `1.4.0`, but the Application's `images` entry wins, so `1.4.1` runs. Every resource gets the label `team: payments`, and the patch sets the Deployment to 3 replicas.

## Changing an image tag the GitOps way

The CLI can change an image without touching Git:

```bash
argocd app set my-app-dev --kustomize-image my-registry.example.com/my-app:1.4.2
```

This edits the Application object in the cluster. It is quick for an experiment, but nothing in Git records it. If the Application itself is managed from Git, the next sync of that manifest puts the old value back. The GitOps way is to commit the change: update the `images` entry in the overlay (for example with `kustomize edit set image`) or in the Application manifest, push, and let Argo CD sync it. A CI pipeline usually makes that commit after it builds a new image.

## Other tools: config management plugins

Helm, Kustomize and plain YAML are built in. For any other tool, Argo CD uses a **config management plugin** (CMP). A plugin runs as a sidecar container in the repo server pod. Its configuration, a `ConfigManagementPlugin` file named `plugin.yaml`, says how to generate manifests. An Application picks it with a `plugin` block, or the plugin's discovery rules match the files in the path.

## The default: a directory source

When a path has no `Chart.yaml` and no `kustomization.yaml`, Argo CD treats it as a **directory** of plain `.yaml`, `.yml` and `.json` files:

- By default only the top folder is read. `directory.recurse: true` includes subfolders.
- `directory.include` and `directory.exclude` take glob patterns such as `"*.yaml"`.
- Files ending in `.jsonnet` are evaluated as Jsonnet, with options under `directory.jsonnet`.

## Try it

You need a cluster with Argo CD and a logged-in `argocd` CLI.

1. Create an app from the example Kustomize folder, with a name prefix:
   ```bash
   argocd app create kust-demo \
     --repo https://github.com/argoproj/argocd-example-apps.git \
     --path kustomize-guestbook \
     --dest-server https://kubernetes.default.svc \
     --dest-namespace kust-demo \
     --sync-option CreateNamespace=true \
     --nameprefix demo-
   ```
2. Sync it with `argocd app sync kust-demo`.
3. Run `kubectl get deploy,svc -n kust-demo`. The names start with `demo-`, replacing the folder's own `kustomize-` prefix.
4. Clean up: `argocd app delete kust-demo --yes`, then `kubectl delete namespace kust-demo`.

## Exam tips

- A `kustomization.yaml` in the path makes Argo CD use Kustomize; point `path` at an overlay to deploy that environment.
- One Application per overlay is the usual pattern for dev, staging and production.
- `spec.source.kustomize.images` overrides an image tag; `namePrefix` and `nameSuffix` change resource names.
- `argocd app set --kustomize-image` changes only the live Application; commit to Git to make it last.
- Tools other than Helm, Kustomize and plain YAML need a config management plugin, which runs as a repo server sidecar.

## Key terms

- **Base**: the shared manifests that overlays build on.
- **Overlay**: a folder with its own `kustomization.yaml` that changes the base for one environment.
- **Patch**: a partial change to a resource, applied by Kustomize.
- **Config management plugin (CMP)**: a sidecar of the repo server that renders manifests with another tool.
- **Directory source**: a path of plain YAML, JSON or Jsonnet files.
