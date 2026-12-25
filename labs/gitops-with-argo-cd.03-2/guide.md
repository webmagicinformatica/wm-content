# Lab: Sync waves and hooks: run a database migration before the app starts

**Goal.** Build an application whose parts must start in order: a namespace and a ConfigMap of SQL migrations, then a PostgreSQL database, then a migration Job, then podinfo. Use sync waves and hooks to enforce that order, make a migration fail on purpose and see the sync stop before the app changes, clean up hook Jobs with a delete policy, add a smoke test after the sync, and tell Argo CD to ignore a field that something else changes.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. The database uses a 1 GiB volume from kind's built-in storage; no cloud cost. Time: about 30 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

`podinfo-dev` should be listed as `Synced` and `Healthy`. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. How the order will work

Argo CD syncs in **phases** (PreSync, Sync, PostSync) and, inside each phase, in **waves**: lower wave numbers first, and each wave must be applied and healthy before the next one starts.

| Wave | What | Why |
|---|---|---|
| -1 | Namespace, ConfigMap `migrations` | Everything else lives in the namespace and reads the SQL |
| 0 | PostgreSQL Service and StatefulSet | The database must be ready before migrations |
| 1 | Job `migrate` (a **Sync** hook) | Changes the schema before the new app version starts |
| 2 | podinfo Service and Deployment | The app starts last |
| PostSync | Job `smoke-test` | Checks the app after everything is healthy |

Why is the migration a Sync hook in wave 1 rather than a **PreSync** hook? PreSync runs before every resource of the Sync phase, so on the very first sync it would run before the database exists and fail. PreSync migrations are the right choice when the database is managed elsewhere (another app, or a cloud database). Here the database is part of the same app, so the migration takes a wave after it.

## 2. Write the manifests

```bash
mkdir -p apps/podinfo-waves
```

Wave -1, the namespace and the SQL:

```bash
cat > apps/podinfo-waves/00-namespace.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: podinfo-waves
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: migrations
  namespace: podinfo-waves
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
data:
  001-create-orders.sql: |
    CREATE TABLE IF NOT EXISTS orders (
      id SERIAL PRIMARY KEY,
      item TEXT NOT NULL,
      created_at TIMESTAMPTZ DEFAULT now()
    );
EOF
```

Wave 0, the database. It runs without a password, which is acceptable only in a throwaway lab cluster:

```bash
cat > apps/podinfo-waves/10-postgres.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: postgres
  namespace: podinfo-waves
  annotations:
    argocd.argoproj.io/sync-wave: "0"
spec:
  selector:
    app: postgres
  ports:
    - port: 5432
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: postgres
  namespace: podinfo-waves
  annotations:
    argocd.argoproj.io/sync-wave: "0"
spec:
  serviceName: postgres
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
        - name: postgres
          image: postgres:18-alpine
          env:
            # Lab only: no password. Never do this outside a throwaway cluster.
            - name: POSTGRES_HOST_AUTH_METHOD
              value: trust
          ports:
            - containerPort: 5432
          readinessProbe:
            exec:
              command: ["pg_isready", "-U", "postgres"]
            periodSeconds: 5
          volumeMounts:
            - name: data
              mountPath: /var/lib/postgresql
  volumeClaimTemplates:
    - metadata:
        name: data
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 1Gi
EOF
```

Wave 1, the migration Job. The `argocd.argoproj.io/hook: Sync` annotation makes it a hook: Argo CD creates it during every sync instead of treating it as a normal resource. `backoffLimit: 0` makes a failure final straight away:

```bash
cat > apps/podinfo-waves/20-migrate-job.yaml <<'EOF'
apiVersion: batch/v1
kind: Job
metadata:
  name: migrate
  namespace: podinfo-waves
  annotations:
    argocd.argoproj.io/hook: Sync
    argocd.argoproj.io/sync-wave: "1"
spec:
  backoffLimit: 0
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: postgres:18-alpine
          command: ["sh", "-c"]
          args:
            - |
              until pg_isready -h postgres -U postgres; do sleep 2; done
              for f in /migrations/*.sql; do
                echo "Running $f"
                psql -h postgres -U postgres -v ON_ERROR_STOP=1 -f "$f" || exit 1
              done
              psql -h postgres -U postgres -c '\dt'
          volumeMounts:
            - name: migrations
              mountPath: /migrations
      volumes:
        - name: migrations
          configMap:
            name: migrations
EOF
```

Wave 2, podinfo. Its message says which schema it expects:

```bash
cat > apps/podinfo-waves/30-podinfo.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: podinfo
  namespace: podinfo-waves
  annotations:
    argocd.argoproj.io/sync-wave: "2"
spec:
  selector:
    app: podinfo
  ports:
    - port: 9898
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: podinfo
  namespace: podinfo-waves
  annotations:
    argocd.argoproj.io/sync-wave: "2"
spec:
  replicas: 1
  selector:
    matchLabels:
      app: podinfo
  template:
    metadata:
      labels:
        app: podinfo
    spec:
      containers:
        - name: podinfo
          image: ghcr.io/stefanprodan/podinfo:7.0.0
          env:
            - name: PODINFO_UI_MESSAGE
              value: "Schema 001 applied"
          ports:
            - containerPort: 9898
          readinessProbe:
            httpGet:
              path: /readyz
              port: 9898
EOF
```

And the Application, with manual sync so you control each run:

```bash
cat > argocd/podinfo-waves.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo-waves
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/podinfo-waves
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo-waves
EOF

git add apps/podinfo-waves argocd/podinfo-waves.yaml
git commit -m "Add podinfo-waves: database, migration and app in waves"
git push
kubectl apply -f argocd/podinfo-waves.yaml
```

## 3. Sync and watch the order

Open **podinfo-waves** in the UI so you can watch, then sync from the CLI:

```bash
argocd app sync podinfo-waves --timeout 300
```

The CLI prints a line each time a resource changes state, with a timestamp. Read them in order: the Namespace and ConfigMap first, then the postgres Service and StatefulSet (which take 20 to 40 seconds to become healthy while the image is pulled), then `migrate` with **HOOK** `Sync` going `Running` and then `Succeeded`, and only then the podinfo Service and Deployment. The final block shows `Phase: Succeeded`.

Look at the finished operation again at any time:

```bash
argocd app get podinfo-waves --show-operation
```

The **Operation** section shows the phase, the start and finish times and the message, followed by every resource with its hook type and result. Check that the migration ran and created the table:

```bash
kubectl -n podinfo-waves logs job/migrate
```

The log shows `Running /migrations/001-create-orders.sql`, `CREATE TABLE`, and a table list containing `orders`.

## 4. Make a migration fail

Add a second migration with a typo (`COLUM`), and a podinfo change that depends on it:

```bash
cat >> apps/podinfo-waves/00-namespace.yaml <<'EOF'
  002-add-status.sql: |
    ALTER TABLE orders ADD COLUM status TEXT DEFAULT 'new';
EOF
sed -i 's/Schema 001 applied/Schema 002 applied/' apps/podinfo-waves/30-podinfo.yaml
git commit -am "Add migration 002 (with a typo) and expect schema 002"
git push
argocd app get podinfo-waves --refresh > /dev/null
argocd app sync podinfo-waves --timeout 180
```

This time the output shows `migrate` going `Running` and then `Failed` with `Job has reached the specified backoff limit`, and the operation ends with `Phase: Failed` and `one or more synchronization tasks completed unsuccessfully`. Look at the podinfo Deployment in the same output: it is still `OutOfSync`. Argo CD stopped at wave 1, so wave 2 never ran. Check that the old version is still serving:

```bash
kubectl -n podinfo-waves get deployment podinfo \
  -o jsonpath='{.spec.template.spec.containers[0].env[0].value}{"\n"}'
kubectl -n podinfo-waves logs job/migrate | tail -3
```

The message is still `Schema 001 applied`, and the Job's log ends with the PostgreSQL syntax error near `COLUM`. This is what waves buy you: a failed schema change doesn't take the app down with it.

## 5. Fix it and clean up hook Jobs automatically

Fix the SQL and add a delete policy to the migration Job:

```bash
sed -i 's/ADD COLUM status/ADD COLUMN IF NOT EXISTS status/' apps/podinfo-waves/00-namespace.yaml
sed -i 's|    argocd.argoproj.io/hook: Sync|    argocd.argoproj.io/hook: Sync\n    argocd.argoproj.io/hook-delete-policy: BeforeHookCreation,HookSucceeded|' \
  apps/podinfo-waves/20-migrate-job.yaml
grep -A3 "annotations:" apps/podinfo-waves/20-migrate-job.yaml
```

- **BeforeHookCreation** deletes the Job left over from the previous sync before creating a new one (a Job's spec can't be changed, so a same-named Job must go first). This is also the default when no policy is set.
- **HookSucceeded** deletes the Job once it succeeds, so successful runs leave nothing behind. A failed Job is kept, so you can read its logs.

Migrations should be safe to run more than once, which is why both SQL files use `IF NOT EXISTS`: the migration Job runs on every sync.

## 6. Add a smoke test after the sync

A **PostSync** hook runs after every resource is synced and healthy. Add one that calls podinfo's health endpoint:

```bash
cat > apps/podinfo-waves/40-smoke-test.yaml <<'EOF'
apiVersion: batch/v1
kind: Job
metadata:
  name: smoke-test
  namespace: podinfo-waves
  annotations:
    argocd.argoproj.io/hook: PostSync
    argocd.argoproj.io/hook-delete-policy: BeforeHookCreation
spec:
  backoffLimit: 2
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: curl
          image: curlimages/curl:8.17.0
          args: ["-fsS", "--retry", "5", "--retry-connrefused", "http://podinfo:9898/healthz"]
EOF
```

## 7. Ignore a field that something else changes

Sometimes another controller owns a field, for example an autoscaler that sets a Deployment's replicas. Without help, Argo CD would show the app as OutOfSync forever. Add an `ignoreDifferences` rule to the Application:

```bash
cat >> argocd/podinfo-waves.yaml <<'EOF'
  ignoreDifferences:
    - group: apps
      kind: Deployment
      name: podinfo
      jsonPointers:
        - /spec/replicas
EOF
```

Commit everything, apply the Application and sync:

```bash
git add -A
git commit -m "Fix migration 002, clean up hooks, add a smoke test, ignore replicas"
git push
kubectl apply -f argocd/podinfo-waves.yaml
argocd app get podinfo-waves --refresh > /dev/null
argocd app sync podinfo-waves --timeout 300
```

This time `migrate` ends `Succeeded`, podinfo is updated, and then `smoke-test` with **HOOK** `PostSync` goes `Running` and `Succeeded`. The operation ends `Phase: Succeeded`. List the Jobs:

```bash
kubectl -n podinfo-waves get jobs
```

Only `smoke-test` is there: `migrate` was deleted because it succeeded. Now play the autoscaler:

```bash
kubectl -n podinfo-waves scale deployment podinfo --replicas=3
argocd app get podinfo-waves --refresh | grep -E "Sync Status|Health Status"
```

The app stays `Synced`: the replica difference is ignored. Note that a later sync would still apply Git's `replicas: 1` unless you also add the sync option `RespectIgnoreDifferences=true`; the simplest fix in real projects is to remove `replicas` from Git when an autoscaler owns it.

## Check your work

- The first sync's output shows the waves in order: wave -1, the database, the `migrate` hook, then podinfo.
- The sync with the broken migration ended `Phase: Failed`, and podinfo still said `Schema 001 applied`.
- The fixed sync succeeded, `kubectl get jobs` showed no `migrate` Job afterwards, and `smoke-test` succeeded as a PostSync hook.
- After `kubectl scale`, the app stayed `Synced`.

## Clean up

Delete the application with cascade; its namespace, database and volume go with it, because the Namespace is one of the app's resources:

```bash
argocd app delete podinfo-waves --yes
sleep 30
kubectl get namespace podinfo-waves
```

The last command answers `NotFound`. Remove the Application manifest too, so it isn't applied again by accident; keep the app's files under `apps/podinfo-waves/` as a reference:

```bash
git rm argocd/podinfo-waves.yaml
git commit -m "Remove the podinfo-waves Application"
git push
```

Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
