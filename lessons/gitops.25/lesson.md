# Troubleshooting Argo CD: OutOfSync loops, failed syncs and stuck deletions

It is Monday morning and three things are wrong at once: one application shows a red ComparisonError, another flips back to OutOfSync seconds after every successful sync, and a third has been "Deleting" since Friday. Each looks alarming, and each has a short list of usual causes. The skill is to read the symptoms in the right order instead of pressing buttons.

Troubleshooting is like a doctor's triage: read the chart (the conditions), take the pulse (the events), then order the right test (the logs).

## First look, every time

1. **Conditions:** `argocd app get shop` shows the app's sync status, health and any conditions, such as `ComparisonError` or `SyncError`, with a message.
2. **The last operation:** the same output (or the UI's sync status panel) shows the result of the last sync and which resource failed.
3. **Resource events:** `kubectl describe` on the failing resource, or `kubectl get events -n <namespace>`.
4. **Logs:** the repo server for rendering problems, the application controller for sync and comparison problems:

```bash
kubectl logs -n argocd deploy/argocd-repo-server
kubectl logs -n argocd statefulset/argocd-application-controller
```

## Symptoms and causes

| Symptom | Usual causes | First command |
|---|---|---|
| ComparisonError | The repo server can't render | `argocd app manifests shop` or render locally |
| OutOfSync after every sync | Something else changes a field | `argocd app diff shop` |
| Sync failed | Invalid manifest, missing CRD or namespace, RBAC, a failed hook | `argocd app get shop` |
| Stuck Progressing | The workload never becomes ready | `kubectl describe` the Deployment and pods |
| Stuck deleting | Finalizers | `kubectl get` the app with `-o yaml` |
| Unknown health, cluster errors | Cluster credentials or network | `argocd cluster list` |

## ComparisonError: the repo server can't render

Argo CD couldn't turn your Git source into manifests. Common causes are bad YAML, a Helm chart or version that doesn't exist, missing repository credentials, or a Kustomize error. Reproduce it outside Argo CD with the same inputs:

```bash
helm template shop ./chart -f values-prod.yaml
kubectl kustomize apps/shop/overlays/prod
```

Fix the source in Git, or the repository credentials, then refresh.

## Always OutOfSync after a successful sync

The sync works, then the app is OutOfSync again. Something in the cluster changes a field after Argo CD applies it: API server defaults, a mutating admission webhook, or a controller such as a HorizontalPodAutoscaler (HPA) that sets `replicas`. `argocd app diff shop` shows exactly which field differs. Fixes, best first:

- **Fix the manifest** so it states the value the cluster will end up with, or remove a field you don't own (such as `replicas` when an HPA manages it).
- Use **Server-Side Apply and Server-Side Diff**, so the comparison understands field ownership and defaults. Since 3.6, apps that sync with Server-Side Apply also use Server-Side Diff.
- As a last resort, **ignoreDifferences** for that specific field.

## Sync fails

- **Invalid manifest:** the message names the resource and the API error.
- **A missing CRD or namespace:** order resources with **sync waves**, use the `CreateNamespace=true` sync option, or add `SkipDryRunOnMissingResource=true` to custom resources whose CRD is installed by another app or an operator. When the CRD is in the same sync, Argo CD orders it first by itself.
- **RBAC refusals:** the AppProject doesn't allow that kind or destination, or (with impersonation) the service account lacks permission.
- **A failed hook:** look at the hook Job's logs.

## Stuck Progressing

Argo CD is waiting for health. The cause is almost always the workload, not Argo CD: an image that can't be pulled, failing readiness probes, or a quota that stops pods being scheduled. `kubectl describe` the pods and fix the workload in Git.

## Stuck deleting

Applications and their resources can have **finalizers**, which block deletion until something finishes clean-up. The application's own finalizer, `resources-finalizer.argocd.argoproj.io`, waits until Argo CD has deleted the app's resources. If one of those resources has its own finalizer that never completes (for example a controller that no longer exists), everything waits. Find which resource is blocking before removing any finalizer: `kubectl get` it with `-o yaml` and look at `metadata.finalizers` and `deletionTimestamp`. Removing a finalizer by hand skips the clean-up it protects, so treat it as a last resort.

## Unknown health and cluster errors

If health is Unknown or the app shows cluster connection errors, check the cluster: `argocd cluster list` shows its connection status. Then check the cluster Secret (server address, credentials, certificate) and the network path. If the cluster is fine but Argo CD shows stale state, a **hard refresh** clears the cached manifests and recomputes everything:

```bash
argocd app get shop --hard-refresh
```

## Worked example

Monday's three problems: the ComparisonError was a Helm chart version that had been removed from the registry; `helm template` reproduced it and a one-line change in Git fixed it. The OutOfSync loop was `replicas` in the Deployment while an HPA scaled it; removing the field from the manifest stopped it. The stuck deletion was a custom resource whose operator had been uninstalled first, so its finalizer could never complete; the team reinstalled the operator, which finished clean-up, and the deletion completed.

## Try it

1. Create a test application whose path contains a YAML syntax error and sync it. Read the condition with `argocd app get`.
2. Fix it, then add a `replicas` value and create an HPA for the same Deployment; watch the diff with `argocd app diff`.
3. Remove `replicas` from the manifest and confirm the app stays Synced.
4. Run `argocd app get <app> --hard-refresh` and note the result.
5. Clean up: delete the test application and the HPA.

## Common mistakes

- Pressing sync repeatedly instead of reading the condition message.
- Hiding every OutOfSync field with ignoreDifferences instead of fixing the manifest.
- Removing finalizers before finding the blocking resource.
- Debugging Argo CD when the workload itself is failing.

## Key terms

- **ComparisonError:** Argo CD couldn't render or compare the app's manifests.
- **Hard refresh:** a refresh that ignores cached manifests.
- **Finalizer:** a marker that blocks deletion until clean-up is done.
- **Server-Side Diff:** comparing through the API server, so defaults and field ownership are understood.
