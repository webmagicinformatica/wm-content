# Lab: Helm and Kustomize with Argo CD: a chart, values and an overlay

**Goal.** Deploy podinfo from its public Helm chart with values written in the Application, see what a CLI parameter override does and why it should go back into Git, then create a Kustomize overlay for the dev environment and point `podinfo-dev` at it. Finally render both locally and compare them with what Argo CD shows.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. The chart comes from a public chart repository; no cloud cost. Time: about 30 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app get podinfo-dev | grep -E "Sync Status|Health Status"
```

`podinfo-dev` should be `Synced` and `Healthy`, with automated sync, prune and self-heal on from lab 3. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. Look at the chart first

Before deploying a chart, look at its default values:

```bash
helm show values podinfo --repo https://stefanprodan.github.io/podinfo --version 7.1.0 | head -40
```

You'll see `replicaCount: 1`, an `image` block, and a `ui` block with `color`, `message` and `logo`. These are the keys you can set.

## 2. Create a Helm application with values in the Application

```bash
cat > argocd/podinfo-helm.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo-helm
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://stefanprodan.github.io/podinfo
    chart: podinfo
    targetRevision: 7.1.0
    helm:
      releaseName: podinfo
      valuesObject:
        replicaCount: 2
        ui:
          message: "Deployed from the Helm chart"
          color: "#2b7a78"
        resources:
          requests:
            cpu: 10m
            memory: 32Mi
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo-helm
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
EOF
```

What's different from a Git source:

- `repoURL` is a **Helm chart repository**, and `chart` names the chart; there is no `path`.
- `targetRevision` is the **chart version**, pinned to 7.1.0, so nothing changes until you change this line.
- `helm.valuesObject` holds the values as YAML inside the Application. (`helm.valueFiles` would read files from the source instead; lab 4.2 shows how to keep them in your own repository.)

Commit, apply and sync:

```bash
git add argocd/podinfo-helm.yaml
git commit -m "Add podinfo-helm from the podinfo chart"
git push
kubectl apply -f argocd/podinfo-helm.yaml
argocd app sync podinfo-helm --timeout 180
```

The sync creates a Service and a Deployment and ends with `Phase: Succeeded`. Argo CD runs `helm template` and applies the output itself: there is no Helm release, so `helm list -A` shows nothing. In the UI, the **podinfo-helm** tile shows a Helm icon, and **Details > Parameters** lists every value with the ones you set.

Check the result:

```bash
kubectl -n podinfo-helm get deployment podinfo
```

It shows `2/2` ready.

## 3. Override a value from the CLI

```bash
argocd app set podinfo-helm -p replicaCount=3
argocd app get podinfo-helm --show-params | tail -3
```

The last lines show a parameter table with `replicaCount  3`. The app is now `OutOfSync`. Sync it and look:

```bash
argocd app sync podinfo-helm
kubectl -n podinfo-helm get deployment podinfo
```

Three replicas. It worked, but look at where that value lives:

```bash
kubectl -n argocd get application podinfo-helm -o jsonpath='{.spec.source.helm.parameters}{"\n"}'
git diff --stat
```

The override is stored in the Application object in the cluster (`[{"name":"replicaCount","value":"3"}]`), and `git diff` shows nothing. Nobody reading Git would know about it, and recreating the Application from Git would quietly drop it. Overrides are fine for a quick test; the lasting change belongs in Git.

## 4. Move the value back into Git

Put the value in the manifest, and remove the override:

```bash
sed -i 's/replicaCount: 2/replicaCount: 3/' argocd/podinfo-helm.yaml
git commit -am "podinfo-helm: three replicas"
git push
argocd app unset podinfo-helm -p replicaCount
kubectl apply -f argocd/podinfo-helm.yaml
kubectl -n argocd get application podinfo-helm -o jsonpath='{.spec.source.helm}{"\n"}'
```

The last command shows only `releaseName` and `valuesObject` (with `replicaCount: 3`), with no `parameters` left. `kubectl apply` alone wouldn't have removed the override, because kubectl only removes fields it set itself; that's why you ran `argocd app unset`. The app is `Synced` with three replicas, now because Git says so.

## 5. Create a Kustomize overlay for dev

An **overlay** reuses the base and changes only what differs for one environment. Create one for dev:

```bash
mkdir -p apps/podinfo/overlays/dev

cat > apps/podinfo/overlays/dev/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
namePrefix: dev-
labels:
  - pairs:
      env: dev
images:
  - name: ghcr.io/stefanprodan/podinfo
    newTag: 7.1.0
patches:
  - path: replicas.yaml
EOF

cat > apps/podinfo/overlays/dev/replicas.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: podinfo
spec:
  replicas: 1
EOF
```

- `namePrefix: dev-` renames every resource (`dev-podinfo`).
- `labels` adds `env: dev` to every resource.
- `images` changes the image tag without touching the base: dev runs 7.1.0, the base still says 7.0.0.
- The patch sets dev to one replica; the patch matches the base's name (`podinfo`), before the prefix is added.

Render it:

```bash
kubectl kustomize apps/podinfo/overlays/dev | grep -E "name: dev-|image:|replicas:|env: dev"
```

You should see `name: dev-podinfo` (for the Service and the Deployment), `env: dev`, `replicas: 1` and `image: ghcr.io/stefanprodan/podinfo:7.1.0`.

## 6. Point podinfo-dev at the overlay

```bash
sed -i 's#path: apps/podinfo/base#path: apps/podinfo/overlays/dev#' argocd/podinfo-dev.yaml
grep "path:" argocd/podinfo-dev.yaml
git add -A
git commit -m "podinfo-dev uses the dev overlay"
git push
kubectl apply -f argocd/podinfo-dev.yaml
sleep 30
kubectl -n podinfo-dev get deployments,services
```

Because the names changed, Argo CD creates `dev-podinfo` and, with prune on, deletes the old `podinfo` Deployment and Service. You end with only `deployment.apps/dev-podinfo` and `service/dev-podinfo`. A rename is a delete and a create; in production you'd plan it so traffic isn't interrupted.

## 7. Compare local renders with Argo CD

Argo CD renders the same way you can locally. Compare the Helm app:

```bash
helm template podinfo podinfo --repo https://stefanprodan.github.io/podinfo --version 7.1.0 \
  --namespace podinfo-helm --set replicaCount=3 \
  --set ui.message="Deployed from the Helm chart" --set ui.color="#2b7a78" \
  | grep -E "^kind:|replicas:|PODINFO_UI_MESSAGE" -A1 | head -20
argocd app manifests podinfo-helm | grep -E "^kind:|replicas:|PODINFO_UI_MESSAGE" -A1 | head -20
```

Both show a Service and a Deployment with `replicas: 3` and the same message. The local render also prints test `Pod` resources: they carry the `helm.sh/hook: test` annotation, and Argo CD skips Helm test hooks, so they're not in its manifests.

Compare the Kustomize app:

```bash
kubectl kustomize apps/podinfo/overlays/dev | grep -E "image:|replicas:"
argocd app manifests podinfo-dev | grep -E "image:|replicas:"
```

Both give `replicas: 1` and the 7.1.0 image. In the UI, the same rendered YAML is under each resource's **Desired Manifest** tab. When an app does something unexpected, rendering locally with the same tool versions is the quickest way to see why.

## Check your work

- `podinfo-helm` is `Synced` and `Healthy` with three replicas, and its spec has `valuesObject` and no `parameters`.
- `podinfo-dev` uses path `apps/podinfo/overlays/dev`, runs `dev-podinfo` with one replica and image 7.1.0, and the old `podinfo` resources are gone.
- The local `helm template` and `kubectl kustomize` output matched `argocd app manifests` for replicas, image and message.

## Clean up

Delete the Helm application with cascade, its namespace and its manifest; keep `podinfo-dev`:

```bash
argocd app delete podinfo-helm --yes
kubectl delete namespace podinfo-helm
git rm argocd/podinfo-helm.yaml
git commit -m "Remove podinfo-helm"
git push
```

Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
