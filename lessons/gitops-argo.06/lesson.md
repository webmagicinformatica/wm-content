# Sync status and health status: Synced, OutOfSync, Healthy, Progressing and Degraded

You open the Argo CD dashboard after a release. One application card shows a green tick for sync and a red heart for health. Another shows a yellow "OutOfSync" badge, but its pods are serving traffic without a problem. Which one needs your attention, and why?

Argo CD answers two separate questions about every application. **Sync status** asks: does the cluster match Git? **Health status** asks: do the resources actually work? You need to read both, and know that they are independent.

## Sync status: does the live state match Git?

The application controller renders the desired manifests from Git (the *desired state*) and compares them with the objects in the cluster (the *live state*). The result is the sync status.

| Sync status | What it means |
|---|---|
| **Synced** | Every resource in the cluster matches what Git describes |
| **OutOfSync** | At least one resource differs, is missing from the cluster, or should be removed |
| **Unknown** | Argo CD could not compare, for example because it could not reach the repository or render the manifests |

Each resource has its own sync status, and the application is OutOfSync if any of its resources is OutOfSync.

## Health status: do the resources work?

Health is about the running objects, not about Git. Argo CD checks each resource and gives it one of six values.

| Health status | What it means |
|---|---|
| **Healthy** | The resource is working as expected |
| **Progressing** | Not healthy yet, but still has a chance to get there, such as a rollout in progress |
| **Degraded** | The resource has failed or could not become healthy |
| **Suspended** | The resource is paused or suspended, such as a suspended Job |
| **Missing** | The resource is in Git but does not exist in the cluster |
| **Unknown** | The health check could not decide |

## How health is checked

Argo CD has **built-in health checks** for common kinds:

- **Deployment, ReplicaSet, StatefulSet and DaemonSet**: the controller has seen the latest generation, and the number of updated replicas equals the desired number.
- **Service**: a Service of type `LoadBalancer` is healthy once it has an external IP or hostname in its status. Other Service types are healthy straight away.
- **Ingress**: healthy once its status lists a load balancer IP or hostname.
- **PersistentVolumeClaim**: healthy when its phase is `Bound`.

For a custom resource that Argo CD doesn't know, you can write a **custom health check in Lua** and put it in the `argocd-cm` ConfigMap under a key named after the group and kind:

```yaml
data:
  resource.customizations.health.example.com_Database: |
    hs = {}
    hs.status = "Progressing"
    if obj.status ~= nil and obj.status.ready == true then
      hs.status = "Healthy"
    end
    return hs
```

## The application's health is the worst of its resources

The application's own health is the **worst health of its resources**. Argo CD ranks them from best to worst: Healthy, Suspended, Progressing, Missing, Degraded, Unknown. One Degraded Deployment makes the whole application Degraded, even if ten other resources are Healthy.

## The two statuses are independent

Any combination is possible:

| | Healthy | Degraded or Progressing |
|---|---|---|
| **Synced** | All good: matches Git and works | Git was applied, but the app doesn't work, for example a bad image tag |
| **OutOfSync** | Works, but differs from Git, for example someone scaled it by hand | Differs from Git and is failing: fix and sync |

**Synced but Degraded** is the case that surprises people. Argo CD applied exactly what Git says, and Kubernetes accepted it. But the pods crash or can't pull their image. Syncing again won't help. You fix the manifest in Git, and the next sync applies the fix.

**OutOfSync but Healthy** usually means drift or a pending change. A new commit hasn't been synced yet, or someone edited the live object. The app still works, but it no longer matches the source of truth.

## Where to look

- **The UI**: each application card shows both statuses. Open the application to see the **resource tree**, where every resource has its own sync and health icon. Click a resource to see its live manifest, its diff and its events.
- **The CLI**: `argocd app get <name>` prints the application's Sync Status and Health Status, then a table of resources with the status and health of each.
- **The Application resource**: the controller writes the results into the Application's `status` field, so `kubectl` can read them too.

## Worked example

Suppose an application named `web` deploys a Deployment and a Service. A teammate pushes a commit that sets the image tag to one that doesn't exist, and the app is synced.

```bash
argocd app get web
```

At first the output shows `Sync Status: Synced` and `Health Status: Progressing`. Once the Deployment's progress deadline passes (10 minutes by default), it shows `Health Status: Degraded`. In the resource table the Service is Healthy and the Deployment is Degraded, because its new pods cannot pull the image. The application takes the worst value, so it is Degraded. The fix is a new commit with the right tag.

You can read the same two values with `kubectl`:

```bash
kubectl get application web -n argocd \
  -o jsonpath='{.status.sync.status}{" "}{.status.health.status}{"\n"}'
```

After the progress deadline, the output is `Synced Degraded` (before that, `Synced Progressing`).

## Try it

If you have an Argo CD application running, for example the guestbook from the example apps repository:

1. Run `argocd app get <name>` and note the Sync Status and Health Status.
2. Scale its Deployment by hand with `kubectl scale deployment <deployment> --replicas=3 -n <namespace>`. Run `argocd app get <name> --refresh` and see the app become OutOfSync while it stays Healthy.
3. Clean up: sync the app again with `argocd app sync <name>` so the replica count goes back to the value in Git.

## Exam tips

- Sync status compares the live state with Git. Health status describes whether resources work. They are independent.
- Expect a question with an app that is Synced but Degraded: the cause is in the manifests or the image, and syncing again won't fix it.
- The application's health is the worst health of its resources.
- Custom health checks are written in Lua and stored in the `argocd-cm` ConfigMap.
- Know all six health values: Healthy, Progressing, Degraded, Suspended, Missing and Unknown.

## Key terms

- **Desired state**: the manifests rendered from Git.
- **Live state**: the objects as they exist in the cluster.
- **Sync status**: whether the live state matches the desired state (Synced, OutOfSync, Unknown).
- **Health status**: whether a resource works (Healthy, Progressing, Degraded, Suspended, Missing, Unknown).
