# Lab: Custom health checks: teach Argo CD when a resource is ready

**Goal.** Argo CD knows when a Deployment or a Rollout is healthy, but it knows nothing about custom resources nobody has taught it. You install a small CRD called `Backup`, see Argo CD call an app healthy while its backup has failed, and fix that with a **Lua health check** that reads the backup's `status.phase`. Then you add a **resource action** `retry` that a person can run from Argo CD to start a failed backup again.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. No controller runs for the `Backup` resource: you play the controller by editing its status by hand. No cloud account and no cost. Time: about 25 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. Install the Backup CRD and one Backup through an app

A **CustomResourceDefinition** (CRD) adds a new kind of resource to the Kubernetes API. This one, `Backup` in the group `lab.example.com`, has a `spec` (what to back up, and when) and a `status` with a `phase` that a backup controller would normally set:

```bash
mkdir -p apps/backup-demo
cat > apps/backup-demo/crd.yaml <<'EOF'
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: backups.lab.example.com
spec:
  group: lab.example.com
  scope: Namespaced
  names:
    kind: Backup
    plural: backups
    singular: backup
  versions:
    - name: v1alpha1
      served: true
      storage: true
      subresources:
        status: {}
      additionalPrinterColumns:
        - name: Phase
          type: string
          jsonPath: .status.phase
      schema:
        openAPIV3Schema:
          type: object
          properties:
            spec:
              type: object
              properties:
                database:
                  type: string
                schedule:
                  type: string
            status:
              type: object
              properties:
                phase:
                  type: string
                  enum: ["Pending", "Running", "Completed", "Failed"]
                message:
                  type: string
EOF

cat > apps/backup-demo/backup.yaml <<'EOF'
apiVersion: lab.example.com/v1alpha1
kind: Backup
metadata:
  name: orders-nightly
spec:
  database: orders
  schedule: "0 2 * * *"
EOF
```

- `subresources.status: {}` turns on the **status subresource**: `status` can only be changed through a separate API endpoint, the way real controllers work, and a normal apply never touches it.
- `additionalPrinterColumns` adds a **PHASE** column to `kubectl get backups`.

Add an Application:

```bash
cat > clusters/gitops-lab/backup-demo.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: backup-demo
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/backup-demo
  destination:
    server: https://kubernetes.default.svc
    namespace: backup-demo
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
EOF

git add apps/backup-demo clusters/gitops-lab/backup-demo.yaml
git commit -m "Add the Backup CRD and a backup-demo app"
git push
argocd app get root --refresh > /dev/null
sleep 30
argocd app get backup-demo | sed -n '/^Health Status/p;/^GROUP/,$p'
```

The CRD and the Backup are in the same app; Argo CD applies the CRD first, so the Backup can be created in the same sync. The app shows `Health Status: Healthy`. In the resource list, the CRD is `Healthy` and the Backup's **HEALTH** column is **empty**: Argo CD has no idea how to judge it, so it ignores it when it works out the app's health.

Now pretend the backup failed:

```bash
kubectl -n backup-demo patch backup orders-nightly --subresource=status --type merge \
  -p '{"status":{"phase":"Failed","message":"Disk full on backup volume"}}'
kubectl -n backup-demo get backups
argocd app get backup-demo --refresh | grep "Health Status"
```

`kubectl` shows **PHASE** `Failed`, and Argo CD still says `Healthy`. That's the problem a custom health check solves. `--subresource=status` sends the patch to the status endpoint; without it, the API server would drop the change.

## 2. Write a Lua health check

Argo CD runs health checks written in **Lua**, a small scripting language. The script gets the live resource as `obj` and returns a table `hs` with `status` (`Healthy`, `Progressing`, `Degraded`, `Suspended`, `Missing` or `Unknown`) and a `message`. It lives in `argocd-cm` under the key `resource.customizations.health.<group>_<Kind>`.

Write the change as a file, as you did for users and RBAC:

```bash
cat > platform/argocd/argocd-cm-backup.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-cm
data:
  resource.customizations.health.lab.example.com_Backup: |
    hs = {}
    if obj.status ~= nil and obj.status.phase ~= nil then
      local phase = obj.status.phase
      if phase == "Pending" or phase == "Running" then
        hs.status = "Progressing"
        hs.message = "Backup is " .. phase
        return hs
      end
      if phase == "Completed" then
        hs.status = "Healthy"
        hs.message = "Backup completed"
        return hs
      end
      if phase == "Failed" then
        hs.status = "Degraded"
        hs.message = obj.status.message or "Backup failed"
        return hs
      end
    end
    hs.status = "Progressing"
    hs.message = "Waiting for the backup controller to report a phase"
    return hs
EOF
```

Reading it from the top:

- `Pending` and `Running` map to **Progressing**, with the phase in the message.
- `Completed` maps to **Healthy**.
- `Failed` maps to **Degraded**, using the resource's own message if it has one (`or` gives a default when `obj.status.message` is `nil`).
- A Backup with no phase yet is **Progressing**: a new resource shouldn't count as healthy before its controller has said anything.

## 3. Test it before you apply it

`argocd admin settings resource-overrides health` runs a health check against a resource file and a local copy of `argocd-cm`, without touching the cluster. Create three sample Backups in a scratch folder outside the repository:

```bash
mkdir -p /tmp/backup-tests
for PHASE in Running Completed Failed; do
cat > /tmp/backup-tests/backup-$PHASE.yaml <<EOF
apiVersion: lab.example.com/v1alpha1
kind: Backup
metadata:
  name: orders-nightly
  namespace: backup-demo
spec:
  database: orders
status:
  phase: $PHASE
  message: "Disk full on backup volume"
EOF
done

for PHASE in Running Completed Failed; do
  echo "== $PHASE"
  argocd admin settings resource-overrides health /tmp/backup-tests/backup-$PHASE.yaml \
    --argocd-cm-path platform/argocd/argocd-cm-backup.yaml 2>/dev/null
done
```

The command prints a few log lines on stderr (hidden here), then the result:

- `Running`: `STATUS: Progressing`, `MESSAGE: Backup is Running`
- `Completed`: `STATUS: Healthy`, `MESSAGE: Backup completed`
- `Failed`: `STATUS: Degraded`, `MESSAGE: Disk full on backup volume`

If you see a Lua error instead, check the indentation of the script in the file: everything under the key must be indented by four spaces.

## 4. Apply it and watch the app's health follow

```bash
kubectl -n argocd patch configmap argocd-cm --type merge --patch-file platform/argocd/argocd-cm-backup.yaml
sleep 5
argocd app get backup-demo --refresh | grep -E "Health Status|Backup"
```

The Backup is still `Failed`, and now Argo CD agrees: the Backup's **HEALTH** is `Degraded`, and the app's health is `Degraded`. In the UI, the **backup-demo** tile turns red, and clicking the Backup shows the message `Disk full on backup volume`.

Play the controller through a whole run:

```bash
kubectl -n backup-demo patch backup orders-nightly --subresource=status --type merge \
  -p '{"status":{"phase":"Running","message":""}}'
sleep 3
argocd app get backup-demo --refresh | grep -E "Health Status|Backup"

kubectl -n backup-demo patch backup orders-nightly --subresource=status --type merge \
  -p '{"status":{"phase":"Completed","message":"Backup finished"}}'
sleep 3
argocd app get backup-demo --refresh | grep -E "Health Status|Backup"

kubectl -n backup-demo patch backup orders-nightly --subresource=status --type merge \
  -p '{"status":{"phase":"Failed","message":"Disk full on backup volume"}}'
sleep 3
argocd app get backup-demo --refresh | grep -E "Health Status|Backup"
```

The app's health follows each change: `Progressing` while the phase is `Running`, `Healthy` when it's `Completed`, and `Degraded` when it's `Failed`. The app stays `Synced` throughout: status isn't part of the desired state in Git, so editing it is not drift.

## 5. Add a resource action: retry

A **resource action** is a button (and a CLI command) that changes a live resource in a defined way. You've already used the built-in actions for Rollouts. Actions live in `argocd-cm` under `resource.customizations.actions.<group>_<Kind>`, with two parts:

- `discovery.lua` returns which actions exist for a resource and whether each is enabled right now;
- `definitions` holds each action's `action.lua`, which returns the changed resource.

Add `retry`, enabled only when a backup has failed, which sets the phase back to `Pending` so the controller would start again:

```bash
cat >> platform/argocd/argocd-cm-backup.yaml <<'EOF'
  resource.customizations.actions.lab.example.com_Backup: |
    discovery.lua: |
      actions = {}
      actions["retry"] = {["disabled"] = true}
      if obj.status ~= nil and obj.status.phase == "Failed" then
        actions["retry"]["disabled"] = false
      end
      return actions
    definitions:
      - name: retry
        action.lua: |
          if obj.status == nil then
            obj.status = {}
          end
          obj.status.phase = "Pending"
          obj.status.message = "Retry requested from Argo CD"
          return obj
EOF
```

Test it offline first:

```bash
argocd admin settings resource-overrides list-actions /tmp/backup-tests/backup-Failed.yaml \
  --argocd-cm-path platform/argocd/argocd-cm-backup.yaml 2>/dev/null
argocd admin settings resource-overrides run-action /tmp/backup-tests/backup-Failed.yaml retry \
  --argocd-cm-path platform/argocd/argocd-cm-backup.yaml 2>/dev/null
argocd admin settings resource-overrides list-actions /tmp/backup-tests/backup-Completed.yaml \
  --argocd-cm-path platform/argocd/argocd-cm-backup.yaml 2>/dev/null
```

- For the failed Backup, `list-actions` shows `retry` with **DISABLED** `false`.
- `run-action` prints `Following fields have been changed:` and a diff: `phase: Failed` becomes `phase: Pending`, and the message changes.
- For the completed Backup, `retry` is listed with **DISABLED** `true`.

Apply it and run it for real:

```bash
kubectl -n argocd patch configmap argocd-cm --type merge --patch-file platform/argocd/argocd-cm-backup.yaml
sleep 5
argocd app actions list backup-demo --kind Backup
argocd app actions run backup-demo retry --kind Backup --resource-name orders-nightly
sleep 3
kubectl -n backup-demo get backup orders-nightly -o jsonpath='{.status}{"\n"}'
argocd app get backup-demo --refresh | grep -E "Health Status|Backup"
```

`actions list` shows `retry`, enabled, for `orders-nightly`. After `actions run`, the status is `{"message":"Retry requested from Argo CD","phase":"Pending"}`, and the app is `Progressing`. Argo CD saw that the action changed `status` and sent that part to the status subresource for you.

In the UI, the same action is in the Backup's menu (the three dots on the resource box). Set the phase to `Failed` again with the patch from step 4 and try it from there: **retry** is clickable while the backup has failed and greyed out otherwise.

Commit the file, so the check and the action are recorded in Git:

```bash
git add platform/argocd/argocd-cm-backup.yaml
git commit -m "Lua health check and retry action for Backup"
git push
```

## Check your work

- With the health check in place, the Backup showed `Progressing` while its phase was `Running`, `Healthy` when `Completed`, and `Degraded` when `Failed`, and the app's health followed.
- `argocd admin settings resource-overrides health` returned the same three results from files, before you applied anything.
- `argocd app actions run backup-demo retry ...` set the Backup's phase back to `Pending`.

## Clean up

Delete the Backup app and the CRD. Removing the Application file makes the root app delete the `backup-demo` Application; then delete the CRD and the namespace, which an app without a resources finalizer leaves behind:

```bash
git rm clusters/gitops-lab/backup-demo.yaml
git rm -r apps/backup-demo
git commit -m "Remove the backup demo"
git push
argocd app get root --refresh > /dev/null
sleep 20
argocd app list | grep backup-demo
kubectl delete crd backups.lab.example.com --ignore-not-found
kubectl delete namespace backup-demo --ignore-not-found
rm -rf /tmp/backup-tests
```

`argocd app list` no longer shows `backup-demo`. Deleting the CRD also deletes every Backup. The Lua check and the action can stay in `argocd-cm`; they do nothing without the CRD, and the file in `platform/argocd/` reminds you they're there. If you'd rather remove them, run `kubectl -n argocd patch configmap argocd-cm --type merge -p '{"data":{"resource.customizations.health.lab.example.com_Backup":null,"resource.customizations.actions.lab.example.com_Backup":null}}'` and `git rm platform/argocd/argocd-cm-backup.yaml`.

Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
