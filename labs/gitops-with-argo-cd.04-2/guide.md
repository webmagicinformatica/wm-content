# Lab: Multiple sources: a public chart with values from your repository

**Goal.** Deploy the podinfo Helm chart straight from its OCI registry while keeping its values file in your own Git repository, using an Application with two sources. Then change a value in Git and watch Argo CD deploy it, and see how the UI, the CLI and the history show each source.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD 3.6, which pulls OCI sources natively (since 3.1). The chart is public on GitHub Container Registry; no cloud cost. Time: about 20 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

Why two sources? A chart you don't own lives in someone else's registry, but your values are yours and should be reviewed in your repository. In lab 4.1 the values sat inside the Application; here they're a normal file in Git, which is easier to diff, review and share between environments.

## 1. Write the values file

```bash
mkdir -p values
cat > values/podinfo-staging.yaml <<'EOF'
replicaCount: 2
ui:
  message: "Staging, values from Git"
  color: "#6a4c93"
resources:
  requests:
    cpu: 10m
    memory: 32Mi
EOF
git add values/podinfo-staging.yaml
git commit -m "Add staging values for the podinfo chart"
git push
```

## 2. Write the multi-source Application

```bash
cat > argocd/podinfo-chart-staging.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo-chart-staging
  namespace: argocd
spec:
  project: default
  sources:
    - repoURL: oci://ghcr.io/stefanprodan/charts/podinfo
      targetRevision: 7.1.0
      path: .
      helm:
        releaseName: podinfo
        valueFiles:
          - \$values/values/podinfo-staging.yaml
    - repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
      targetRevision: main
      ref: values
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo-chart-staging
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
EOF
cat argocd/podinfo-chart-staging.yaml
```

Check that the file shows `$values/values/podinfo-staging.yaml` (the backslash in the command stops the shell from treating `$values` as a variable) and your own user name in the second `repoURL`.

How it fits together:

- `sources` (plural) replaces `source`. Each entry is a full source.
- **Source one** is the chart as an OCI artifact: `oci://` plus the registry path, with the chart version as `targetRevision`. `path: .` means the root of the artifact.
- **Source two** is your repository with `ref: values`. A source with a `ref` isn't deployed itself; it only gives the other sources a name to read files from.
- `$values/values/podinfo-staging.yaml` means "the file `values/podinfo-staging.yaml` in the source named `values`".

## 3. Apply and let it sync

```bash
git add argocd/podinfo-chart-staging.yaml
git commit -m "Add podinfo-chart-staging with two sources"
git push
kubectl apply -f argocd/podinfo-chart-staging.yaml
sleep 30
argocd app get podinfo-chart-staging | head -20
```

The output lists **Sources** with two entries: the OCI repository with `Target: 7.1.0`, `Path: .` and `Helm Values: $values/values/podinfo-staging.yaml`, and your repository with `Ref: values`. **Sync Status** is `Synced` and **Health Status** `Healthy` (if it still says `Progressing`, wait a few seconds and run it again).

Check that the pods use your values:

```bash
kubectl -n podinfo-chart-staging get deployment podinfo
kubectl -n podinfo-chart-staging get deployment podinfo \
  -o jsonpath='{range .spec.template.spec.containers[0].env[*]}{.name}={.value}{"\n"}{end}'
```

Two replicas, `PODINFO_UI_MESSAGE=Staging, values from Git` and `PODINFO_UI_COLOR=#6a4c93`.

## 4. Change a value in Git

```bash
sed -i 's/replicaCount: 2/replicaCount: 3/' values/podinfo-staging.yaml
git commit -am "Staging: three podinfo replicas"
git push
argocd app get podinfo-chart-staging --refresh | grep "Sync Status"
```

The app shows `OutOfSync`: a commit in the **values** source changes the rendered chart, even though the chart itself didn't change. Automated sync picks it up within seconds:

```bash
sleep 15
kubectl -n podinfo-chart-staging get deployment podinfo
```

It shows `3/3`.

## 5. See each source in the CLI and the UI

The rendered manifests combine both sources:

```bash
argocd app manifests podinfo-chart-staging | grep -E "replicas:|image:"
```

You see `replicas: 3` and `image: ghcr.io/stefanprodan/podinfo:7.1.0`.

The history records a revision **per source**:

```bash
argocd app history podinfo-chart-staging
```

There are two tables: one for `oci://ghcr.io/stefanprodan/charts/podinfo` with `7.1.0` on every line, and one for your repository with a different commit on each line. That's how you can tell which part changed in each sync.

In the UI, open **podinfo-chart-staging** and click **Details**. The summary lists both sources, each with its repository and revision; the chart source also has its Helm values and parameters, while the `ref` source only shows its repository, revision and ref name. **History and Rollback** shows both revisions for every sync. With Git as the source of truth, you'd undo a bad values change with a revert commit, not a rollback in the UI.

## Check your work

- `argocd app get podinfo-chart-staging` shows two sources and `Synced` and `Healthy`.
- The pods carry `PODINFO_UI_MESSAGE=Staging, values from Git` from your values file.
- After your commit, the Deployment went to 3 replicas without a manual sync, and `argocd app history` shows a new commit for your repository's source.

## Clean up

Keep `podinfo-chart-staging` for now; you'll remove it when you build the environment layout in the next section. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
