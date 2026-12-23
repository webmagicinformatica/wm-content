# Argo CD architecture: API server, repo server, application controller and more

You click **Sync** in the Argo CD web UI and, a few seconds later, new pods start in the cluster. Several separate components took part in that click. When a sync fails, or the UI is slow, knowing which component does what tells you where to look, and it is a favourite topic for exam questions.

## The three core components

Argo CD runs as a set of Deployments and one StatefulSet, normally in the `argocd` namespace.

### argocd-server (the API server)

The API server is a gRPC and REST server. The web UI, the `argocd` CLI and other clients such as CI systems all talk to it. It:

- authenticates users (local accounts, or single sign-on through Dex or another identity provider)
- enforces Argo CD RBAC (who may view, sync or delete which applications)
- manages repository and cluster credentials
- accepts operations such as sync and rollback, and listens for Git webhook events

The API server does not deploy anything itself. When you ask for a sync, it records the request on the Application, and the controller carries it out.

### argocd-repo-server (the repository server)

The repo server clones Git repositories and turns them into plain Kubernetes manifests. Given a repository URL, a revision, a path and tool settings, it renders the manifests with:

- plain YAML or JSON files
- Helm (it runs `helm template`; Argo CD doesn't install Helm releases)
- Kustomize
- a config management plugin, for any other tool

It keeps a local copy of the repositories and caches the rendered manifests, so repeated comparisons are fast. It has no access to the Kubernetes API of your clusters.

### argocd-application-controller

The application controller is a Kubernetes controller, deployed as a StatefulSet. It:

- asks the repo server for the desired state of each Application
- reads the live state from the destination cluster
- compares the two and reports the **sync status** (Synced or OutOfSync) and the **health status** (for example Healthy, Progressing or Degraded)
- runs syncs: it applies the manifests to the destination cluster, including any sync hooks

This is the component that actually changes your cluster.

## The supporting components

| Component | What it does |
|---|---|
| argocd-applicationset-controller | Generates many Applications from one ApplicationSet template |
| argocd-notifications-controller | Sends notifications (for example to Slack or email) when application events happen |
| argocd-redis | A cache for the controller, the API server and the repo server; it holds no data you must back up |
| argocd-dex-server | An optional identity service for single sign-on through an external provider |

## Configuration lives in Kubernetes

Argo CD has no separate database. Its configuration is stored as Kubernetes objects in its own namespace:

- the `argocd-cm` ConfigMap: general settings, such as the URL, local accounts and resource customisations
- the `argocd-rbac-cm` ConfigMap: RBAC policies and the default role
- Secrets with the label `argocd.argoproj.io/secret-type: repository` for repository credentials, and `argocd.argoproj.io/secret-type: cluster` for external clusters
- the Application and AppProject custom resources themselves

Because everything is a Kubernetes object, you can manage Argo CD's own configuration declaratively, and even with Argo CD.

## Worked example: one sync, step by step

You push a commit that changes an image tag, then sync the application.

1. **Git**: the commit is in the repository.
2. **Repo server renders**: it fetches the new revision and renders the manifests for the application's path.
3. **Controller diffs**: it compares the rendered manifests with the live objects and marks the application OutOfSync.
4. **Controller applies**: when the sync runs (started by you through the API server, or automatically), it applies the changed objects to the destination cluster.
5. **Status**: the controller watches the new pods, and the health turns from Progressing to Healthy. The UI shows this through the API server.

You can see the components for yourself:

```bash
kubectl get deployments,statefulsets -n argocd
```

## Try it

On a cluster with Argo CD installed:

1. List the components: `kubectl get pods -n argocd`. Match each pod name to the table above.
2. Look at the main settings: `kubectl get configmap argocd-cm -n argocd -o yaml`.
3. Look at the RBAC settings: `kubectl get configmap argocd-rbac-cm -n argocd -o yaml`.
4. Find repository Secrets: `kubectl get secrets -n argocd -l argocd.argoproj.io/secret-type=repository`. It may return nothing if you only use public repositories.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- The **repo server** renders manifests (Helm, Kustomize, plain YAML, plugins); it never talks to the cluster.
- The **application controller** compares desired and live state, sets sync and health status, and applies changes.
- The **API server** serves the UI, the CLI and the API, and handles authentication and RBAC.
- Redis is a cache; Dex is optional and only needed for single sign-on.
- Settings live in `argocd-cm` and `argocd-rbac-cm`; repository and cluster credentials are labelled Secrets.

## Key terms

- **Desired state**: the manifests rendered from Git by the repo server.
- **Live state**: the objects that exist in the destination cluster.
- **Sync**: applying the desired state to the cluster.
- **Destination cluster**: the cluster an Application deploys to; it can be the one Argo CD runs in or another one.
