# Sync phases, waves and hooks: ordering a deployment

Your new backend version needs a database schema change. If the new pods start before the migration runs, they crash. And once the new version is up, you want a quick test to prove that everything works. By default, Argo CD applies all of an application's resources in one go. **Phases, waves and hooks** let you put them in order.

## Sync phases

Every sync runs in phases:

| Phase | When it runs |
|---|---|
| **PreSync** | Before the main manifests are applied |
| **Sync** | The main phase: your normal resources are applied here |
| **PostSync** | After the Sync phase succeeded and all resources are **Healthy** |
| **SyncFail** | Only when the sync operation fails |

If a PreSync hook fails, the sync stops and is marked failed, so nothing in the Sync phase is applied. A SyncFail hook is a good place for clean-up or an alert.

Two more phases are about deleting an application, not syncing it. **PreDelete** hooks run before the Application's resources are deleted, and **PostDelete** hooks run after they are all gone. They run only when the whole Application is deleted, never during a normal sync with pruning.

## Hooks

A **hook** is a resource that runs in a particular phase. It is usually a Job or a Pod, but it can be any kind, including an Argo Workflow. You make a resource a hook with the `argocd.argoproj.io/hook` annotation:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/hook: PreSync
```

Resources without the annotation belong to the Sync phase. PreSync and PostSync contain only hooks. The value `Skip` tells Argo CD not to apply that manifest at all.

Argo CD waits for each hook to finish. A Job hook succeeds when the Job completes, and fails when the Job fails.

### Hook deletion policies

Hooks would pile up after many syncs, so you choose when Argo CD deletes them with `argocd.argoproj.io/hook-delete-policy`:

| Policy | The hook is deleted |
|---|---|
| `HookSucceeded` | After the hook succeeded |
| `HookFailed` | After the hook failed |
| `BeforeHookCreation` | Just before a new one is created on the next sync |

With no policy, Argo CD uses **`BeforeHookCreation`**. It is meant for hooks with a fixed `metadata.name`. A hook can also use `metadata.generateName` to get a new name on every sync. Don't use `ttlSecondsAfterFinished` on hook Jobs: Argo CD needs to read the Job to know how the phase went.

## Sync waves

Within a phase, **waves** give a finer order. Set the `argocd.argoproj.io/sync-wave` annotation to an integer, written as a string:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
```

- Every resource and hook is in **wave 0** by default.
- Lower waves go first. **Negative** waves are allowed, so `-1` runs before everything in wave 0.
- Argo CD applies a wave, then waits until its resources are **in sync and healthy** before it starts the next wave. There is also a short delay between waves (two seconds by default).

Think of waves as boarding groups at an airport: group 1 must be seated before group 2 is called. If a resource in an early wave never becomes healthy, later waves never start.

When resources are pruned, the order is reversed: higher waves are pruned first.

## The full order

When a sync starts, Argo CD sorts everything by:

1. **Phase** (PreSync, Sync, PostSync)
2. **Wave** (lowest first)
3. **Kind** (Namespaces first, then other built-in kinds such as Secrets, ConfigMaps, Services and Deployments, then custom resources)
4. **Name**

So two Deployments in the same phase and wave are applied in alphabetical order, and a Namespace in the same wave is always created before them.

## Worked example: a migration before the app

```yaml
# 1. PreSync hook: runs first, deleted when it succeeds
apiVersion: batch/v1
kind: Job
metadata:
  name: db-migrate
  annotations:
    argocd.argoproj.io/hook: PreSync
    argocd.argoproj.io/hook-delete-policy: HookSucceeded
---
# 2. Sync phase, wave 0: the database
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: database
  annotations:
    argocd.argoproj.io/sync-wave: "0"
---
# 3. Sync phase, wave 1: the backend, after the database is healthy
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  annotations:
    argocd.argoproj.io/sync-wave: "1"
---
# 4. PostSync hook: a smoke test once everything is healthy
apiVersion: batch/v1
kind: Job
metadata:
  name: smoke-test
  annotations:
    argocd.argoproj.io/hook: PostSync
    argocd.argoproj.io/hook-delete-policy: BeforeHookCreation
```

The specs are left out to keep it short. The order is: `db-migrate` runs and must succeed; the `database` StatefulSet is applied and must become healthy; the `backend` Deployment is applied and must become healthy; then `smoke-test` runs. If the migration fails, the backend is never touched and the old version keeps running. If the smoke test fails, the sync is marked failed, and a SyncFail hook, if you have one, can raise an alert.

One catch: on the very first sync, the PreSync hook runs before the `database` StatefulSet exists, so the migration has nothing to connect to. This layout works when the database already exists, for example on later syncs or when it is managed outside this application. If the database is created in the same sync, make the migration a **Sync** hook in a wave after the database instead.

Hooks run on **every** sync, not only when something changed, so a migration must be safe to run twice.

## Try it

1. Take any application in a test namespace and add a Job with `argocd.argoproj.io/hook: PostSync` that runs `echo done` in a small image such as `busybox`, with `restartPolicy: Never`.
2. Give one of its Deployments `argocd.argoproj.io/sync-wave: "1"`.
3. Sync, and watch the order in the UI and with `kubectl get pods -n <namespace> -w`.
4. Clean up: remove the Job and the annotation from Git and sync with prune, or delete the test application.

## Exam tips

- Phase order: PreSync, then Sync, then PostSync. SyncFail runs only when the sync fails.
- The lowest sync wave goes first; the default is 0 and negative values are allowed.
- The full order is phase, wave, kind, then name.
- Know the three hook deletion policies, and that `BeforeHookCreation` is the default.
- A wave must be healthy before the next wave starts.

## Key terms

- **Sync phase**: a stage of a sync: PreSync, Sync, PostSync or SyncFail.
- **Hook**: a resource that runs in a given phase, set with the `argocd.argoproj.io/hook` annotation.
- **Sync wave**: an integer that orders resources within a phase.
- **Hook deletion policy**: when Argo CD deletes a hook resource.
