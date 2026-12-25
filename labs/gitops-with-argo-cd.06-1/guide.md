# Lab: App of apps: bootstrap the cluster from one root Application

**Goal.** Stop applying Application manifests by hand. Move every Application into a folder `clusters/gitops-lab/`, create one **root** Application that points at that folder, and switch over without restarting a single pod. Then order the children with sync waves, and add and remove a whole application with nothing but a commit.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. No cloud cost. Time: about 30 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
ls argocd/
```

`argocd app list` shows `podinfo-dev`, `podinfo-staging`, `podinfo-prod` and `web-dev`, all `Synced` and `Healthy`, and `argocd/` holds their four manifests. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. The target layout

```text
bootstrap/
  root.yaml                  # applied once with kubectl
clusters/gitops-lab/         # everything this cluster runs
  namespaces.yaml            # wave -1
  podinfo-dev.yaml
  podinfo-staging.yaml
  podinfo-prod.yaml
  web-dev.yaml
platform/namespaces/
  namespaces.yaml            # the Namespace objects
```

The root Application's own resources are Application manifests. Argo CD applies them, and each child Application then deploys its app. To change what the cluster runs, you change a file in `clusters/gitops-lab/`.

## 2. Move the Applications into the cluster folder

```bash
mkdir -p clusters/gitops-lab bootstrap platform/namespaces
git mv argocd/podinfo-dev.yaml argocd/podinfo-staging.yaml argocd/podinfo-prod.yaml argocd/web-dev.yaml clusters/gitops-lab/
ls clusters/gitops-lab
```

The four files are now in `clusters/gitops-lab/`. Nothing in the cluster has changed.

## 3. Give the namespaces an app of their own

So far each app created its namespace with `CreateNamespace=true`. That works, but namespaces often carry labels, quotas or policies, so platform teams manage them as their own app that syncs **first**:

```bash
cat > platform/namespaces/namespaces.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: podinfo-dev
---
apiVersion: v1
kind: Namespace
metadata:
  name: podinfo-staging
---
apiVersion: v1
kind: Namespace
metadata:
  name: podinfo-prod
---
apiVersion: v1
kind: Namespace
metadata:
  name: web-dev
EOF

cat > clusters/gitops-lab/namespaces.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: namespaces
  namespace: argocd
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: platform/namespaces
  destination:
    server: https://kubernetes.default.svc
  syncPolicy:
    automated:
      prune: false
      selfHeal: true
EOF
```

- The annotation `argocd.argoproj.io/sync-wave: "-1"` is read by the **root** app: when it syncs its children, the `namespaces` Application comes before the others (wave 0 by default).
- `prune: false` is deliberate: removing a line from this file should never delete a namespace and everything in it by accident.
- No `destination.namespace` is needed, because Namespaces aren't namespaced.

## 4. Let waves wait for child apps to be healthy

A wave only waits for the previous wave if Argo CD can tell when a resource is healthy. For `Application` resources, it doesn't assess health by default, so the root app would treat a child as done as soon as it exists. Add the documented health check for Applications to `argocd-cm`:

```bash
cat > /tmp/app-health.yaml <<'EOF'
data:
  resource.customizations.health.argoproj.io_Application: |
    hs = {}
    hs.status = "Progressing"
    hs.message = ""
    if obj.status ~= nil then
      if obj.status.health ~= nil then
        hs.status = obj.status.health.status
        if obj.status.health.message ~= nil then
          hs.message = obj.status.health.message
        end
      end
    end
    return hs
EOF
kubectl -n argocd patch configmap argocd-cm --type merge --patch-file /tmp/app-health.yaml
```

The output is `configmap/argocd-cm patched`. This small Lua script reports a child Application's own health as the health of the Application resource. You'll write your own Lua health checks in section 11, and in the capstone this setting moves into Git with the rest of Argo CD's configuration.

## 5. Write the root Application

```bash
cat > bootstrap/root.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: root
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: clusters/gitops-lab
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
EOF

git add -A
git commit -m "App of apps: root application and the cluster folder"
git push
```

The root's destination namespace is `argocd`, because that's where Application resources live.

## 6. Hand the apps over without downtime

The four Applications in the cluster were created with `kubectl apply`. To let the root app own them, you'll delete the Application objects **without** deleting what they deployed. First, note the pods' identities so you can prove nothing restarts:

```bash
for ns in podinfo-dev podinfo-staging podinfo-prod web-dev; do
  kubectl -n $ns get pods -o custom-columns=NAMESPACE:.metadata.namespace,POD:.metadata.name,UID:.metadata.uid --no-headers
done | tee /tmp/pods-before.txt
```

Now delete the four Applications without cascade:

```bash
for app in podinfo-dev podinfo-staging podinfo-prod web-dev; do
  argocd app delete $app --cascade=false --yes
done
argocd app list
kubectl get deployments -A | grep -E "podinfo|web"
```

`argocd app list` is empty (apart from anything you created yourself), but every Deployment is still running. `--cascade=false` removes only the Application object; the resources it deployed keep their tracking annotation, so a new Application with the same name will recognise them.

## 7. Apply the root, once

This is the last Application you'll ever apply by hand on this cluster:

```bash
kubectl apply -f bootstrap/root.yaml
sleep 45
argocd app list
```

Within a minute, `argocd app list` shows `root`, `namespaces`, `podinfo-dev`, `podinfo-staging`, `podinfo-prod` and `web-dev`, all `Synced` and `Healthy`. The children found their resources already in place and matching Git, so there was nothing to change. Prove it:

```bash
for ns in podinfo-dev podinfo-staging podinfo-prod web-dev; do
  kubectl -n $ns get pods -o custom-columns=NAMESPACE:.metadata.namespace,POD:.metadata.name,UID:.metadata.uid --no-headers
done | diff /tmp/pods-before.txt - && echo "No pod was restarted"
```

It prints `No pod was restarted`: same pods, same UIDs.

Look at the result in the UI: the **root** tile's tree shows five Applications as its resources. Click one to jump to that app. The wave -1 annotation made no visible difference here, because the namespaces already existed; it matters on a fresh cluster, where the namespaces must exist before the apps sync into them. You'll see that in the capstone, when you rebuild the cluster from Git.

## 8. Add an application with a commit

The `podinfo-waves` files from lab 3.2 are still in `apps/podinfo-waves/`. Deploy them again, this time only by committing a file to the cluster folder:

```bash
cat > clusters/gitops-lab/podinfo-waves.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo-waves
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/podinfo-waves
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo-waves
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
EOF
git add clusters/gitops-lab/podinfo-waves.yaml
git commit -m "Add podinfo-waves to the cluster"
git push
argocd app get root --refresh > /dev/null
sleep 90
argocd app get podinfo-waves | grep -E "Sync Status|Health Status"
```

No `kubectl apply`: the root app created the `podinfo-waves` Application, which then synced its database, migration and app in waves, as in lab 3.2. It reports `Synced` and `Healthy` (give it another minute if it's still `Progressing`).

Note the `finalizers` entry. `resources-finalizer.argocd.argoproj.io` tells Argo CD: when this Application is deleted, delete its resources first. Without it, deleting the Application would leave the app running, as you saw with `--cascade=false`.

## 9. Remove it with a commit

```bash
git rm clusters/gitops-lab/podinfo-waves.yaml
git commit -m "Remove podinfo-waves from the cluster"
git push
argocd app get root --refresh > /dev/null
sleep 45
argocd app list | grep podinfo-waves
kubectl get namespace podinfo-waves
```

The root app pruned the Application; the finalizer made Argo CD delete its resources, namespace included. Both commands find nothing (`NotFound`). Adding and removing a whole application is now a reviewed change in Git.

Should every child have the finalizer? It's a trade-off: with it, a mistaken file deletion takes the app down; without it, a deleted file leaves orphans running. Many teams put the finalizer on child apps and protect the cluster folder with code review.

## Check your work

- `argocd app list` shows `root` and its children `namespaces`, `podinfo-dev`, `podinfo-staging`, `podinfo-prod` and `web-dev`, all `Synced` and `Healthy`.
- The pod check printed `No pod was restarted`.
- `podinfo-waves` appeared from a commit alone and disappeared, with its namespace, when you removed the file.

## Clean up

Keep the root application; from now on you add things to the cluster through `clusters/gitops-lab/`. The `argocd/` folder is now empty or holds only old files; you can delete it with `git rm -r argocd` and push. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (it keeps your files, but the kind cluster must be recreated with `./scripts/cluster-up.sh` after a restart; after that, reinstall Argo CD, add the health check from step 4, and apply `bootstrap/root.yaml` once to get everything back). Delete the Codespace only after the last lab. Everything here fits in the free monthly Codespaces allowance.
