# Lab: ApplicationSets: one application per environment from the Git directory generator

**Goal.** Replace the three hand-written podinfo Applications with one ApplicationSet that creates an Application for every folder under `apps/podinfo/overlays/`. Hand the running apps over without downtime, add an environment by adding a folder, see what the `create-update` policy does when a folder disappears, and use `templatePatch` so every environment except prod syncs automatically.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster, Argo CD and the root application from the previous lab. No cloud cost. Time: about 30 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
ls clusters/gitops-lab
```

You should see `root`, `namespaces`, `podinfo-dev`, `podinfo-staging`, `podinfo-prod` and `web-dev`, and the cluster folder holds their manifests. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. Why an ApplicationSet

The three podinfo Application files differ only in the environment name and the sync policy. Each new environment means copying a file and editing it, and copies drift apart. An **ApplicationSet** is a template plus a **generator**: the generator produces a list of parameter sets, and the ApplicationSet controller creates one Application per set. The **Git directory generator** produces one set per folder that matches a path pattern, so the folder layout itself becomes the list of environments.

## 2. Hand the three apps over: step one

Generated Applications are owned by their ApplicationSet. To avoid two owners fighting over the same names, remove the hand-written Applications first, keeping what they deployed. These Application files have no resources finalizer, so when the root app prunes them, only the Application objects go:

```bash
git rm clusters/gitops-lab/podinfo-dev.yaml clusters/gitops-lab/podinfo-staging.yaml clusters/gitops-lab/podinfo-prod.yaml
git commit -m "Remove the hand-written podinfo Applications"
git push
argocd app get root --refresh > /dev/null
sleep 20
argocd app list
kubectl get deployments -A | grep podinfo
```

The three podinfo Applications are gone from `argocd app list`, but `dev-podinfo`, `staging-podinfo` and `prod-podinfo` are still running. Never do this with Application files that carry the `resources-finalizer.argocd.argoproj.io` finalizer: that would delete the apps themselves.

## 3. Write the ApplicationSet

```bash
cat > clusters/gitops-lab/podinfo-appset.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: podinfo-envs
  namespace: argocd
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  generators:
    - git:
        repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
        revision: main
        directories:
          - path: apps/podinfo/overlays/*
  template:
    metadata:
      name: 'podinfo-{{ .path.basename }}'
      labels:
        env: '{{ .path.basename }}'
    spec:
      project: default
      source:
        repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
        targetRevision: main
        path: '{{ .path.path }}'
      destination:
        server: https://kubernetes.default.svc
        namespace: 'podinfo-{{ .path.basename }}'
      syncPolicy:
        syncOptions:
          - CreateNamespace=true
  templatePatch: |
    {{- if ne .path.basename "prod" }}
    spec:
      syncPolicy:
        automated:
          prune: true
          selfHeal: true
    {{- end }}
  syncPolicy:
    applicationsSync: create-update
EOF
```

Read it part by part:

- **`goTemplate: true`** turns on Go templates (`{{ .path.basename }}`), with functions such as `ne` (not equal). **`missingkey=error`** makes a misspelt parameter an error instead of an empty string.
- The **generator** lists the folders matching `apps/podinfo/overlays/*` and gives each one parameters: `.path.path` (`apps/podinfo/overlays/dev`) and `.path.basename` (`dev`).
- The **template** is an ordinary Application with placeholders: `podinfo-dev` from the `dev` folder, in namespace `podinfo-dev`, and so on. The same names as before, so the generated apps will adopt the running resources.
- **`templatePatch`** is rendered for each folder and merged into its Application. A plain template can't add a field only sometimes; the patch can: every environment except `prod` gets automated sync with prune and self-heal. Prod stays manual, as before.
- **`applicationsSync: create-update`** lets the controller create and update Applications but never delete them. You'll see why that matters in step 6.

## 4. Hand the three apps over: step two

```bash
git add clusters/gitops-lab/podinfo-appset.yaml
git commit -m "Generate the podinfo environments with an ApplicationSet"
git push
argocd app get root --refresh > /dev/null
sleep 30
argocd app list
```

The root app created the ApplicationSet, and the ApplicationSet created `podinfo-dev`, `podinfo-staging` and `podinfo-prod`: `Synced` and `Healthy`, dev and staging `Auto-Prune`, prod `Manual`. The running pods weren't replaced: the resources already matched Git.

Read the ApplicationSet's status:

```bash
kubectl -n argocd get applicationset podinfo-envs \
  -o jsonpath='{range .status.conditions[*]}{.type}={.status}: {.message}{"\n"}{end}'
kubectl -n argocd get applicationset podinfo-envs -o jsonpath='{.status.resources[*].name}{"\n"}'
```

The conditions include `ErrorOccurred=False` and `ResourcesUpToDate=True: All applications have been generated successfully`, and the resources line lists `podinfo-dev podinfo-prod podinfo-staging`. In the UI, each generated app shows the ApplicationSet as its owner, and the `env` label lets you filter by environment in the **Labels** filter on the left.

## 5. Add an environment by adding a folder

Create a `qa` environment, copied from staging:

```bash
cp -r apps/podinfo/overlays/staging apps/podinfo/overlays/qa
sed -i 's/staging/qa/g' apps/podinfo/overlays/qa/*.yaml
grep -h qa apps/podinfo/overlays/qa/*.yaml
git add apps/podinfo/overlays/qa
git commit -m "Add a qa environment"
git push
```

The `grep` shows `namePrefix: qa-`, `env: qa` and `Hello from qa`. The Git generator checks the repository every three minutes, so wait:

```bash
sleep 180
argocd app list | grep qa
kubectl -n podinfo-qa get deployments
```

If nothing is listed yet, wait a minute and try again. `podinfo-qa` appears, `Auto-Prune` (it isn't prod), and `qa-podinfo` runs two replicas in the new `podinfo-qa` namespace. You changed no Application or ApplicationSet: the folder was enough. (In a real setup, a Git webhook makes this instant instead of waiting for the next poll.)

## 6. Remove the folder and see what the policy allows

```bash
git rm -r apps/podinfo/overlays/qa
git commit -m "Remove the qa environment"
git push
sleep 240
argocd app get podinfo-qa --refresh | grep -E "Sync Status|ComparisonError"
```

If the sync status still says `Synced`, wait another minute and run the last command again: the generator and the repo server both need to see the new commit. Then the generator no longer produces `qa`, but `podinfo-qa` is still in `argocd app list`, and `qa-podinfo` still runs. With the default policy, the controller would have deleted the Application, and a generated Application carries the resources finalizer, so the workloads would have gone too. `create-update` stops that. Imagine the same with production folders and a mistaken rename: this setting turns an outage into a leftover you clean up on purpose.

The leftover app now points at a path that doesn't exist: its sync status is `Unknown`, with a `ComparisonError` condition saying `apps/podinfo/overlays/qa: app path does not exist`. Delete it yourself, deliberately:

```bash
argocd app delete podinfo-qa --yes
sleep 20
kubectl -n podinfo-qa get all
kubectl delete namespace podinfo-qa
```

The cascading delete removed the Deployment and Service (`No resources found`), and you removed the namespace that `CreateNamespace` made.

## 7. Check the templatePatch result

```bash
for env in dev staging prod; do
  printf "%-8s " $env
  kubectl -n argocd get application podinfo-$env -o jsonpath='{.spec.syncPolicy.automated}{"\n"}'
done
```

dev and staging print `{"prune":true,"selfHeal":true}`; prod prints an empty line, because the patch added nothing for it. Prod is the only generated app with manual sync.

## Check your work

- `kubectl -n argocd get applicationset podinfo-envs` exists, and its status lists the generated apps `podinfo-dev`, `podinfo-staging` and `podinfo-prod`.
- The `qa` folder alone created `podinfo-qa`; removing the folder didn't delete the app, because of `applicationsSync: create-update`.
- Prod is the only generated app without automated sync.

## Clean up

If `podinfo-qa` or its namespace is still there, delete them as in step 6, and check that `apps/podinfo/overlays/qa` is gone from Git. Keep the ApplicationSet. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
