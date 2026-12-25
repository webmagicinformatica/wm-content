# Lab: Back up Argo CD, delete it and restore it

**Goal.** Practise the recovery you hope never to need. You export Argo CD's own state with `argocd admin export`, delete the whole `argocd` namespace while your apps keep running, reinstall the same version, and import the backup. The applications come back `Synced` without a single workload pod restarting. Then you write a short plan for the next upgrade, from 3.6 to 3.7.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. No cloud account and no cost. Time: about 30 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

Every app should be `Synced` and `Healthy` (`podinfo-prod` uses manual sync; if it is `OutOfSync`, run `argocd app sync podinfo-prod`). If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`. You need your **admin password**: after the restore, it's the one you use today.

## 1. Export Argo CD and look inside

```bash
argocd admin export -n argocd > ~/backup.yaml
chmod 600 ~/backup.yaml
grep -E "^kind:" ~/backup.yaml | sort | uniq -c
grep -E "^  name:" ~/backup.yaml
```

`argocd admin export` reads Argo CD's objects straight from the Kubernetes API (it uses your kubeconfig, not the Argo CD server) and prints them as one YAML stream. The first command counts objects by kind, the second lists their names:

| Kind | What's in it |
|---|---|
| `ConfigMap` (4) | `argocd-cm` (your users, health checks and settings), `argocd-rbac-cm` (your policy), `argocd-ssh-known-hosts-cm`, `argocd-tls-certs-cm` |
| `Secret` | `argocd-secret`: password hashes for admin, alice and bob, and the key that signs login tokens; plus any repository or cluster credentials |
| `AppProject` | `default` and `team-web`, with their roles |
| `Application` | every app, including `root` |
| `ApplicationSet` | `podinfo-envs` |

The file is saved in your home folder, outside the repository, with permissions only you can read, because it contains secrets. Treat it like the sealing key: in real life it goes to encrypted storage, not Git.

What is **not** in it matters as much:

- `argocd-cmd-params-cm` (your `server.insecure` setting) and `argocd-notifications-cm` (the echo webhook and triggers). You'll restore both from your own commands and files.
- Workloads, Sealed Secrets keys and anything outside the `argocd` namespace. Those don't depend on Argo CD at all.
- Argo CD's Redis cache, which it rebuilds by itself.
- The Argo CD Image Updater controller, if you left it installed after the Image Updater lab. It runs in the `argocd` namespace and was installed with `kubectl apply`, not from Git, so deleting the namespace removes it. Nothing uses it any more; if you need it later, run the same install command again.

## 2. Make sure nothing will cascade

Deleting the `argocd` namespace deletes every Application object in it. Normally that leaves the apps' workloads alone. The exception is an Application with the finalizer `resources-finalizer.argocd.argoproj.io`: if Argo CD's controller is still running when such an app is deleted, it deletes everything the app deployed, and if the controller is already gone, the namespace hangs in `Terminating`. Check every app:

```bash
kubectl -n argocd get applications -o custom-columns=NAME:.metadata.name,FINALIZERS:.metadata.finalizers
```

Your three podinfo apps show `[resources-finalizer.argocd.argoproj.io]`. An ApplicationSet adds that finalizer to every Application it generates, unless told otherwise. Deleting the namespace also deletes the `podinfo-envs` ApplicationSet, and its generated apps with it, so as things stand Argo CD would delete podinfo in dev, staging and prod on its way out.

Tell the ApplicationSet to keep resources when an app is deleted. In `clusters/gitops-lab/podinfo-appset.yaml`, add one line under `spec.syncPolicy`:

```yaml
  syncPolicy:
    applicationsSync: create-update
    preserveResourcesOnDeletion: true
```

Commit, push and wait for the ApplicationSet to update its apps:

```bash
git add clusters/gitops-lab/podinfo-appset.yaml
git commit -m "Keep podinfo running if its Applications are deleted"
git push
argocd app get root --refresh > /dev/null
sleep 30
kubectl -n argocd get applications -o custom-columns=NAME:.metadata.name,FINALIZERS:.metadata.finalizers
```

Every row must now show `<none>`. If a podinfo app still shows the finalizer, wait a minute and run the last command again. If any other app shows it (for example one you added yourself), remove the finalizer from its file in Git and push, then remove it from the live object:

```bash
kubectl -n argocd patch application <name> --type json -p '[{"op":"remove","path":"/metadata/finalizers"}]'
```

Don't go on to the next step until every row shows `<none>`.

Now record the workload pods, so you can prove later that none restarted:

```bash
kubectl get pods -A --no-headers \
  -o custom-columns=NAMESPACE:.metadata.namespace,NAME:.metadata.name,STARTED:.status.startTime,RESTARTS:.status.containerStatuses[0].restartCount \
  | grep -v -E "^(argocd|kube-system|local-path-storage) " | sort > /tmp/pods-before.txt
wc -l /tmp/pods-before.txt
head -5 /tmp/pods-before.txt
```

You get one line per pod (podinfo in three namespaces, web, rollouts-demo, the echo server, the Sealed Secrets, ESO and Rollouts controllers) with its start time and restart count.

## 3. Delete the argocd namespace

```bash
kubectl delete namespace argocd
```

The command waits until the namespace is gone, usually within a minute. Your port-forward stops working, and the UI is gone. Now look at the apps' workloads:

```bash
kubectl get crd applications.argoproj.io
kubectl -n podinfo-dev get deployment,pods
kubectl -n rollouts-demo get rollout
curl -s --max-time 5 localhost:8080 > /dev/null || echo "Argo CD is gone"
```

- The CRDs are still there: they are cluster-scoped, so deleting a namespace doesn't touch them.
- `dev-podinfo` is still running, as is everything else. Argo CD is not in the data path: if it disappears, nothing it deployed stops. Only *changes* stop flowing from Git.

## 4. Reinstall the same version

Install exactly as in the install lab, with the same pinned version:

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/manifests/install.yaml
kubectl -n argocd patch configmap argocd-cmd-params-cm --type merge \
  -p '{"data":{"server.insecure":"true"}}'
```

The CRDs report `serverside-applied` without changes; the namespaced objects are created again. Restoring the same version matters: a backup is only guaranteed to import into the version that exported it.

## 5. Import the backup

```bash
argocd admin import -n argocd - < ~/backup.yaml
```

The output has one line per object, such as `/ConfigMap argocd-cm in namespace argocd updated`, `argoproj.io/AppProject team-web in namespace argocd created` and `argoproj.io/Application podinfo-dev in namespace argocd created`, and ends with `Import process completed successfully`. The `-` means "read from standard input". Import compares each object with the live one and creates or updates it; Applications and projects are recreated exactly as exported.

Restore the two things the export didn't contain, then restart the API server so it picks up `server.insecure` and the restored signing key:

```bash
kubectl -n argocd patch configmap argocd-notifications-cm --type merge \
  --patch-file platform/argocd/argocd-notifications-cm.yaml
kubectl -n argocd delete secret argocd-initial-admin-secret --ignore-not-found
kubectl -n argocd rollout restart deployment argocd-server
kubectl -n argocd wait --for=condition=Ready pods --all --timeout=300s
```

The fresh install generated a new initial admin password, but the import replaced `argocd-secret` with your backup, so that password no longer works; deleting the leftover secret avoids confusion.

Reconnect and log in with your **existing** admin password:

```bash
kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &
sleep 3
argocd login localhost:8080 --plaintext --username admin
argocd app list
```

At first some apps show `Unknown` while the controller rebuilds its view of the cluster. Within a minute or two every app is `Synced` and `Healthy`. Because the live objects already match Git exactly, the controller has nothing to apply: it only adds its view, it doesn't redeploy.

## 6. Prove nothing restarted

```bash
kubectl get pods -A --no-headers \
  -o custom-columns=NAMESPACE:.metadata.namespace,NAME:.metadata.name,STARTED:.status.startTime,RESTARTS:.status.containerStatuses[0].restartCount \
  | grep -v -E "^(argocd|kube-system|local-path-storage) " | sort > /tmp/pods-after.txt
diff /tmp/pods-before.txt /tmp/pods-after.txt && echo "No workload pod changed"
```

`diff` prints nothing and you see `No workload pod changed`: the same pod names, the same start times, the same restart counts. Check a few other things the import restored:

```bash
argocd proj get team-web | head -4
argocd account list
argocd admin notifications trigger get -n argocd
```

`team-web` is back with its destinations, `alice` and `bob` are listed, and the three notification triggers are configured. alice's and bob's passwords work again too, because their hashes were in `argocd-secret`.

## 7. Write an upgrade plan from 3.6 to 3.7

Argo CD publishes an upgrade page for every minor version, listing the breaking changes and what to check. The page for this upgrade is [v3.6 to v3.7](https://argo-cd.readthedocs.io/en/release-3.7/operator-manual/upgrading/3.6-3.7/) in the documentation for the 3.7 release. If 3.7.0 isn't generally available yet when you read it, the page can still change, so read it again before you upgrade.

Read the page, then write your plan as a file in the repository:

```bash
mkdir -p docs
cat > docs/upgrade-3.6-to-3.7.md <<'EOF'
# Upgrade plan: Argo CD 3.6.7 to 3.7.x (gitops-lab)

## When
- Only after 3.7.0 is generally available, and after re-reading the official
  "v3.6 to v3.7" upgrading page for the final release.
- One minor version at a time: we are on 3.6, so 3.7 is the next step.

## Notes on the 3.6 to 3.7 page, checked against this lab
- Kustomize patches that set cluster cache environment variables: we don't patch
  the controller's environment. No action.
- `HEAD` no longer resolves to a branch named `HEAD`: our apps track `main`. No action.
- GPG source integrity in `strict` mode needs a full clone: we don't use it. No action.
- Webhooks without a webhook secret are rejected: we rely on polling, not Git webhooks.
  No action; if we add webhooks, set a secret.
- Bundled notification templates move from `teams` to `teams-workflows`: we wrote
  our own webhook templates. No action.
- New features to look at later: Helm chart provenance verification for projects;
  only enable it once every component runs 3.7.

## Steps
1. `argocd admin export -n argocd > ~/backup.yaml` and back up the sealing key.
2. Read the release notes of the exact 3.7.x patch version.
3. Change the pinned version in one place (the install URL; from the capstone on,
   `platform/argocd/kustomization.yaml`) and in `scripts/install-tools.sh` for the CLI.
4. Apply, wait for all Argo CD pods to be ready, check `argocd version`.
5. Check: every app Synced and Healthy, a test sync works, notifications still arrive.

## Rollback
- Re-apply the 3.6.7 manifest, then `argocd admin import -n argocd - < ~/backup.yaml`.
EOF
git add docs/upgrade-3.6-to-3.7.md
git commit -m "Upgrade plan for Argo CD 3.6 to 3.7"
git push
```

Adjust the notes to what you actually find on the page when you read it: the point is to go through each item and decide whether it affects your setup.

## Check your work

- After the reinstall and import, `argocd app list` shows every application `Synced` and `Healthy`.
- `diff /tmp/pods-before.txt /tmp/pods-after.txt` printed nothing: no workload pod was replaced or restarted.
- `docs/upgrade-3.6-to-3.7.md` lists the 3.6 to 3.7 notes you checked, the steps and a rollback.

## Clean up

Delete the backup, because it holds password hashes and Argo CD's signing key, and the pod lists:

```bash
rm ~/backup.yaml /tmp/pods-before.txt /tmp/pods-after.txt
```

Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
