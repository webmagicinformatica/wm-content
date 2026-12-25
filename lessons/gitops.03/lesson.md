# Resource tracking and deletion: what Argo CD owns, orphans and finalizers

Two people delete an Argo CD application on the same afternoon. For the first, every Deployment, Service and ConfigMap disappears with it. For the second, the application vanishes from the UI but every pod keeps running. Both did "the same thing". The difference is a finalizer, and behind it is a question that matters every day: how does Argo CD know which resources belong to which application?

## Resource tracking

When Argo CD applies a resource, it marks it so it can find it again. The method is set by `application.resourceTrackingMethod` in the `argocd-cm` ConfigMap:

| Method | How a resource is marked | Notes |
|---|---|---|
| `annotation` (default since 3.0) | annotation `argocd.argoproj.io/tracking-id: <app>:<group>/<kind>:<namespace>/<name>` | Not copied by other tools; no length limit problems |
| `label` (the old default) | label `app.kubernetes.io/instance: <app>` | Helm charts and operators often set or copy this label, which confused Argo CD |
| `annotation+label` | the annotation, plus the label for other tools that read it | Tracking still uses the annotation |

Tracking matters because:

- Argo CD only compares and prunes resources it tracks for that application.
- If **two applications** produce the same resource, they fight: each sync rewrites the tracking id, and both apps flip between Synced and OutOfSync. Fix the manifests so only one app owns each resource.

## Orphaned resources

An **orphaned resource** is something in an application's destination namespace that no application tracks: a ConfigMap someone created by hand, or something left behind by an old deployment. An AppProject can report them:

```yaml
spec:
  orphanedResources:
    warn: true
    ignore:
      - kind: ConfigMap
        name: kube-root-ca.crt
```

Apps in that project then show an `OrphanedResourceWarning` condition, and the UI can list orphaned resources. Warnings don't delete anything; they help you find drift that isn't in Git.

## What deleting an application does

An Application is a Kubernetes resource. Deleting it is controlled by **finalizers** on the Application:

- **With** `resources-finalizer.argocd.argoproj.io`: Argo CD deletes the application's resources first (a **cascading** delete), then the Application. Variants: `resources-finalizer.argocd.argoproj.io/foreground` waits for dependents, `/background` doesn't.
- **Without** a finalizer: only the Application object goes. Its resources stay in the cluster, untracked.

From the CLI:

```bash
argocd app delete my-app                   # cascade: delete resources too (asks to confirm)
argocd app delete my-app --cascade=false   # keep the resources running
```

`--cascade=false` is useful when you move an application to a new name or into an ApplicationSet: the new application adopts the running resources on its first sync.

To keep **one** resource when its app or its manifest goes away, annotate it:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-options: Delete=false
```

This is common for a PersistentVolumeClaim that holds data. (`Prune=false` is the sibling option: it stops pruning during syncs.)

## Hooks around deletion

- **PreDelete** hooks (since 3.3) run a Job before the app's resources are deleted, for example to take a final backup.
- **PostDelete** hooks run after they are gone, for example to clean up an external DNS record.

## Stuck deletions

If an application stays in "Deleting", a finalizer can't finish. Usual causes:

- The destination cluster is unreachable, so Argo CD can't delete resources there.
- One of the resources has **its own** finalizer that never completes (a namespace with leftover objects, a custom resource whose operator is gone).

Find the blocker first: `kubectl get <kind> <name> -o yaml` and look at `metadata.finalizers` and `deletionTimestamp`. Removing a finalizer by hand works, but it can leave resources or external objects behind.

## Worked example

You want to move `shop-dev` from a hand-written Application into an ApplicationSet without restarting pods:

1. `argocd app delete shop-dev --cascade=false`: the Application goes, the pods keep running.
2. Commit the ApplicationSet, which generates an application named `shop-dev` with the same source and destination.
3. On its first sync the new application finds the resources, updates their tracking annotation, and reports Synced. No pod restarts.

## Try it

1. In a test cluster, create an application with automated sync and the `resources-finalizer.argocd.argoproj.io` finalizer.
2. Look at a Deployment it created: `kubectl get deploy <name> -o yaml | grep tracking-id`.
3. Delete the application with `--cascade=false` and confirm the pods are still running.
4. Recreate the application and watch it adopt the resources.
5. Clean up: delete the application with cascade.

## Common mistakes

- Expecting a deleted Application to remove its resources when it has no finalizer.
- Two applications generating the same resource.
- Removing a finalizer by hand before finding out what blocks it.
- Forgetting `Delete=false` on a volume claim that holds data.

## Key terms

- **Resource tracking:** how Argo CD marks resources as belonging to an application.
- **Orphaned resource:** a resource in a destination namespace that no application tracks.
- **Finalizer:** a marker that makes Kubernetes wait for a controller to finish clean-up before deleting an object.
- **Cascading delete:** deleting an object together with the objects that belong to it.
