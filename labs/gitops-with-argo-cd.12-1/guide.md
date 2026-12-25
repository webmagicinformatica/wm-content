# Lab: Capstone: rebuild the whole platform from Git

**Goal.** Prove that your repository really is the source of truth. You tidy it into a final layout in which the root app manages everything, Argo CD included; write a `bootstrap.sh` that installs Argo CD from Git and applies the root app; back up the one thing Git can't hold, the sealing key; and then delete the whole cluster. On a brand-new cluster, one script brings every application back `Synced` and `Healthy`, and you time it. You finish by promoting a release through dev, staging and prod by pull request on the rebuilt platform.

**Where and cost.** Your `gitops-lab` Codespace and GitHub repository. Everything runs in kind inside the Codespace; no cloud account and no cost. Time: about 60 minutes, including about 10 minutes while the platform rebuilds.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
ls clusters/gitops-lab platform apps
```

If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`. The repository rule from the promotion lab should still be **Disabled**, so you can push to `main` for the tidy-up; you'll still promote by pull request at the end.

## 1. The capstone layout

This is where you're heading. Your files may differ slightly, depending on what you kept from earlier labs; what matters is that every Application is a file in `clusters/gitops-lab/`.

```text
bootstrap/
  bootstrap.sh               # installs Argo CD, applies root.yaml
  root.yaml                  # the root app
clusters/gitops-lab/         # every child of the root app
  argocd.yaml                # wave -3: Argo CD manages itself
  sealed-secrets.yaml        # wave -2
  external-secrets.yaml      # wave -2
  argo-rollouts.yaml         # wave -2
  team-web-project.yaml      # wave -2: the team-web AppProject
  namespaces.yaml            # wave -1
  podinfo-appset.yaml        # wave 0: podinfo-dev, -staging, -prod
  podinfo-dev-secrets.yaml   # the SealedSecret for dev
  web-dev.yaml
  rollouts-demo.yaml
  notify-echo.yaml
platform/
  argocd/                    # Argo CD's install plus your settings
  argo-rollouts/
  namespaces/
apps/
  podinfo/  web/  rollouts-demo/  notify-echo/
docs/
  upgrade-3.6-to-3.7.md
```

**Sync waves** order the root app's children on a fresh cluster. Thanks to the Application health check, each wave waits until the apps in the previous one are healthy: Argo CD first, then the controllers that bring CRDs (Sealed Secrets, ESO, Rollouts) and the project, then the namespaces, then the apps that need all of those.

## 2. Tidy the repository

**Remove what can't be rebuilt from Git.** The `vault-sim` store reads a Secret you created by hand with `kubectl`, so it would fail on a new cluster. Remove the simulator and the ExternalSecret that used it; ESO itself stays installed, ready for a real secret store. Also remove the Backup health check if you kept it (its CRD is gone) and the old `argocd/` folder if it's still there:

```bash
git rm -q clusters/gitops-lab/vault-sim.yaml
git rm -q -r platform/vault-sim
git rm -q apps/podinfo/overlays/staging/orders-db-externalsecret.yaml
sed -i '/orders-db-externalsecret.yaml/d' apps/podinfo/overlays/staging/kustomization.yaml
git rm -q -r --ignore-unmatch argocd platform/argocd/argocd-cm-backup.yaml
kubectl kustomize apps/podinfo/overlays/staging | grep "^kind:"
```

The staging render lists only a Service and a Deployment.

**Set one starting version.** All three environments start from podinfo `7.0.0`, so that you can promote `7.1.0` at the end:

```bash
sed -i 's/newTag: 7.1.0/newTag: 7.0.0/' apps/podinfo/overlays/*/kustomization.yaml
grep newTag apps/podinfo/overlays/*/kustomization.yaml
```

Three lines, all `newTag: 7.0.0`.

**Add the waves.** The controllers go in wave -2. This inserts the annotation after the first `namespace: argocd` line, the one under `metadata`:

```bash
for f in sealed-secrets external-secrets argo-rollouts; do
  sed -i '0,/^  namespace: argocd$/s//  namespace: argocd\n  annotations:\n    argocd.argoproj.io\/sync-wave: "-2"/' clusters/gitops-lab/$f.yaml
done
grep -H -A1 "annotations:" clusters/gitops-lab/*.yaml
```

You see `sync-wave` lines for `sealed-secrets`, `external-secrets`, `argo-rollouts` and `team-web-project` (`"-2"`), and `namespaces` (`"-1"`). If a file shows two `annotations:` keys, merge them by hand in the editor.

## 3. Put Argo CD's own configuration in Git

So far you configured Argo CD with `kubectl patch`: `server.insecure` in the install lab, the Application health check in the app-of-apps lab, users and RBAC, and notifications. The users, RBAC and notifications files are already in `platform/argocd/`. Add the other two, without `metadata.namespace` (Kustomize sets the namespace for everything, and a patch that names one wouldn't match the install manifest):

```bash
cat > platform/argocd/argocd-cmd-params-cm.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-cmd-params-cm
data:
  server.insecure: "true"
EOF

cat > platform/argocd/argocd-cm-app-health.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-cm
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

cat > platform/argocd/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: argocd
resources:
  - https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/manifests/install.yaml
patches:
  - path: argocd-cmd-params-cm.yaml
  - path: argocd-cm-app-health.yaml
  - path: argocd-cm-users.yaml
  - path: argocd-rbac-cm.yaml
  - path: argocd-notifications-cm.yaml
EOF

ls platform/argocd
kubectl kustomize platform/argocd | grep -c "^kind:"
kubectl kustomize platform/argocd | grep -A3 "name: argocd-cmd-params-cm" | head -4
```

- `ls` shows the kustomization and five patch files. If `argocd-cm-users.yaml`, `argocd-rbac-cm.yaml` or `argocd-notifications-cm.yaml` is missing, remove its line from `kustomization.yaml`.
- The render prints about 60 objects: the CRDs, the components, their RBAC and Services, NetworkPolicies and the ConfigMaps with your data merged in.
- This kustomization is now the only place where the Argo CD version is pinned. Upgrading means changing `v3.6.7` here, which your upgrade plan already says.

The **self-managed** Application: Argo CD syncs its own installation from this folder.

```bash
cat > clusters/gitops-lab/argocd.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: argocd
  namespace: argocd
  annotations:
    argocd.argoproj.io/sync-wave: "-3"
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: platform/argocd
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  syncPolicy:
    automated:
      prune: false
      selfHeal: true
    syncOptions:
      - ServerSideApply=true
EOF
```

Three choices protect you from cutting off the branch you're sitting on:

- **No resources finalizer.** Deleting this Application must never delete Argo CD.
- **`prune: false`.** A mistake in the kustomization can't make Argo CD remove one of its own components.
- **`ServerSideApply=true`.** Argo CD applies only the fields in Git and leaves fields set by others alone, such as the password hashes the server writes into `argocd-secret`.

## 4. Write bootstrap.sh

The script is the only manual step on a new cluster. It installs Argo CD from the same folder the `argocd` app manages, so the two never disagree, then hands over to the root app:

```bash
cat > bootstrap/bootstrap.sh <<'EOF'
#!/usr/bin/env bash
# Installs Argo CD from platform/argocd and applies the root app.
# Safe to run again: every step is idempotent.
set -euo pipefail
cd "$(dirname "$0")/.."

kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -n argocd --server-side --force-conflicts -k platform/argocd

for d in argocd-redis argocd-repo-server argocd-server argocd-dex-server \
         argocd-applicationset-controller argocd-notifications-controller; do
  kubectl -n argocd rollout status deployment/$d --timeout=300s
done
kubectl -n argocd rollout status statefulset/argocd-application-controller --timeout=300s

kubectl apply -f bootstrap/root.yaml
echo "Argo CD is installed and the root app is applied."
EOF
chmod +x bootstrap/bootstrap.sh
```

- `kubectl create namespace ... --dry-run=client -o yaml | kubectl apply -f -` creates the namespace if needed and does nothing if it exists.
- `-k platform/argocd` renders the kustomization and applies the result. Server-side apply is needed because some Argo CD CRDs are too large for client-side apply.
- `rollout status` waits until each component is ready, so the root app is only applied once something can sync it.

Commit and push, then let the current cluster take the changes:

```bash
git add -A
git status --short
git commit -m "Capstone layout: Argo CD in Git, waves, bootstrap script"
git push
argocd app get root --refresh > /dev/null
sleep 60
argocd app list
```

`git status` shows your removals, the new files under `platform/argocd/`, `bootstrap/bootstrap.sh`, `clusters/gitops-lab/argocd.yaml` and the edited files. After the push, a new `argocd` app appears. It should become `Synced` and `Healthy` without restarting anything, because what's running already matches Git. Dev and staging go back to 7.0.0 by themselves. Prod is manual; sync it so every app is green before the rebuild:

```bash
argocd app sync podinfo-prod > /dev/null
argocd app list
```

Every application, including `argocd`, is `Synced` and `Healthy`. If `argocd` stays `OutOfSync`, run `argocd app diff argocd` to see why; a difference only in a field set by a controller can be left, since `selfHeal` will apply Git's version anyway.

## 5. Back up what Git doesn't hold

Two backups go outside the repository, in your home folder, readable only by you:

```bash
argocd admin export -n argocd > ~/argocd-export.yaml
kubectl get secret -n sealed-secrets -l sealedsecrets.bitnami.com/sealed-secrets-key -o yaml > ~/sealing-key-backup.yaml
chmod 600 ~/argocd-export.yaml ~/sealing-key-backup.yaml
grep -c "sealedsecrets.bitnami.com/sealed-secrets-key" ~/sealing-key-backup.yaml
```

- The **sealing key** is essential: without it, the SealedSecret in Git can never be decrypted again. `grep` counts at least one key.
- The **export** is a safety net. You won't import it: the point of this lab is to rebuild from Git alone. Things that live only in Argo CD's state won't come back without it: alice's and bob's passwords and the `team-web` CI token. You'll set new ones if you need them.

## 6. Delete the cluster

```bash
kind delete cluster --name gitops-lab
kind get clusters
```

`Deleting cluster "gitops-lab" ...`, and then no clusters are listed. Everything that ran is gone: Argo CD, the controllers, every pod and every Secret.

## 7. Rebuild and time it

Start the clock, create the cluster and restore the key **before** Sealed Secrets starts, so the controller finds it instead of generating a new one:

```bash
START=$(date +%s)
./scripts/cluster-up.sh
kubectl create namespace sealed-secrets
kubectl apply -f ~/sealing-key-backup.yaml
./bootstrap/bootstrap.sh
```

The cluster comes up, the key Secret is created, and the script installs Argo CD, waits for each component (`successfully rolled out`) and ends with `Argo CD is installed and the root app is applied.`

Log in with the new initial password and connect the CLI:

```bash
kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &
sleep 3
argocd login localhost:8080 --plaintext --username admin \
  --password "$(argocd admin initial-password -n argocd | head -1)"
argocd app list
```

You see `'admin:login' logged in successfully`, and the root app with its first children. Open the UI too (**Ports** tab, port 8080, **Open in Browser**) and watch the waves: `argocd` first, then the controllers and the project, then `namespaces`, then the apps.

Production is manual, by design, so it waits for you even on a rebuild. When it appears, sync it:

```bash
until argocd app get podinfo-prod > /dev/null 2>&1; do sleep 10; done
argocd app sync podinfo-prod > /dev/null
```

Now wait until every Application is `Synced` and `Healthy`, and stop the clock:

```bash
while kubectl -n argocd get applications --no-headers \
  -o custom-columns='S:.status.sync.status,H:.status.health.status' | grep -qv '^Synced *Healthy$'; do
  sleep 10
done
ELAPSED=$(( $(date +%s) - START ))
echo "Rebuilt in $((ELAPSED / 60)) min $((ELAPSED % 60)) s"
argocd app list
```

The loop checks every 10 seconds whether any app is not yet `Synced Healthy`. When it ends, you see your time, typically 5 to 10 minutes in a Codespace, most of it pulling images, and every app in the list is `Synced` and `Healthy`. Write the time down: it is your platform's **recovery time** for a lost cluster. If the loop runs for more than 15 minutes, open another terminal and run `argocd app list` to find the app that is stuck, then use the troubleshooting toolkit.

## 8. Check the secrets and the rest

```bash
kubectl -n podinfo-dev get sealedsecret,secret podinfo-api-key
kubectl -n podinfo-dev exec deploy/dev-podinfo -- printenv API_KEY
kubectl -n argocd get configmap argocd-cm -o jsonpath='{.data.accounts\.alice}{"\n"}'
argocd proj get team-web | head -3
```

- The SealedSecret from Git was decrypted with the restored key: the Secret `podinfo-api-key` exists, and the pod prints `lab-only-not-a-real-key`.
- `login` shows alice's account came back from Git, though without a password. The `team-web` project is back too. Set new passwords with `argocd account update-password --account alice ...` if you want to use them again.

The new admin password is the initial one. Set your own and remove the initial secret, as in the install lab:

```bash
argocd account update-password
kubectl -n argocd delete secret argocd-initial-admin-secret
```

## 9. Promote 7.1.0 through dev, staging and prod by pull request

Turn the repository rule back on, so this release goes through pull requests only: **Settings > Rules > Rulesets > protect-main**, set **Enforcement status** to **Active** and click **Save changes**.

Dev first:

```bash
git switch -c promote-dev-7.1.0
sed -i 's/newTag: 7.0.0/newTag: 7.1.0/' apps/podinfo/overlays/dev/kustomization.yaml
git commit -am "Promote podinfo 7.1.0 to dev"
git push -u origin promote-dev-7.1.0
```

On GitHub, click **Compare & pull request** in the banner, check the **Files changed** tab (one line in `overlays/dev`), click **Create pull request**, then **Merge pull request > Confirm merge** and **Delete branch**. Back in the Codespace:

```bash
git switch main
git pull
argocd app get podinfo-dev --refresh > /dev/null
sleep 20
kubectl -n podinfo-dev get deployment dev-podinfo -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

Dev runs `ghcr.io/stefanprodan/podinfo:7.1.0`. Repeat for staging:

```bash
git switch -c promote-staging-7.1.0
sed -i 's/newTag: 7.0.0/newTag: 7.1.0/' apps/podinfo/overlays/staging/kustomization.yaml
git commit -am "Promote podinfo 7.1.0 to staging"
git push -u origin promote-staging-7.1.0
```

Open and merge the pull request, then:

```bash
git switch main
git pull
argocd app get podinfo-staging --refresh > /dev/null
sleep 20
kubectl -n podinfo-staging get deployment staging-podinfo -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

And prod, which also needs your sync:

```bash
git switch -c promote-prod-7.1.0
sed -i 's/newTag: 7.0.0/newTag: 7.1.0/' apps/podinfo/overlays/prod/kustomization.yaml
git commit -am "Promote podinfo 7.1.0 to prod"
git push -u origin promote-prod-7.1.0
```

Open and merge the pull request, then:

```bash
git switch main
git pull
argocd app get podinfo-prod --refresh > /dev/null
argocd app diff podinfo-prod
argocd app sync podinfo-prod > /dev/null
for env in dev staging prod; do
  kubectl -n podinfo-$env get deployment $env-podinfo -o jsonpath="{.metadata.name}: {.spec.template.spec.containers[0].image}{'\n'}"
done
argocd app list
```

The diff shows only the image line. All three Deployments run `7.1.0`, and every app is `Synced` and `Healthy`. On GitHub, **Pull requests > Closed** lists the three promotions.

## Check your work

- After deleting the cluster, `bootstrap.sh` plus the restored sealing key brought every application back `Synced` and `Healthy`, with no `kubectl apply` of any app and no import. You have the rebuild time.
- `podinfo-api-key` was decrypted on the new cluster, and the dev pod prints its value.
- Three merged pull requests promoted `7.1.0` to dev, staging and prod, and all three Deployments run it.

## Clean up

This is the last lab. Delete the cluster and the backups, which hold the sealing key and Argo CD's secrets:

```bash
kind delete cluster --name gitops-lab
rm ~/sealing-key-backup.yaml ~/argocd-export.yaml
```

Then delete the Codespace: on github.com/codespaces, open the **⋯** menu next to it and choose **Delete**. Your `gitops-lab` repository stays on GitHub, with the whole platform in it: you can rebuild it anywhere with a new cluster, a new sealing key (and resealed secrets) and `./bootstrap/bootstrap.sh`. If the repository ruleset is in the way of later experiments, disable it again under **Settings > Rules > Rulesets**. Everything here fits in the free monthly Codespaces allowance.
