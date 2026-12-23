# Lab: Order a deployment with sync waves and a PreSync hook

**Goal:** deploy the `sync-waves` example, predict the order of its hooks and waves, watch Argo CD follow that order, then use `ignoreDifferences` so a manual scale doesn't mark the app OutOfSync.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 15 minutes. Free.

**Before you start:** continue from the previous lab, with Argo CD running, the port-forward to `localhost:8080` running in a second terminal, and the CLI logged in. In the steps, `my-user` is your GitHub user name. This app goes in the `default` project, because the `lab` project only allows the `guestbook` namespace.

## Create the Application

1. In your working folder, create `sync-waves-app.yaml`:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Application
   metadata:
     name: sync-waves
     namespace: argocd
     finalizers:
       - resources-finalizer.argocd.argoproj.io
   spec:
     project: default
     source:
       repoURL: https://github.com/my-user/argocd-example-apps.git
       targetRevision: HEAD
       path: sync-waves
     destination:
       server: https://kubernetes.default.svc
       namespace: waves
     syncPolicy:
       syncOptions:
         - CreateNamespace=true
   ```

   There is no `automated` block, so nothing happens until you sync. `CreateNamespace=true` creates the `waves` namespace during the sync.

2. Apply it:

   ```bash
   kubectl apply -f sync-waves-app.yaml
   ```

   Expected output: `application.argoproj.io/sync-waves created`. The app shows **OutOfSync** and **Missing**.

   UI fallback: **Applications > + New App**. Application Name: `sync-waves`. Project Name: `default`. Under **Sync Options**, tick **Auto-Create Namespace**. Repository URL: your fork. Revision: `HEAD`. Path: `sync-waves`. Cluster URL: `https://kubernetes.default.svc`. Namespace: `waves`. Select **Create**.

## Predict the order

3. Open `sync-waves/manifests.yaml` in your clone. Find every `argocd.argoproj.io/hook` and `argocd.argoproj.io/sync-wave` annotation:

   ```bash
   grep -n -E "kind:|name:|hook|sync-wave" sync-waves/manifests.yaml
   ```

4. Write down the order you expect. Remember: phase first, then wave (default 0), then kind, then name. You should get:

   | Step | Resource | Why |
   |---|---|---|
   | 1 | Namespace `waves` | Created first by `CreateNamespace=true` |
   | 2 | Job `upgrade-sql-schema...` | PreSync hook, runs before everything else |
   | 3 | Service and ReplicaSet `backend` | Sync phase, wave 0 (no annotation), Service before ReplicaSet by kind |
   | 4 | Job `maint-page-up` | Sync hook in wave 1 |
   | 5 | Service and ReplicaSet `frontend` | Wave 2 |
   | 6 | Job `maint-page-down` | Sync hook in wave 3 |

   The PreSync Job uses `generateName`, so its name gets a random suffix. The two Sync hooks use the `BeforeHookCreation` deletion policy. There is no PostSync hook.

## Sync and watch

5. In a new terminal, start watching pods:

   ```bash
   kubectl get pods -n waves -w
   ```

   It prints `No resources found` and keeps watching.

6. In your first terminal, sync:

   ```bash
   argocd app sync sync-waves
   ```

7. Watch the pods appear in order: first an `upgrade-sql-schema...` pod runs for about 5 seconds and reaches `Completed`; then a `backend-...` pod; then a `maint-page-up-...` pod that completes; then a `frontend-...` pod; and last a `maint-page-down-...` pod. Each wave waits until the one before it is healthy.

   In the UI, open the app and select **Sync Status** to see each resource and hook with its result, while the resource tree fills in. When the sync finishes, the CLI prints a table with every resource, including the hooks, and `Phase: Succeeded`.

8. Press **Ctrl+C** in the watch terminal, then check:

   ```bash
   argocd app get sync-waves
   ```

   Expected: `Sync Status: Synced` and `Health Status: Healthy`.

## Ignore a replica change

The example has no Deployment: its workloads are ReplicaSets, which have the same `spec.replicas` field. You'll use the `backend` ReplicaSet.

9. Scale it by hand and refresh:

   ```bash
   kubectl scale replicaset backend -n waves --replicas=2
   argocd app get sync-waves --refresh
   ```

   The app is now **OutOfSync**, and the `backend` ReplicaSet row says `OutOfSync`. To see why, run `argocd app diff sync-waves`: the `replicas` line differs.

10. Add `ignoreDifferences` to `sync-waves-app.yaml`, under `spec` (at the same level as `syncPolicy`):

    ```yaml
      ignoreDifferences:
        - group: apps
          kind: ReplicaSet
          name: backend
          jsonPointers:
            - /spec/replicas
    ```

11. Apply the change and refresh:

    ```bash
    kubectl apply -f sync-waves-app.yaml
    argocd app get sync-waves --refresh
    kubectl get replicaset backend -n waves
    ```

    The app is **Synced** and **Healthy**, and the ReplicaSet still has 2 ready replicas. The manual change is now an expected difference.

## Check your work

You are done when:

- The pods were created in the order you predicted: the PreSync hook first, then waves 0, 1, 2 and 3.
- The `upgrade-sql-schema` hook ran and finished (`Completed`).
- After the manual scale and the `ignoreDifferences` rule, `argocd app get sync-waves` shows `Synced` and `Healthy`.

## Clean up

Delete the Application. Because of the finalizer, this also deletes the resources it deployed:

```bash
argocd app delete sync-waves --yes
kubectl delete namespace waves
```

`argocd app delete` asks for confirmation without `--yes`. Argo CD doesn't delete a namespace created by `CreateNamespace=true`, so delete `waves` yourself. Keep the guestbook app and the `lab` project for later labs.
