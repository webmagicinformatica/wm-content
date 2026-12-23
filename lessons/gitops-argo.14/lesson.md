# App of apps: bootstrapping a cluster from one Application

A new cluster needs a dozen things before any team can use it: an ingress controller, cert-manager, monitoring, logging, and then the teams' own apps. You could create a dozen Applications by hand, one `kubectl apply` at a time. But then the list of what runs on the cluster lives in someone's shell history, not in Git. The **app of apps** pattern fixes that: one parent Application whose source contains other Application manifests.

## The idea

An Application can deploy any Kubernetes resource, and an Application is itself a Kubernetes resource. So you can point one Application, the **root** or **parent**, at a folder of Application manifests:

- The root Application's source is a folder of `Application` YAML (or a Helm chart or Kustomize folder that renders them).
- Its destination is the cluster Argo CD runs in, and the namespace where Argo CD reads Applications, usually `argocd`.
- When the root syncs, it creates the **child** Applications. Each child then deploys its own workload from its own source.

```text
root (path: apps/)
├── ingress-nginx   -> deploys the ingress controller
├── cert-manager    -> deploys cert-manager
├── monitoring      -> deploys Prometheus and Grafana
└── shop-frontend   -> deploys a team's app
```

The list of what belongs on the cluster is now a folder in Git. Adding an app is a pull request that adds one file.

## Bootstrapping a cluster

Bootstrapping means getting a new, empty cluster to its full desired state:

1. Install Argo CD.
2. Apply one root Application, by hand or from a script.
3. Argo CD creates every child Application, and the children deploy everything else.

From then on, all changes go through Git, including changes to the list of apps.

## A worked example: the apps chart

The public `argoproj/argocd-example-apps` repository has an `apps` folder that does this with Helm. It is a chart whose template loops over a list:

```yaml
# apps/templates/applications.yaml (simplified)
{{- range .Values.applications }}
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: {{ printf "example.%s" .name | quote }}
  namespace: argocd
  finalizers:
  - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: {{ $.Values.config.spec.source.repoURL }}
    targetRevision: {{ $.Values.config.spec.source.targetRevision }}
    path: {{ .path | default .name | quote }}
  destination:
    server: {{ $.Values.config.spec.destination.server | quote }}
    namespace: {{ .destination.namespace | default .name | quote }}
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
    automated:
      prune: true
      selfHeal: true
---
{{ end -}}
```

`apps/values.yaml` holds the repository URL, the target revision and the `applications` list, such as `guestbook`, `helm-guestbook` and `kustomize-guestbook`. Each list entry becomes one child Application called `example.<name>`. The root Application points at the `apps` path:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: root
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/my-org/argocd-example-apps.git
    targetRevision: HEAD
    path: apps
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  syncPolicy:
    automated:
      prune: true
```

You could write the same children as plain YAML files instead; Helm only saves repetition.

## Life cycle: adding, removing and deleting

- **Adding a child**: add its manifest (or list entry) and push. The root syncs and creates the new Application.
- **Removing a child**: with `prune: true` on the root, the root deletes the child Application. Without prune, the child keeps running and the root shows OutOfSync.
- **Deleting a child's workload**: the `resources-finalizer.argocd.argoproj.io` finalizer on a child means that deleting the child Application also deletes the resources it deployed. Without the finalizer, they stay behind.
- **Deleting the root**: a cascading delete of the root deletes the children, and their finalizers delete the workloads.

## Ordering children with sync waves

You can put `argocd.argoproj.io/sync-wave` annotations on the child Applications, for example cert-manager in wave `-1` and the apps that need certificates in wave `0`. There is a catch: Argo CD doesn't assess the health of `Application` resources by default, so the root won't wait for a child to become Healthy before the next wave. To make waves wait, add the custom health check for `argoproj.io/Application` that the Argo CD health documentation gives, in `argocd-cm`.

## Limits

- **Every child is written by hand.** Ten similar apps, or one app on twenty clusters, means many near-identical files. ApplicationSets generate those from a template instead.
- **The root repository is powerful.** Anyone who can push to it can create Applications, in any project the manifests name. Treat it as admin-only and review its pull requests carefully.

## Try it

1. Fork `argoproj/argocd-example-apps`. In `apps/values.yaml`, set `config.spec.source.repoURL` to your fork and keep only `guestbook` in `applications`. Commit and push.
2. Create the root: `argocd app create root --repo <your-fork-url> --path apps --dest-server https://kubernetes.default.svc --dest-namespace argocd`, then `argocd app sync root`.
3. Run `argocd app list`. You see `root` and `example.guestbook`.
4. Clean up: `argocd app delete root --yes`. The child and its workload are deleted; then run `kubectl delete namespace guestbook`.

## Exam tips

- App of apps is a parent Application whose source contains child Application manifests; its destination namespace is where Argo CD reads Applications, usually `argocd`.
- It is the classic way to bootstrap a cluster from one `kubectl apply`.
- With `prune` on the root, removing a child from Git deletes the child Application.
- The resources finalizer on a child makes its deletion cascade to its workload.
- Hand-written children don't scale to many similar apps; that is where ApplicationSets help.

## Key terms

- **Root (parent) Application**: the Application that deploys other Applications.
- **Child Application**: an Application created by the root.
- **Bootstrapping**: bringing a new cluster to its desired state from a single starting point.
- **Resources finalizer**: `resources-finalizer.argocd.argoproj.io`, which makes deleting an Application delete its resources.
