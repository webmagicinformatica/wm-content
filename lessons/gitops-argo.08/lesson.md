# Sync options: CreateNamespace, ServerSideApply, PruneLast, Replace and more

Your first sync of a new application fails with "namespace not found". The next one fails because a large CustomResourceDefinition is "too long". Later, a teammate asks how to make sure an old ConfigMap is deleted only after the new version is running. Each of these has a one-line answer in Argo CD: a **sync option**.

## What sync options are

Sync options change *how* Argo CD applies resources during a sync. They are written as `Name=value` strings, and you can set them in two places.

**For the whole application**, in `spec.syncPolicy.syncOptions`:

```yaml
spec:
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
      - PruneLast=true
```

**For one resource**, with the `argocd.argoproj.io/sync-options` annotation. Separate several options with commas:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-options: Prune=false,ServerSideApply=true
```

A resource annotation wins over the application setting for that resource. From the CLI, add an option with `argocd app set <name> --sync-option CreateNamespace=true`. Sync options work with both manual and automated sync.

## The options you will use most

| Problem | Sync option | Where |
|---|---|---|
| The destination namespace doesn't exist | `CreateNamespace=true` | Application |
| A resource is too big for `kubectl apply` | `ServerSideApply=true` | Application or resource |
| Other tools manage some fields of the same object | `ServerSideApply=true` | Application or resource |
| Delete old resources only at the very end | `PruneLast=true` | Application or resource |
| Never delete this resource when it leaves Git | `Prune=false` | Resource (or Application) |
| `apply` can't update this object | `Replace=true` | Application or resource |
| Thousands of objects make every sync slow | `ApplyOutOfSyncOnly=true` | Application |
| The schema check rejects a valid object | `Validate=false` | Resource (or Application) |
| Two apps must never manage the same object | `FailOnSharedResource=true` | Application |

## CreateNamespace

Without it, a sync fails if `spec.destination.namespace` doesn't exist yet. With `CreateNamespace=true`, Argo CD creates that namespace before it applies anything else. It is set on the Application (or with `--sync-option` on the CLI), not as a resource annotation. You can add labels and annotations to the created namespace with `syncPolicy.managedNamespaceMetadata`.

## ServerSideApply

By default Argo CD uses a client-side `kubectl apply`. That stores the whole object in the `kubectl.kubernetes.io/last-applied-configuration` annotation, and annotations have a size limit (262,144 bytes in total). Very large resources, such as big CRDs, don't fit, and the sync fails.

`ServerSideApply=true` makes Argo CD use `kubectl apply --server-side`. The API server tracks which **field manager** owns each field, so there is no big annotation. Server-side apply also helps when other controllers or tools own some fields of the same object: each manager keeps its own fields. It even lets you patch part of an existing object with a partial manifest (together with `Validate=false`).

## PruneLast and Prune=false

When a sync prunes, Argo CD normally deletes old resources while it applies new ones. `PruneLast=true` moves pruning to the **end** of the sync, after all other resources are applied and healthy. Use it when the old version must keep running until the new one is ready.

`Prune=false` on a resource means Argo CD will **never prune it**, even when it is gone from Git and prune is on. The app shows the resource as OutOfSync instead. Use it for things you can't afford to lose, such as a PersistentVolumeClaim with data.

## Replace

`Replace=true` makes Argo CD use `kubectl replace` (or `kubectl create` for new objects) instead of `kubectl apply`. It is for objects that `apply` can't handle. Be careful: replace can be **destructive**. It may recreate resources, which can cause an outage. Prefer `ServerSideApply=true` for big objects, and keep `Replace=true` for the rare case that needs it.

## Three more options

- `ApplyOutOfSyncOnly=true`: apply only the resources that are OutOfSync, instead of every object. It speeds up apps with thousands of resources. Hooks still run, and the sync is recorded in the history.
- `Validate=false`: skip kubectl's schema validation (like `kubectl apply --validate=false`), for objects with fields the schema doesn't describe.
- `FailOnSharedResource=true`: fail the sync if a resource is already managed by **another** Application, instead of quietly taking it over.

## Worked example

A team deploys a monitoring stack. Its CRDs are large, its namespace doesn't exist yet, and an old ConfigMap must stay until the new pods are healthy.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: monitoring
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/my-org/platform.git
    targetRevision: HEAD
    path: monitoring
  destination:
    server: https://kubernetes.default.svc
    namespace: monitoring
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
      - ServerSideApply=true
      - PruneLast=true
```

`CreateNamespace=true` creates `monitoring`. `ServerSideApply=true` avoids the annotation size limit for the CRDs. `PruneLast=true` deletes the old ConfigMap only after everything else is healthy.

## Try it

1. Create a test application with a destination namespace that doesn't exist, for example `opts-demo`, without any sync option. Sync it and read the error.
2. Run `argocd app set <name> --sync-option CreateNamespace=true` and sync again. The namespace is created.
3. Run `argocd app get <name> -o yaml` and find `syncOptions` in the spec.
4. Clean up: `argocd app delete <name>` and `kubectl delete namespace opts-demo`.

## Exam tips

- Match the problem to the option: missing namespace means `CreateNamespace=true`; a resource too big for the annotation means `ServerSideApply=true`.
- Sync options go in `spec.syncPolicy.syncOptions` or in the `argocd.argoproj.io/sync-options` annotation.
- `Prune=false` on a resource protects it from pruning; `PruneLast=true` only delays pruning to the end.
- `Replace=true` uses replace or create instead of apply, and can be destructive.

## Key terms

- **Sync option**: a `Name=value` switch that changes how a sync applies resources.
- **Client-side apply**: `kubectl apply` that stores the last applied object in an annotation.
- **Server-side apply**: the API server applies the object and tracks the owner of each field.
- **Field manager**: the tool or controller that owns a field under server-side apply.
