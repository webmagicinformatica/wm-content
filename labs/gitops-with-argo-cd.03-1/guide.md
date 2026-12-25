# Lab: Automated sync, prune and self-heal: watch Argo CD undo drift

**Goal.** Turn on automated sync for `podinfo-dev` one setting at a time and see what each does: automated sync deploys Git changes without a button, self-heal undoes manual changes in the cluster, and prune deletes what you remove from Git. Then protect one resource from pruning with an annotation and read how Argo CD reports it.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster, Argo CD and `podinfo-dev` from the earlier labs. No cloud cost. Time: about 25 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app get podinfo-dev | grep -E "Sync Status|Health Status"
```

The app should be `Synced` and `Healthy` with two replicas. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`. Keep the UI open on **podinfo-dev** in a browser tab while you work: changes show up there live.

## 1. Add two ConfigMaps to play with

Add a file with two ConfigMaps. The second carries the annotation `argocd.argoproj.io/sync-options: Prune=false`, which tells Argo CD never to delete it:

```bash
cat > apps/podinfo/base/configmap.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: podinfo-keep
  annotations:
    argocd.argoproj.io/sync-options: Prune=false
data:
  note: "Argo CD never prunes this one."
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: podinfo-notes
data:
  note: "This ConfigMap will be removed from Git later in the lab."
EOF

cat > apps/podinfo/base/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yaml
  - service.yaml
  - configmap.yaml
EOF
```

## 2. Turn on automated sync (without prune and self-heal)

Edit `argocd/podinfo-dev.yaml` so its `syncPolicy` reads:

```yaml
  syncPolicy:
    automated:
      prune: false
      selfHeal: false
    syncOptions:
      - CreateNamespace=true
```

You can do it with one command:

```bash
sed -i 's/^  syncPolicy:$/  syncPolicy:\n    automated:\n      prune: false\n      selfHeal: false/' argocd/podinfo-dev.yaml
tail -8 argocd/podinfo-dev.yaml
```

Commit, push and apply the Application (the Application itself isn't managed by Argo CD yet, so you apply it with kubectl):

```bash
git add -A
git commit -m "Automated sync for podinfo-dev, with two ConfigMaps"
git push
kubectl apply -f argocd/podinfo-dev.yaml
argocd app get podinfo-dev --refresh > /dev/null
```

Nobody presses **Sync**, yet within a few seconds the ConfigMaps exist:

```bash
sleep 10
kubectl -n podinfo-dev get configmaps
```

You should see `podinfo-keep` and `podinfo-notes` (and `kube-root-ca.crt`, which Kubernetes adds to every namespace). In the UI the app's **Sync Policy** now shows `Automated`. Without the refresh, Argo CD would have found the commit on its next poll, within about three minutes.

## 3. Drift without self-heal

Change the cluster by hand, as someone might during an incident:

```bash
kubectl -n podinfo-dev scale deployment podinfo --replicas=5
sleep 15
kubectl -n podinfo-dev get deployment podinfo
argocd app get podinfo-dev | grep "Sync Status"
```

The Deployment shows `5/5`, and the app is `OutOfSync`. Automated sync on its own only reacts to **new commits** in Git; it doesn't undo changes made in the cluster. In the UI, **App Diff** shows `replicas: 2` in Git against `5` live.

## 4. Turn on self-heal

```bash
sed -i 's/selfHeal: false/selfHeal: true/' argocd/podinfo-dev.yaml
git commit -am "Turn on self-heal for podinfo-dev"
git push
kubectl apply -f argocd/podinfo-dev.yaml
sleep 15
kubectl -n podinfo-dev get deployment podinfo
```

The Deployment is back to `2/2`: self-heal saw the difference and synced. Try again now that it's on:

```bash
kubectl -n podinfo-dev scale deployment podinfo --replicas=5
sleep 20
kubectl -n podinfo-dev get deployment podinfo
```

Within seconds it is back to 2 replicas. That is drift being undone. The lesson for operations: with self-heal on, a hotfix with kubectl doesn't last; the fix has to go through Git.

## 5. Remove a resource from Git without prune

Delete `podinfo-notes` from the file, keeping only `podinfo-keep`:

```bash
cat > apps/podinfo/base/configmap.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: podinfo-keep
  annotations:
    argocd.argoproj.io/sync-options: Prune=false
data:
  note: "Argo CD never prunes this one."
EOF
git commit -am "Remove the podinfo-notes ConfigMap"
git push
argocd app get podinfo-dev --refresh > /dev/null
sleep 10
kubectl -n podinfo-dev get configmaps
argocd app get podinfo-dev | grep -E "Sync Status|ConfigMap"
```

`podinfo-notes` is still in the cluster. The app is `OutOfSync`, and the resource list shows `podinfo-notes` as `OutOfSync`: Argo CD knows it should go, but with `prune: false` it never deletes anything. In the UI, the ConfigMap has a **requires pruning** marker.

## 6. Turn on prune

```bash
sed -i 's/prune: false/prune: true/' argocd/podinfo-dev.yaml
git commit -am "Turn on prune for podinfo-dev"
git push
kubectl apply -f argocd/podinfo-dev.yaml
sleep 15
kubectl -n podinfo-dev get configmaps
```

`podinfo-notes` is gone, and the app is `Synced`.

## 7. A resource that must never be pruned

Now remove `podinfo-keep` from Git too:

```bash
git rm apps/podinfo/base/configmap.yaml
sed -i '/configmap.yaml/d' apps/podinfo/base/kustomization.yaml
git commit -am "Remove the last ConfigMap from Git"
git push
argocd app get podinfo-dev --refresh > /dev/null
sleep 15
kubectl -n podinfo-dev get configmaps
argocd app get podinfo-dev | grep -E "Sync Status|podinfo-keep"
```

`podinfo-keep` stays. The resource line ends with `ignored (no prune)`, and the app stays `OutOfSync`: Argo CD reports that the resource is no longer in Git but respects the annotation. Use this for things whose loss would hurt, such as a PersistentVolumeClaim with data.

Notice one side effect: because the app never reaches `Synced`, self-heal keeps starting new syncs, at growing intervals because self-heal backs off. You'll see that in the next step. Teams usually remove such resources by hand once they are sure, which is what you do at the end.

## 8. Read what Argo CD did

The app's events record every automatic action:

```bash
kubectl -n argocd get events --field-selector involvedObject.name=podinfo-dev \
  --sort-by=.lastTimestamp | tail -8
```

You'll see pairs of `Initiated automated sync to '<commit>'` and `Partial sync operation to <commit> succeeded` ("partial" because self-heal syncs only the resources that are out of sync). In the UI, the same events are under the app's **Events** tab. The last operation in detail:

```bash
argocd app get podinfo-dev --show-operation | sed -n '/^Operation:/,/^Message:/p'
```

It shows the operation type `Sync`, the revision, the phase and the message.

Finally, delete the protected ConfigMap yourself, now that you've decided it can go:

```bash
kubectl -n podinfo-dev delete configmap podinfo-keep
sleep 10
argocd app get podinfo-dev | grep "Sync Status"
```

The app is `Synced` again, and the stream of syncs stops.

## Check your work

- With automated, prune and selfHeal on, `kubectl scale ... --replicas=5` was reverted to 2 within a minute.
- `podinfo-notes`, removed from Git, was deleted once prune was on.
- `podinfo-keep`, marked `Prune=false`, stayed after you removed it from Git, with `ignored (no prune)` in the app's resource list.
- The app's events showed each automatic sync.

## Clean up

Keep automated sync, prune and self-heal on for `podinfo-dev`; the next labs build on it. Keep the kind cluster and Argo CD. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
