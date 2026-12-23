# GitOps tools compared: Argo CD and Flux

Your team has decided on GitOps: the desired state of every cluster lives in Git, and an agent in the cluster keeps the cluster matching it. Now someone asks which agent to install. The two answers you will hear most are **Argo CD** and **Flux**. Both are CNCF graduated projects, both do the core job well, and they feel quite different to use.

## What both tools do

Argo CD and Flux share the same core ideas:

- They **run inside the cluster** and **pull** the desired state, so your CI pipeline needs no cluster credentials.
- They watch a **Git repository**, and can also use **Helm repositories** and **OCI registries** as sources.
- They **reconcile**: compare the live cluster with the source and apply the difference.
- They detect **drift** (someone changed the cluster by hand) and can **self-heal** by reapplying what Git says.
- They sync from a specific **branch, tag or path**, support **Helm** charts and **Kustomize** overlays, and can manage **many clusters**.

## Argo CD

Argo CD is part of the Argo project. Its main resources:

- **Application**: one source (a repository, revision and path) deployed to one destination (a cluster and namespace).
- **ApplicationSet**: generates many Applications from a template, for example one per cluster or one per folder.
- **AppProject**: groups Applications and limits which repositories, clusters and namespaces they may use.

Argo CD's best-known feature is its **web UI**. It shows every Application with its **sync status** (Synced or OutOfSync with Git) and **health status** (such as Healthy, Progressing or Degraded), and draws the tree of resources each Application created. The `argocd` CLI does the same from a terminal. **SSO** and **RBAC** let many teams share one Argo CD, each seeing only its own projects. A common pattern is one central Argo CD managing several clusters.

## Flux

Flux is a set of focused controllers called the **GitOps Toolkit**. Each controller owns one job and its own resources:

| Controller | Job | Main resources |
|---|---|---|
| source-controller | Fetches sources | GitRepository, OCIRepository, HelmRepository |
| kustomize-controller | Applies manifests and Kustomize overlays | Kustomization |
| helm-controller | Installs and upgrades Helm charts | HelmRelease |
| notification-controller | Sends alerts and receives webhooks | Provider, Alert, Receiver |
| image-reflector and image-automation controllers | Find new image tags and commit them to Git | ImageRepository, ImagePolicy, ImageUpdateAutomation |

Flux is **CLI-first** (`flux bootstrap`, `flux get`, `flux reconcile`) and has **no built-in web UI**; community dashboards exist. Because the controllers are separate, you install only what you need and can combine them in your own way. Flux often runs in each cluster it manages.

Note that a Flux **Kustomization** is a Flux resource that tells kustomize-controller what to apply. It is not the same thing as Kustomize's own `kustomization.yaml` file, though it can build one.

## Worked example: the same app in both tools

**Argo CD** Application:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: octo-app
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://git.example.com/my-org/octo-config.git
    targetRevision: main
    path: apps/octo-app
  destination:
    server: https://kubernetes.default.svc
    namespace: octo-app
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
    - CreateNamespace=true
```

`https://kubernetes.default.svc` means the cluster Argo CD itself runs in. `CreateNamespace=true` lets Argo CD create the `octo-app` namespace if it doesn't exist yet.

**Flux** GitRepository and Kustomization:

```yaml
apiVersion: source.toolkit.fluxcd.io/v1
kind: GitRepository
metadata:
  name: octo-config
  namespace: flux-system
spec:
  interval: 1m
  url: https://git.example.com/my-org/octo-config.git
  ref:
    branch: main
---
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata:
  name: octo-app
  namespace: flux-system
spec:
  interval: 10m
  sourceRef:
    kind: GitRepository
    name: octo-config
  path: ./apps/octo-app
  prune: true
  targetNamespace: octo-app
```

Both say the same thing: take `apps/octo-app` from the `main` branch, apply it to the `octo-app` namespace, delete what was removed from Git (`prune`), and keep the cluster matching. Argo CD puts it in one resource; Flux splits the source from what is applied. Flux doesn't create the target namespace for you: the path must contain a Namespace manifest, or the namespace must exist first.

## How to choose

| | Argo CD | Flux |
|---|---|---|
| Interface | Rich web UI plus CLI | CLI and Kubernetes resources; no built-in UI |
| Model | Applications and projects | Composable controllers |
| Multi-team | SSO and RBAC built in | Kubernetes RBAC and namespaces |
| Image updates | An add-on (Argo CD Image Updater) | Built-in image automation controllers |

- Choose **Argo CD** when teams want a UI and an application-centred view of what is deployed.
- Choose **Flux** when you want small, composable controllers and Git-driven image updates.
- Both are mature and widely used; either is a sound choice.

## Secrets in GitOps

Never commit plain Kubernetes Secrets to Git: base64 is an encoding, not encryption. Common options:

- **Sealed Secrets**: encrypt a Secret with the cluster's public key; only the controller in the cluster can decrypt it.
- **SOPS**: encrypt values in the file; Flux's kustomize-controller can decrypt SOPS files natively.
- **External Secrets Operator**: keep secrets in an external store (a cloud secret manager or HashiCorp Vault) and sync them into the cluster.

## Try it

You need Docker, kind, kubectl and the `flux` CLI.

1. Create a cluster: `kind create cluster --name gitops-demo`.
2. Run `flux check --pre` to confirm the cluster meets Flux's requirements.
3. Install the controllers without connecting a repository: `flux install`.
4. List them: `kubectl get deployments -n flux-system`. You should see source-controller, kustomize-controller, helm-controller and notification-controller.
5. List the resource types Flux added: `kubectl api-resources | grep fluxcd`.
6. Clean up: `kind delete cluster --name gitops-demo`.

## Exam tips

- Argo CD and Flux are both CNCF graduated GitOps tools that pull from Git and reconcile; exam questions often ask which tool matches a description.
- Argo CD: Application, ApplicationSet, AppProject, a web UI with sync and health status.
- Flux: the GitOps Toolkit controllers with GitRepository, Kustomization and HelmRelease; CLI-first.
- Drift detection and self-healing are GitOps features of both tools.

## Key terms

- **Reconciliation**: comparing desired and live state and fixing the difference.
- **Drift**: a live cluster that no longer matches Git.
- **Application** (Argo CD): a source deployed to a destination.
- **GitOps Toolkit**: Flux's set of controllers.
- **HelmRelease** (Flux): a resource describing a Helm chart installation.
- **Sealed Secret**: a Secret encrypted so it is safe to store in Git.
