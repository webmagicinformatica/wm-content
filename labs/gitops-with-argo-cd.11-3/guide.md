# Lab: Troubleshooting: fix four broken applications

**Goal.** Practise the work you'll do most often with Argo CD: finding out why an app isn't green. You add an app of apps called `troubleshoot` that creates four broken applications, each with a different, realistic fault. For each one you read the evidence, write down the symptom and the root cause, and fix it in Git without deleting the app. Finally you delete the whole set and free a child that gets stuck in deletion.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. No cloud account and no cost. Time: about 35 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`. Open a notes file to record what you find: `code notes-troubleshoot.md` (keep it out of Git, or commit it if you like your notes there).

**Don't read ahead.** Each section tells you how to investigate before it tells you the answer. Try to name the cause yourself first.

## 1. Create the broken apps

The workloads are small podinfo Deployments. Create them:

```bash
mkdir -p apps/troubleshoot/{apps,comparison,outofsync,namespace,progressing}

cat > /tmp/ts-deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: NAME
spec:
  replicas: 1
  selector:
    matchLabels:
      app: NAME
  template:
    metadata:
      labels:
        app: NAME
    spec:
      containers:
        - name: podinfo
          image: ghcr.io/stefanprodan/podinfo:7.0.0
          ports:
            - containerPort: 9898
          readinessProbe:
            httpGet:
              path: /readyz
              port: 9898
          resources:
            requests:
              cpu: 10m
              memory: 32Mi
EOF
sed 's/NAME/api/g' /tmp/ts-deployment.yaml > apps/troubleshoot/comparison/deployment.yaml
sed 's/NAME/worker/g' /tmp/ts-deployment.yaml > apps/troubleshoot/outofsync/deployment.yaml
sed 's/NAME/web/g' /tmp/ts-deployment.yaml > apps/troubleshoot/namespace/deployment.yaml
sed 's/NAME/checkout/g; s/^spec:$/spec:\n  progressDeadlineSeconds: 3600/; s/              port: 9898/              port: 8080/' \
  /tmp/ts-deployment.yaml > apps/troubleshoot/progressing/deployment.yaml
rm /tmp/ts-deployment.yaml
```

Add the extra files that carry the faults:

```bash
cat > apps/troubleshoot/comparison/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yml
  - audit-configmap.yaml
EOF

cat > apps/troubleshoot/comparison/audit-configmap.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: audit-settings
  finalizers:
    - example.com/keep-until-audited
data:
  retention: "30d"
EOF

cat > apps/troubleshoot/outofsync/feature-flags.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: feature-flags
data:
  new-checkout: "on"
EOF

cat > apps/troubleshoot/progressing/feature-flags.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: feature-flags
  namespace: ts-outofsync
data:
  new-checkout: "off"
EOF
```

Now the four child Applications. They all use automated sync with self-heal, and the `resources-finalizer.argocd.argoproj.io` finalizer, so deleting an app also deletes what it deployed:

```bash
for NAME in comparison outofsync progressing; do
cat > apps/troubleshoot/apps/$NAME.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: ts-$NAME
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/troubleshoot/$NAME
  destination:
    server: https://kubernetes.default.svc
    namespace: ts-$NAME
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
EOF
done

cat > apps/troubleshoot/apps/namespace.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: ts-namespace
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/troubleshoot/namespace
  destination:
    server: https://kubernetes.default.svc
    namespace: ts-missing-ns
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
EOF
```

And the parent, added to the cluster the usual way:

```bash
cat > clusters/gitops-lab/troubleshoot.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: troubleshoot
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/troubleshoot/apps
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
EOF

git add apps/troubleshoot clusters/gitops-lab/troubleshoot.yaml
git commit -m "Add the troubleshoot app of apps"
git push
argocd app get root --refresh > /dev/null
sleep 90
argocd app list | grep -E "NAME|ts-|troubleshoot"
```

You see `troubleshoot` and four children: `ts-comparison`, `ts-outofsync`, `ts-namespace` and `ts-progressing`. None of them is fully green. Open the UI too and keep it beside the terminal.

## 2. A toolkit for every app

Use the same few commands on each app, from the outside in:

| Question | Command | In the UI |
|---|---|---|
| What's the overall state? | `argocd app get <app>` | The app's header and status panel |
| Is there an app-level problem? | the **CONDITION** table in `argocd app get` | Warning banner, **App Conditions** |
| What did the last sync do? | `argocd app get <app> --show-operation` | **Sync Status** panel, last operation |
| What differs from Git? | `argocd app diff <app>` | **App Diff** |
| What do Kubernetes objects say? | `kubectl -n <ns> get events --sort-by=.lastTimestamp` | each resource's **Events** tab |
| What does the app say? | `kubectl -n <ns> logs deploy/<name>` | the pod's **Logs** tab |

## 3. ts-comparison

```bash
argocd app get ts-comparison | grep -A3 CONDITION
```

**Symptom.** Sync status `Unknown`, condition `ComparisonError`. The message says `failed to generate manifest`, then `kustomize build ... failed`, and further on `accumulating resources from 'deployment.yml'` and a missing-file error.

A **ComparisonError** means Argo CD couldn't even produce the desired state, so it can't compare or sync anything. The cause is always in the source: a wrong path, a broken Kustomize or Helm file, a missing chart, or a repository it can't reach. Render it yourself to confirm:

```bash
kubectl kustomize apps/troubleshoot/comparison
ls apps/troubleshoot/comparison
```

**Root cause.** The kustomization lists `deployment.yml`, but the file is `deployment.yaml`. Fix it in Git:

```bash
sed -i 's/deployment.yml$/deployment.yaml/' apps/troubleshoot/comparison/kustomization.yaml
kubectl kustomize apps/troubleshoot/comparison | grep "^kind:"
git commit -am "ts-comparison: fix the file name in the kustomization"
git push
argocd app get ts-comparison --refresh > /dev/null
sleep 30
argocd app get ts-comparison | grep -E "Sync Status|Health Status"
```

The render now prints a ConfigMap and a Deployment, and the app becomes `Synced` and `Healthy`. Write it down: *ComparisonError → typo in the kustomization's resource list.*

## 4. ts-outofsync

Watch it for a minute:

```bash
for i in 1 2 3 4 5 6; do
  argocd app list | grep -E "ts-(outofsync|progressing)"
  kubectl -n ts-outofsync get configmap feature-flags -o jsonpath='{.data.new-checkout}{"\n"}'
  sleep 10
done
```

**Symptom.** The value of `new-checkout` flips between `on` and `off`, and `ts-outofsync` keeps going `OutOfSync` and back. `ts-progressing` flips too, out of step with it. Read the conditions:

```bash
argocd app get ts-outofsync | grep -A3 CONDITION
argocd app get ts-progressing | grep -A3 CONDITION
```

One or both show `SharedResourceWarning` with `ConfigMap/feature-flags is part of applications argocd/ts-progressing and ts-outofsync`. Two apps manage the **same object** with different values, and self-heal makes each of them put its own version back. Neither will ever stay in sync. Argo CD records which app owns an object in its tracking annotation; look at it change:

```bash
kubectl -n ts-outofsync get configmap feature-flags \
  -o jsonpath='{.metadata.annotations.argocd\.argoproj\.io/tracking-id}{"\n"}'
```

It shows `ts-outofsync:...` or `ts-progressing:...`, whichever applied last.

**Root cause.** `apps/troubleshoot/progressing/feature-flags.yaml` hard-codes `namespace: ts-outofsync`, so a second app writes into another app's namespace. Other common causes of an endless OutOfSync are a controller that changes a field you set in Git (an autoscaler changing `replicas`) and fields the API server rewrites. For those, the fix is to stop setting the field, or to add `ignoreDifferences`. Here, one app must stop managing the object:

```bash
git rm apps/troubleshoot/progressing/feature-flags.yaml
git commit -m "ts-progressing: stop managing ts-outofsync's ConfigMap"
git push
argocd app get ts-progressing --refresh > /dev/null
argocd app get ts-outofsync --refresh > /dev/null
sleep 30
argocd app get ts-outofsync | grep -E "Sync Status|Health Status"
kubectl -n ts-outofsync get configmap feature-flags -o jsonpath='{.data.new-checkout}{"\n"}'
```

If `ts-progressing` owned the ConfigMap at that moment, it prunes it, and `ts-outofsync` recreates it at its next self-heal. Within a minute the value is `on` and stays `on`, and `ts-outofsync` is `Synced` and `Healthy`. Note: *endless OutOfSync → two apps managing one ConfigMap (SharedResourceWarning).*

## 5. ts-namespace

```bash
argocd app get ts-namespace --show-operation | grep -E "Sync Status|Phase|Message"
```

**Symptom.** `OutOfSync`, health `Missing`, and an operation whose message says `namespaces "ts-missing-ns" not found`. While Argo CD retries (automated sync tries five times, waiting longer each time) the phase is `Running` and the message mentions the retry; after the last attempt it is `Failed`. In the UI, the app's status panel shows **Sync failed** (or **Syncing** while it retries) with the same message.

**Root cause.** The destination namespace doesn't exist, and nothing creates it: the other children have the `CreateNamespace=true` sync option, this one doesn't. Fix it in the child's Application file:

```bash
cat >> apps/troubleshoot/apps/namespace.yaml <<'EOF'
    syncOptions:
      - CreateNamespace=true
EOF
tail -6 apps/troubleshoot/apps/namespace.yaml
git commit -am "ts-namespace: create the destination namespace"
git push
argocd app get troubleshoot --refresh > /dev/null
sleep 10
argocd app terminate-op ts-namespace
sleep 20
argocd app get ts-namespace --show-operation | grep -E "Sync Status|Health Status|Phase"
```

The parent app updates `ts-namespace` with the new option. A sync that is still retrying keeps the options it started with, so `argocd app terminate-op` stops it; if the retries had already finished, the command just says there is no operation to terminate. The next automated sync uses the new option, creates the namespace and ends `Succeeded`, and the app is `Synced` and `Healthy`. Note: *SyncFailed → destination namespace missing; added CreateNamespace=true.*

## 6. ts-progressing

```bash
argocd app get ts-progressing | grep -E "Sync Status|Health Status|Deployment"
kubectl -n ts-progressing get pods
```

**Symptom.** `Synced`, but health `Progressing` and it never finishes. The Deployment's health message is `Waiting for rollout to finish: 0 of 1 updated replicas are available...`. The pod is `Running` but `0/1` ready. Ask Kubernetes why, then ask the app:

```bash
kubectl -n ts-progressing get events --sort-by=.lastTimestamp | grep -i readiness | tail -3
kubectl -n ts-progressing logs deploy/checkout | head -5
```

The events say `Readiness probe failed: Get "http://<pod IP>:8080/readyz": ... connection refused`, while podinfo's log shows it started its HTTP server on port `9898`.

**Root cause.** The readiness probe checks port 8080, but the app listens on 9898, so the pod never becomes ready. `progressDeadlineSeconds: 3600` stretches the time before Kubernetes gives up on the rollout to an hour, so the app sits in `Progressing` instead of turning `Degraded` after the usual ten minutes. Fix the probe:

```bash
grep -n "port:" apps/troubleshoot/progressing/deployment.yaml
sed -i 's/              port: 8080/              port: 9898/' apps/troubleshoot/progressing/deployment.yaml
git commit -am "ts-progressing: readiness probe on the right port"
git push
argocd app get ts-progressing --refresh > /dev/null
sleep 40
argocd app get ts-progressing | grep -E "Sync Status|Health Status"
```

The new pod becomes ready, and the app is `Synced` and `Healthy`. Note: *stuck Progressing → readiness probe on the wrong port.*

Check all four together:

```bash
argocd app list | grep -E "ts-|troubleshoot"
```

Every child, and `troubleshoot` itself, is `Synced` and `Healthy`.

## 7. Delete the set and free a stuck child

Remove the parent from Git. The root app prunes the `troubleshoot` Application; its finalizer deletes the four children; their finalizers delete their resources:

```bash
git rm clusters/gitops-lab/troubleshoot.yaml
git commit -m "Remove the troubleshoot apps"
git push
argocd app get root --refresh > /dev/null
sleep 45
argocd app list | grep -E "ts-|troubleshoot"
```

Three children disappear, but `ts-comparison` and `troubleshoot` stay. Find out what's blocking:

```bash
kubectl -n argocd get application ts-comparison \
  -o jsonpath='{.metadata.deletionTimestamp}{"  "}{.metadata.finalizers}{"\n"}'
argocd app get ts-comparison | sed -n '/^GROUP/,$p'
```

The Application has a deletion time and still carries `resources-finalizer.argocd.argoproj.io`: Argo CD won't remove the finalizer until every resource of the app is gone. In the resource list, the Deployment is gone, but the ConfigMap `audit-settings` is still there, shown as `Progressing` (it's being deleted). Look at it:

```bash
kubectl -n ts-comparison get configmap audit-settings \
  -o jsonpath='{.metadata.deletionTimestamp}{"  "}{.metadata.finalizers}{"\n"}'
```

It has a deletion time and the finalizer `example.com/keep-until-audited`. A **finalizer** is a note that says "some controller must clean up before this object may go". No controller in this cluster handles `example.com/keep-until-audited`, so the ConfigMap waits forever, and so does everything above it. That chain (a resource waiting on a finalizer, an app waiting on the resource, the parent waiting on the app) is the usual shape of a stuck deletion.

Remove the finalizer only when you know what it guards. Here nothing guards it:

```bash
kubectl -n ts-comparison patch configmap audit-settings --type merge -p '{"metadata":{"finalizers":null}}'
sleep 20
argocd app list | grep -E "ts-|troubleshoot"
argocd app get root | grep -E "Sync Status|Health Status"
```

The ConfigMap goes, then `ts-comparison`, then `troubleshoot`. The list is empty and `root` is `Synced` again.

## Check your work

- Before deleting, all four apps were `Synced` and `Healthy` after fixes made in Git (plus stopping one retrying sync).
- Your notes name each root cause: a misspelled file in the kustomization (ComparisonError), two apps managing one ConfigMap (endless OutOfSync), a missing namespace without `CreateNamespace` (SyncFailed), and a readiness probe on the wrong port (stuck Progressing).
- After the last step, `argocd app list` shows no `ts-` app and no `troubleshoot`.

## Clean up

Everything from this lab is deleted in the last step, except the namespaces that `CreateNamespace` created, which apps never delete. Remove them and the lab's files:

```bash
kubectl delete namespace ts-comparison ts-outofsync ts-missing-ns ts-progressing --ignore-not-found
git rm -r -q apps/troubleshoot
git commit -m "Remove the troubleshoot lab files"
git push
```

Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
