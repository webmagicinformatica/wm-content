# Lab: Declarative applications: an Application manifest in Git, and a broken app on purpose

**Goal.** Move the definition of `podinfo-dev` out of the UI and into Git as an Application manifest. Then make a change in Git and read the diff before you sync, break the app on purpose with an image that doesn't exist, find the cause from Argo CD, and fix it the GitOps way: with a commit.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD from the previous lab. No cloud cost. Time: about 25 minutes.

**Before you start.** In the Codespace terminal:

```bash
cd /workspaces/gitops-lab
git pull
kubectl get nodes
argocd app get podinfo-dev | head -15
```

If the cluster or Argo CD is gone after a restart, run `./scripts/cluster-up.sh` and steps 1, 2 and 4 of the previous lab; this lab recreates `podinfo-dev` from Git anyway. If `argocd` says it can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. Write the Application manifest

Argo CD stores every application as an `Application` resource in the `argocd` namespace. The UI created one for you; now you write the same thing as a file. Create `argocd/podinfo-dev.yaml` (the unquoted `EOF` lets the shell fill in your user name):

```bash
mkdir -p argocd
cat > argocd/podinfo-dev.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo-dev
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/podinfo/base
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo-dev
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
EOF
cat argocd/podinfo-dev.yaml
```

Check that the `repoURL` line shows your own user name. Commit and push:

```bash
git add argocd/podinfo-dev.yaml
git commit -m "Declare podinfo-dev as an Application manifest"
git push
```

## 2. Apply it once

```bash
kubectl apply -f argocd/podinfo-dev.yaml
```

The output is `application.argoproj.io/podinfo-dev configured` (or `unchanged` if it matches exactly). Argo CD now uses this definition: the same name means kubectl updates the existing Application instead of creating a second one, and the running pods are untouched. This is the one manual step for the Application; in section 6 a root application will apply files like this one for you.

Look at the live Application to see what Argo CD stores:

```bash
kubectl -n argocd get application podinfo-dev -o yaml | head -40
```

You'll see your `spec`, followed by a `status` section that Argo CD fills in: the sync status, the health, the revision and the list of resources.

## 3. Change the replicas in Git and read the diff

Set the replica count to 2:

```bash
sed -i 's/replicas: 1/replicas: 2/' apps/podinfo/base/deployment.yaml
git commit -am "Run two podinfo replicas"
git push
```

Argo CD checks Git about every three minutes. Ask it to look now:

```bash
argocd app get podinfo-dev --refresh | grep "Sync Status"
```

It shows `OutOfSync from main` with your new commit's short SHA. Before syncing, read exactly what will change:

```bash
argocd app diff podinfo-dev
```

The diff shows the Deployment with `replicas: 1` (live) against `replicas: 2` (Git). In the UI, the app tile is yellow; click **App Diff** to see the same thing side by side. Reading the diff before every manual sync is a good habit.

Now sync:

```bash
argocd app sync podinfo-dev
kubectl -n podinfo-dev get pods
```

Two podinfo pods are `Running`.

## 4. Break the app on purpose

Change the image to a tag that doesn't exist:

```bash
sed -i 's/podinfo:7.0.0/podinfo:7.0.99/' apps/podinfo/base/deployment.yaml
git commit -am "Use podinfo 7.0.99 (this tag doesn't exist)"
git push
argocd app get podinfo-dev --refresh > /dev/null
argocd app sync podinfo-dev --async
```

`--async` starts the sync and returns without waiting for health. Now watch:

```bash
sleep 20
argocd app get podinfo-dev | grep -E "Sync Status|Health Status"
kubectl -n podinfo-dev get pods
```

- **Sync Status** is `Synced`: the cluster now has what Git says, a Deployment that asks for 7.0.99.
- **Health Status** is `Progressing`: the new pod can't start. If you wait 10 minutes (the Deployment's default progress deadline), it turns `Degraded`.
- `kubectl get pods` shows a new pod in `ErrImagePull` or `ImagePullBackOff`, and the two old pods still `Running`. The rolling update protects users: Kubernetes doesn't remove old pods until new ones are ready.

Synced but not healthy is the key lesson: sync status compares Git with the cluster; health tells you whether it works.

## 5. Find the cause from Argo CD

In the UI, open **podinfo-dev**. In the tree, follow **Deployment > ReplicaSet** (the new one) **> Pod**: the pod has a broken-heart or yellow health icon. Click it:

- **Summary** shows the container state `Waiting` with reason `ImagePullBackOff`.
- **Events** shows `Failed to pull image "ghcr.io/stefanprodan/podinfo:7.0.99": ... not found`.

The same from the CLI:

```bash
kubectl -n podinfo-dev describe pod -l app=podinfo | grep -A3 -E "Failed|Back-off" | head -8
```

## 6. Fix it in Git

Don't edit the Deployment in the cluster. Fix the source:

```bash
sed -i 's/podinfo:7.0.99/podinfo:7.0.0/' apps/podinfo/base/deployment.yaml
git commit -am "Back to podinfo 7.0.0"
git push
argocd app get podinfo-dev --refresh > /dev/null
argocd app sync podinfo-dev
argocd app wait podinfo-dev --health --timeout 120 | grep "Health Status"
```

The broken pod is removed, and the app is `Healthy` again.

## 7. Read the history

```bash
argocd app history podinfo-dev
```

Each line is one sync: an **ID**, the date and the **REVISION** (branch and commit) it used. You should see at least the replica change, the broken tag and the fix, each with a different commit SHA. Match them to your Git log:

```bash
git log --oneline -5
```

In the UI, **History and Rollback** shows the same list. Rolling back from there is possible, but it only works while automated sync is off, and it makes the cluster differ from Git; the GitOps way is the commit you just made.

## Check your work

- `argocd app get podinfo-dev` shows `Repo: https://github.com/<your user>/gitops-lab.git` and `Path: apps/podinfo/base`, the definition from `argocd/podinfo-dev.yaml`.
- `argocd app history podinfo-dev` lists at least three syncs with different revisions.
- The app is `Synced` and `Healthy`, with two pods running image `podinfo:7.0.0`.

## Clean up

Keep `podinfo-dev` and its manifest for the next labs. Keep the kind cluster and Argo CD. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
