# Diffing, refresh and ignoreDifferences

You add a HorizontalPodAutoscaler (HPA) to a Deployment. Traffic rises, the HPA scales the Deployment from 2 replicas to 5, and Argo CD immediately marks the app **OutOfSync**. With self-heal on, it is worse: Argo CD scales back to 2, the HPA scales up to 5 again, and the two fight. Nothing is wrong with your app. Argo CD is just comparing a field that another controller is supposed to own. Here is how the comparison works, and how to tell Argo CD which differences to expect.

## Refresh: comparing Git with the cluster

A **refresh** makes Argo CD compare the desired state from Git with the live state in the cluster. It happens:

- automatically, about every three minutes, when Argo CD polls Git;
- at once, when a Git webhook arrives;
- on demand, with the **Refresh** button in the UI or `argocd app get <name> --refresh`.

The repo server caches the manifests it renders for each commit. A normal refresh reuses that cache when the commit hasn't changed. A **hard refresh** also clears the repo server's **manifest cache**, so the manifests are rendered again from scratch. Use it when you suspect stale output, for example from a Helm chart or a plugin. In the UI it is in the Refresh button's drop-down; on the CLI it is `argocd app get <name> --hard-refresh`.

## The diff

Argo CD renders the desired manifests, normalises them, and compares them with the live objects. Fields that the cluster manages by itself, such as `status`, are not counted. The result is the **diff**:

- In the UI, open the application and choose **Diff** to see each changed resource side by side, or open one resource and choose its **Diff** tab.
- On the CLI, `argocd app diff <name>` prints the differences. It exits with 0 when there is no diff, 1 when there is a diff, and 2 on an error, which is handy in scripts.

## Why apps turn OutOfSync on their own

Some differences are expected, because something other than Argo CD changes the live object:

- **An HPA** changes `spec.replicas` of a Deployment.
- **A mutating admission webhook** changes the object after it is submitted, for example by injecting a sidecar container into the pod template.
- **A Helm chart** uses a random function, so each render is different.
- **Another controller** fills in or reorders a field.

You could fix some of these at the source. For an HPA, the Argo CD best practice is to leave `replicas` out of the Deployment in Git. When that's not possible, tell Argo CD to ignore the difference.

## ignoreDifferences

Add `spec.ignoreDifferences` to the Application. Each entry picks resources by `group` and `kind` (and optionally `name` and `namespace`), and says which fields to ignore in one of three ways:

| Field | How it picks fields | Example |
|---|---|---|
| `jsonPointers` | A JSON Pointer path (RFC 6901) | `/spec/replicas` |
| `jqPathExpressions` | A jq path expression, good for list items | `.spec.template.spec.initContainers[] \| select(.name == "istio-init")` |
| `managedFieldsManagers` | Every field owned by a named field manager | `kube-controller-manager` |

The `group` is the API group without the version: `apps` for Deployments, and an empty string for core kinds such as Services.

To set rules for **every application**, use the `argocd-cm` ConfigMap. A key such as `resource.customizations.ignoreDifferences.apps_Deployment` applies to all Deployments, and `resource.customizations.ignoreDifferences.all` applies to all resources.

## RespectIgnoreDifferences

By default, `ignoreDifferences` only affects the **comparison**. When a sync runs, Argo CD still applies the whole desired manifest, so it can reset the ignored field. Add the sync option `RespectIgnoreDifferences=true`, and Argo CD leaves the ignored fields alone during the sync too. This works for resources that already exist; a new resource is created exactly as Git describes it.

## IgnoreExtraneous

Sometimes a tool creates extra objects that carry your app's tracking label, and Argo CD shows them as needing pruning. The annotation `argocd.argoproj.io/compare-options: IgnoreExtraneous` on such a resource leaves it out of the application's **sync status**. It does not affect health: if that resource is Degraded, the app is still Degraded.

## Worked example: an HPA and a Deployment

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/my-org/web-config.git
    targetRevision: HEAD
    path: web
  destination:
    server: https://kubernetes.default.svc
    namespace: web
  ignoreDifferences:
    - group: apps
      kind: Deployment
      name: web
      jsonPointers:
        - /spec/replicas
  syncPolicy:
    automated:
      selfHeal: true
    syncOptions:
      - RespectIgnoreDifferences=true
```

Before the rule, the diff shows `replicas: 2` in Git and `replicas: 5` live, and the app is OutOfSync. After the rule, the replicas line is ignored and the app is Synced. Because of `RespectIgnoreDifferences=true`, a sync doesn't scale the Deployment back to 2, so the HPA stays in charge.

## Try it

1. Pick a test application with a Deployment and run `kubectl scale deployment <name> --replicas=4 -n <namespace>`.
2. Run `argocd app diff <app>` and find the `replicas` line.
3. Add an `ignoreDifferences` entry for `/spec/replicas` of that Deployment, apply the Application, and run `argocd app get <app> --refresh`. The app is Synced.
4. Clean up: remove the `ignoreDifferences` entry, apply the Application again, and sync to restore the replica count from Git.

## Exam tips

- To stop an HPA's replica changes from marking an app OutOfSync, use `ignoreDifferences` with the JSON pointer `/spec/replicas`.
- Add `RespectIgnoreDifferences=true` so a sync also leaves the ignored field alone.
- A hard refresh clears the repo server's manifest cache; a normal refresh does not.
- `IgnoreExtraneous` affects sync status only, never health.

## Key terms

- **Refresh**: comparing the desired state from Git with the live state.
- **Hard refresh**: a refresh that also regenerates the manifests instead of using the cache.
- **Diff**: the differences between the normalised desired manifests and the live objects.
- **JSON Pointer**: a path to one field, such as `/spec/replicas`.
- **Field manager**: the client or controller that owns a field in a live object.
