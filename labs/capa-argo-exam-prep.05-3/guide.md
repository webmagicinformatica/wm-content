# Lab: Fence in a team with an AppProject and Argo CD RBAC

**Goal:** give a team called team-a its own corner of Argo CD: an AppProject that allows only your fork of the example apps and only the `team-a` namespace, and a local user `alice` whose RBAC role can view and sync team-a's applications but not delete them or touch anything else. Then try to break each fence and read the refusals.

**Where and cost:** your own computer, on the `argo-lab` kind cluster with Argo CD and the `argocd` CLI from the earlier labs. Free. About 25 minutes.

**Before you start:**

- Argo CD runs in the `argo-lab` cluster, the port-forward from the lab "Install Argo CD and log in with the UI and the CLI" is running in a second terminal (`kubectl port-forward svc/argocd-server -n argocd 8080:443`), and you are logged in as `admin` (`argocd login localhost:8080 --username admin --insecure`).
- Your fork of the Argo CD example apps is at `https://github.com/YOUR-USER/argocd-example-apps.git`. Replace `YOUR-USER` everywhere with your GitHub user name.
- Watch the lessons "Projects (AppProject): limiting sources, destinations and resources" and "Multi-cluster, users and RBAC in Argo CD" first.

## Step 1: The AppProject

1. Create the team's namespace (as the platform admin, because the project won't allow the team to create namespaces), then save `team-a-project.yaml`:

   ```bash
   kubectl create namespace team-a
   ```

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: AppProject
   metadata:
     name: team-a
     namespace: argocd
   spec:
     description: Team A may deploy only its fork, only into team-a
     sourceRepos:
     - https://github.com/YOUR-USER/argocd-example-apps.git
     destinations:
     - server: https://kubernetes.default.svc
       namespace: team-a
     clusterResourceWhitelist: []
   ```

   `sourceRepos` limits where manifests may come from, `destinations` limits where they may go, and an empty `clusterResourceWhitelist` allows no cluster-scoped resources at all (no namespaces, ClusterRoles or CRDs). Namespaced resources are allowed because no namespaced list is set.

2. Apply and look at it:

   ```bash
   kubectl apply -f team-a-project.yaml
   argocd proj get team-a
   ```

   The output lists the one source repository and the one destination.

## Step 2: Test the project's fences

3. An Application inside the fences:

   ```bash
   argocd app create guestbook-team-a --project team-a \
     --repo https://github.com/YOUR-USER/argocd-example-apps.git --path guestbook \
     --dest-server https://kubernetes.default.svc --dest-namespace team-a
   argocd app sync guestbook-team-a
   argocd app get guestbook-team-a | grep -E '^(Project|Sync Status|Health Status):'
   ```

   The app is created and syncs; the last command shows `Project: team-a`, `Sync Status: Synced` and, after a moment, `Health Status: Healthy`.

4. The wrong destination:

   ```bash
   argocd app create guestbook-escape --project team-a \
     --repo https://github.com/YOUR-USER/argocd-example-apps.git --path guestbook \
     --dest-server https://kubernetes.default.svc --dest-namespace default
   ```

   Refused: the error says the destination server and namespace `default` do not match any of the allowed destinations in project `team-a`.

5. The wrong source, the original upstream repository:

   ```bash
   argocd app create guestbook-upstream --project team-a \
     --repo https://github.com/argoproj/argocd-example-apps.git --path guestbook \
     --dest-server https://kubernetes.default.svc --dest-namespace team-a
   ```

   Refused: the repository is not permitted in project `team-a`. The project is checked when an Application is created or changed, and again at every sync.

## Step 3: A local user and an RBAC role

6. Add a local account `alice` that can log in (accounts live in the `argocd-cm` ConfigMap):

   ```bash
   kubectl -n argocd patch configmap argocd-cm --type merge -p '{"data":{"accounts.alice":"login"}}'
   argocd account list
   ```

   `alice` appears with the capability `login`.

7. Give her a password. You confirm with the admin password you set in the install lab:

   ```bash
   argocd account update-password --account alice --new-password 'alice-lab-pass-2026' --current-password '<your-admin-password>'
   ```

8. Write the RBAC policy (in the `argocd-rbac-cm` ConfigMap). Save `rbac.yaml`:

   ```yaml
   apiVersion: v1
   kind: ConfigMap
   metadata:
     name: argocd-rbac-cm
     namespace: argocd
   data:
     policy.default: ""
     policy.csv: |
       p, role:team-a-dev, applications, get, team-a/*, allow
       p, role:team-a-dev, applications, sync, team-a/*, allow
       p, role:team-a-dev, projects, get, team-a, allow
       g, alice, role:team-a-dev
   ```

   Each `p` line is subject, resource, action, object, effect; Application objects are written `<project>/<application>`. The `g` line puts `alice` in the role. `policy.default: ""` gives users who match no rule no access (set it to `role:readonly` to let every user read everything).

   ```bash
   kubectl apply -f rbac.yaml
   ```

   A warning about the missing `last-applied-configuration` annotation is expected: the install created this ConfigMap, and kubectl adds the annotation now.

9. Ask Argo CD what she may do, before she logs in:

   ```bash
   argocd admin settings rbac can alice sync applications 'team-a/guestbook-team-a' --namespace argocd
   argocd admin settings rbac can alice delete applications 'team-a/guestbook-team-a' --namespace argocd
   argocd admin settings rbac can alice get applications 'default/anything' --namespace argocd
   ```

   `Yes`, `No`, `No`.

## Step 4: Be alice

10. Log in as alice (the CLI keeps one session per server, so this replaces your admin session):

    ```bash
    argocd login localhost:8080 --username alice --password 'alice-lab-pass-2026' --insecure
    argocd account get-user-info
    argocd app list
    argocd app sync guestbook-team-a
    argocd app delete guestbook-team-a --yes
    ```

    `get-user-info` shows `Logged In: true` and `Username: alice`. `app list` shows only `guestbook-team-a`, even if other applications exist: she can't see what she can't `get`. The sync works. The delete is refused with `PermissionDenied` and a message naming `applications, delete, team-a/guestbook-team-a` and `sub: alice`.

11. Optional: open `https://localhost:8080` in a private browser window and log in as `alice`. The UI shows the same single application, and its **Delete** button fails with the same permission error.

12. Log back in as admin:

    ```bash
    argocd login localhost:8080 --username admin --insecure
    ```

## Check your work

- `argocd app create` refused the `default` namespace and the upstream repository for project `team-a`.
- As `alice`, `argocd app list` showed only `guestbook-team-a`; sync worked and delete was refused.

## Clean up

Logged in as admin:

```bash
argocd app delete guestbook-team-a --yes --wait
kubectl apply -f - <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-rbac-cm
  namespace: argocd
data: {}
EOF
kubectl -n argocd patch configmap argocd-cm --type json -p '[{"op":"remove","path":"/data/accounts.alice"}]'
kubectl -n argocd patch secret argocd-secret --type json -p '[{"op":"remove","path":"/data/accounts.alice.password"},{"op":"remove","path":"/data/accounts.alice.passwordMtime"}]'
kubectl delete appproject team-a -n argocd
kubectl delete namespace team-a
```

This removes the app (`--wait` waits until its resources are gone, while the project still exists), resets RBAC to the default (admin only), removes `alice` and her password, and removes the project. Keep the cluster and Argo CD for the next labs.

## Troubleshooting

- **`argocd account update-password` says the account doesn't exist.** The `argocd-cm` patch hasn't been picked up yet. Wait a few seconds and run `argocd account list` until `alice` appears.
- **`alice` can't log in: `Invalid username or password`.** Set the password again (step 7) while logged in as admin.
- **`alice` can still delete.** Check `kubectl -n argocd get configmap argocd-rbac-cm -o yaml` has your `policy.csv` and that `policy.default` isn't `role:admin`.
- **`guestbook-team-a` stays `OutOfSync` with a message about a cluster-scoped resource.** The project denies cluster-scoped resources; the guestbook needs none. Check `--path guestbook` and the repository URL.
