# Lab: Three environments with Kustomize overlays and promotion by pull request

**Goal.** Give podinfo three environments (dev, staging and prod) from one base with a Kustomize overlay each, deploy each with its own Application in its own namespace, and promote a new version from dev to staging to prod with one pull request per step. Then roll prod back with `git revert`, the GitOps way.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD, and your GitHub repository's web pages for branch rules and pull requests. Branch rules (rulesets) are free on public repositories. No cloud cost. Time: about 35 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

You should see `podinfo-dev` and `podinfo-chart-staging`. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

The chart-based staging app from lab 4.2 was a demonstration. Remove it, because staging is about to get a proper overlay:

```bash
argocd app delete podinfo-chart-staging --yes
kubectl delete namespace podinfo-chart-staging
git rm argocd/podinfo-chart-staging.yaml
git commit -m "Remove the chart-based staging demo"
git push
```

## 1. The layout

One base, three overlays. Each overlay changes only what differs:

| | dev | staging | prod |
|---|---|---|---|
| Name prefix and namespace | `dev-`, `podinfo-dev` | `staging-`, `podinfo-staging` | `prod-`, `podinfo-prod` |
| Replicas | 1 | 2 | 3 |
| Message and colour | Hello from dev, teal | Hello from staging, purple | Hello from prod, red |
| Sync | automated | automated | **manual** |

All three start on image 7.0.0. Promoting a version means changing one line, `newTag`, in one overlay at a time.

## 2. Write the overlays

This loop writes three files per environment. Read it once: the only differences are the values set at the top of each `case`.

```bash
for env in dev staging prod; do
  case $env in
    dev)     replicas=1; colour="#2b7a78" ;;
    staging) replicas=2; colour="#6a4c93" ;;
    prod)    replicas=3; colour="#c0392b" ;;
  esac
  mkdir -p apps/podinfo/overlays/$env

  cat > apps/podinfo/overlays/$env/kustomization.yaml <<EOF
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
namePrefix: $env-
labels:
  - pairs:
      env: $env
images:
  - name: ghcr.io/stefanprodan/podinfo
    newTag: 7.0.0
patches:
  - path: replicas.yaml
  - path: message.yaml
EOF

  cat > apps/podinfo/overlays/$env/replicas.yaml <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: podinfo
spec:
  replicas: $replicas
EOF

  cat > apps/podinfo/overlays/$env/message.yaml <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: podinfo
spec:
  template:
    spec:
      containers:
        - name: podinfo
          env:
            - name: PODINFO_UI_MESSAGE
              value: "Hello from $env"
            - name: PODINFO_UI_COLOR
              value: "$colour"
EOF
done
```

The dev overlay from lab 4.1 is overwritten, and goes back from 7.1.0 to 7.0.0 so all three start equal. The `message.yaml` patch works because Kustomize merges lists of containers by `name` and lists of environment variables by `name`: it replaces the base's message and adds a colour.

Check one environment:

```bash
kubectl kustomize apps/podinfo/overlays/prod | grep -E "name: prod-|replicas:|image:|value:"
```

You should see `prod-podinfo`, `replicas: 3`, image `7.0.0`, `Hello from prod` and `#c0392b`.

## 3. One Application per environment

`podinfo-dev` already exists with automated sync. Add staging (automated) and prod (manual):

```bash
for env in staging prod; do
  cat > argocd/podinfo-$env.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo-$env
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/podinfo/overlays/$env
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo-$env
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
EOF
done

# staging syncs automatically; prod stays manual
sed -i 's/^  syncPolicy:$/  syncPolicy:\n    automated:\n      prune: true\n      selfHeal: true/' argocd/podinfo-staging.yaml
grep -A4 syncPolicy argocd/podinfo-staging.yaml argocd/podinfo-prod.yaml
```

Staging shows an `automated` block; prod has only `syncOptions`. Commit, push and apply the two new Applications (apply the files by name, not the whole folder):

```bash
git add -A
git commit -m "Three podinfo environments with overlays"
git push
kubectl apply -f argocd/podinfo-staging.yaml -f argocd/podinfo-prod.yaml
argocd app sync podinfo-prod
sleep 30
argocd app list
```

All three apps are `Synced` and `Healthy`: dev and staging synced themselves, and prod synced because you asked. Prod's **SYNCPOLICY** column says `Manual`, the others `Auto-Prune`.

Check what each environment runs:

```bash
for env in dev staging prod; do
  kubectl -n podinfo-$env get deployment $env-podinfo \
    -o jsonpath="{.metadata.name}: {.spec.replicas} replicas, {.spec.template.spec.containers[0].image}{'\n'}"
done
```

Each line shows its replica count and image 7.0.0.

## 4. Require pull requests on main

In production, nobody pushes straight to `main`: every change, and so every deployment, is a reviewed pull request. Set that up on GitHub:

1. In your repository, open **Settings > Rules > Rulesets**.
2. Click **New ruleset > New branch ruleset**.
3. Fill in:
   - **Ruleset Name:** `protect-main`
   - **Enforcement status:** `Active`
   - Under **Target branches**, click **Add target > Include default branch**.
   - Under **Rules**, keep **Restrict deletions** and **Block force pushes** ticked, and tick **Require a pull request before merging**. Leave **Required approvals** at `0`, because you're working alone; a team would set 1 or more.
4. Click **Create**.

Test it from the Codespace:

```bash
git commit --allow-empty -m "Try to push straight to main"
git push
```

The push is rejected with `GH013: Repository rule violations found for refs/heads/main` and `Changes must be made through a pull request`. Undo the local commit:

```bash
git reset --hard origin/main
```

## 5. Promote 7.1.0 to dev

Work on a branch:

```bash
git switch -c promote-dev-7.1.0
sed -i 's/newTag: 7.0.0/newTag: 7.1.0/' apps/podinfo/overlays/dev/kustomization.yaml
git diff
git commit -am "Promote podinfo 7.1.0 to dev"
git push -u origin promote-dev-7.1.0
```

`git diff` shows exactly one changed line. Now open the pull request on GitHub:

1. On your repository's page, a yellow banner says **promote-dev-7.1.0 had recent pushes**. Click **Compare & pull request**.
2. Check that **base** is `main`, read the **Files changed** tab (one line in `overlays/dev`), and click **Create pull request**.
3. Click **Merge pull request > Confirm merge**, then **Delete branch**.

Back in the Codespace, update `main` and watch dev:

```bash
git switch main
git pull
argocd app get podinfo-dev --refresh > /dev/null
sleep 20
kubectl -n podinfo-dev get deployment dev-podinfo -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

Dev runs `ghcr.io/stefanprodan/podinfo:7.1.0`. Staging and prod didn't change: only the dev overlay did.

## 6. Promote to staging, then prod

Same steps, one overlay each:

```bash
git switch -c promote-staging-7.1.0
sed -i 's/newTag: 7.0.0/newTag: 7.1.0/' apps/podinfo/overlays/staging/kustomization.yaml
git commit -am "Promote podinfo 7.1.0 to staging"
git push -u origin promote-staging-7.1.0
```

Open, review and merge the pull request on GitHub as before. Then:

```bash
git switch main
git pull
argocd app get podinfo-staging --refresh > /dev/null
```

Staging updates by itself within a minute. Once you're happy with staging, promote to prod:

```bash
git switch -c promote-prod-7.1.0
sed -i 's/newTag: 7.0.0/newTag: 7.1.0/' apps/podinfo/overlays/prod/kustomization.yaml
git commit -am "Promote podinfo 7.1.0 to prod"
git push -u origin promote-prod-7.1.0
```

Merge that pull request too, then:

```bash
git switch main
git pull
argocd app get podinfo-prod --refresh | grep "Sync Status"
```

Prod is `OutOfSync`: Git has the new version, but prod's sync is manual. That's your release moment. Read the diff, then sync:

```bash
argocd app diff podinfo-prod
argocd app sync podinfo-prod
```

The diff shows only the image line. After the sync, prod runs 7.1.0. On GitHub, **Pull requests > Closed** now lists three merged pull requests, one per environment: your audit trail of who promoted what, and when.

## 7. Roll prod back with a revert

Suppose 7.1.0 misbehaves in prod. Undo the promotion commit, again through a pull request:

```bash
git log --oneline -6
```

Find the merge for `promote-prod-7.1.0` (the most recent `Merge pull request ...` line). Revert it on a branch, using its SHA:

```bash
git switch -c rollback-prod
git revert -m 1 --no-edit <SHA of the prod merge commit>
git diff HEAD~1 --stat
git push -u origin rollback-prod
```

`-m 1` tells Git to undo the merge relative to `main`'s side. (If you merged with **Squash and merge** instead, the line shows your own commit message; revert that SHA without `-m 1`.) The stat shows one file, `apps/podinfo/overlays/prod/kustomization.yaml`. Open and merge the pull request on GitHub (its title starts with `Revert`), then:

```bash
git switch main
git pull
argocd app get podinfo-prod --refresh > /dev/null
argocd app sync podinfo-prod
kubectl -n podinfo-prod get deployment prod-podinfo -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

Prod is back on `7.0.0`, and the rollback is in Git's history like any other change. Dev and staging keep 7.1.0.

## 8. Relax the rule for the rest of the course

Later labs push to `main` directly and let a CI job commit to it, which this rule would block. A real team keeps the rule and lets its CI bot bypass it; working alone, it's simpler to switch it off:

1. Open **Settings > Rules > Rulesets > protect-main**.
2. Set **Enforcement status** to **Disabled** and click **Save changes**.

You can turn it back on at any time.

## Check your work

- `argocd app list` shows `podinfo-dev`, `podinfo-staging` and `podinfo-prod` `Synced` and `Healthy`, with prod on manual sync.
- Each environment has its own replica count (1, 2, 3) and message.
- On GitHub, each promotion was a separate merged pull request changing one overlay.
- Prod runs `podinfo:7.0.0` after the revert, and the revert is a merged pull request.

## Clean up

Keep the three environments for the next labs. Branches were deleted when you merged; delete any left over under **Code > Branches**. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
