# Lab: Projects and RBAC: a team that can only deploy its own apps

**Goal.** Fence in a team. You create an AppProject `team-web` that limits where its apps can come from and where they can deploy, move `web-dev` into it, and add two local users: `alice`, a developer on the web team, and `bob`, who may only look. You log in as each of them and read the refusals, then give CI its own project token and sync `web-dev` with it.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. Everything happens inside Argo CD; no cloud account and no cost. Time: about 35 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app get web-dev | grep -E "Project|Sync Status|Health Status"
```

`web-dev` should be in project `default`, `Synced` and `Healthy`. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`. You need the admin password you set in the install lab.

## 1. Create the AppProject team-web

An **AppProject** (project) is a boundary around a group of applications. It says which repositories they may use (`sourceRepos`), which clusters and namespaces they may deploy to (`destinations`), and which kinds of resources they may create. The `default` project allows everything, which is why every app so far has worked without thinking about it.

Write the project as a file in `clusters/gitops-lab/`, so the root app manages it like everything else:

```bash
cat > clusters/gitops-lab/team-web-project.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: team-web
  namespace: argocd
  annotations:
    argocd.argoproj.io/sync-wave: "-2"
spec:
  description: Applications owned by the web team
  sourceRepos:
    - https://github.com/${GITHUB_USER}/gitops-lab.git
  destinations:
    - server: https://kubernetes.default.svc
      namespace: "web-*"
  clusterResourceWhitelist: []
  orphanedResources:
    warn: true
  roles:
    - name: ci
      description: Used by CI to sync the team's applications
      policies:
        - p, proj:team-web:ci, applications, get, team-web/*, allow
        - p, proj:team-web:ci, applications, sync, team-web/*, allow
EOF
```

What each part does:

- `sourceRepos` allows only your repository. An app in this project that points anywhere else is rejected.
- `destinations` allows only namespaces whose names start with `web-` on the local cluster.
- `clusterResourceWhitelist: []` allows **no** cluster-scoped resources (Namespaces, ClusterRoles, CRDs and so on). Namespaced resources such as Deployments and Services stay allowed. The `web-dev` namespace already exists, because your `namespaces` app creates it.
- `orphanedResources.warn: true` makes Argo CD warn when a namespace the project deploys to contains resources that no app manages.
- `roles` defines a **project role** called `ci` that may only view and sync the project's apps. You'll give it a token in step 6.
- The sync wave `-2` makes the root app create the project before the apps that use it.

Now move `web-dev` into the project:

```bash
sed -i 's/^  project: default$/  project: team-web/' clusters/gitops-lab/web-dev.yaml
grep "project:" clusters/gitops-lab/web-dev.yaml

git add clusters/gitops-lab/team-web-project.yaml clusters/gitops-lab/web-dev.yaml
git commit -m "Add the team-web project and move web-dev into it"
git push
argocd app get root --refresh > /dev/null
sleep 30
argocd proj get team-web
argocd app get web-dev | grep -E "Project|Sync Status|Health Status"
```

`argocd proj get team-web` shows `Destinations: https://kubernetes.default.svc,web-*`, your repository, `Allowed Cluster Resources: <none>` and `Orphaned Resources: enabled (warn=true)`. `web-dev` is now in project `team-web`, still `Synced` and `Healthy`. In the UI, **Settings > Projects** lists `team-web`, and the **web-dev** tile shows the new project.

Try the orphan warning once. Create a ConfigMap by hand in `web-dev`, refresh, and read the conditions:

```bash
kubectl -n web-dev create configmap stray-settings --from-literal=owner=nobody
argocd app get web-dev --refresh | grep -A2 CONDITION
kubectl -n web-dev delete configmap stray-settings
```

The app shows `OrphanedResourceWarning` with `Application has 1 orphaned resources`. It's only a warning: the app stays `Synced`. The warning clears at the next refresh after the delete.

## 2. Add the local users alice and bob

Local users are declared in `argocd-cm` with the key `accounts.<name>`; the value lists what the account can do (`login` for the UI and CLI, `apiKey` for API tokens). Argo CD isn't managing its own configuration yet, so keep each change as a file in the repository and apply it with `kubectl patch`. The capstone collects these files when Argo CD starts managing itself.

```bash
mkdir -p platform/argocd
cat > platform/argocd/argocd-cm-users.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-cm
data:
  accounts.alice: login
  accounts.bob: login
EOF
kubectl -n argocd patch configmap argocd-cm --type merge --patch-file platform/argocd/argocd-cm-users.yaml
sleep 5
argocd account list
```

A **merge patch** only adds or changes the keys in the file; everything else in `argocd-cm` stays. `argocd account list` shows `admin`, `alice` and `bob`, all `true` (enabled) with `login`.

New accounts have no password. As admin, set one for each. `read -rs` asks for each password without showing it or saving it in your shell history:

```bash
read -rsp 'Current admin password: ' ADMIN_PW; echo
read -rsp 'New password for alice (at least 8 characters): ' ALICE_PW; echo
read -rsp 'New password for bob (at least 8 characters): ' BOB_PW; echo
argocd account update-password --account alice --current-password "$ADMIN_PW" --new-password "$ALICE_PW"
argocd account update-password --account bob --current-password "$ADMIN_PW" --new-password "$BOB_PW"
unset ADMIN_PW
```

Each command prints `Password updated`. Passwords are stored as hashes in the `argocd-secret` Secret, never in Git.

## 3. Write the RBAC policy

Who may do what is set in `argocd-rbac-cm`, in `policy.csv`. Each `p` line is a permission: role, resource, action, object, allow or deny. Each `g` line puts a user (or an SSO group) into a role. Objects for applications are written `<project>/<app>`.

```bash
cat > platform/argocd/argocd-rbac-cm.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-rbac-cm
data:
  policy.csv: |
    p, role:team-web-developer, applications, get, team-web/*, allow
    p, role:team-web-developer, applications, sync, team-web/*, allow
    p, role:team-web-developer, applications, create, team-web/*, allow
    p, role:team-web-developer, projects, get, team-web, allow
    g, alice, role:team-web-developer
    g, bob, role:readonly
EOF
kubectl -n argocd patch configmap argocd-rbac-cm --type merge --patch-file platform/argocd/argocd-rbac-cm.yaml

git add platform/argocd
git commit -m "Argo CD users alice and bob, and their RBAC"
git push
```

- `role:team-web-developer` may view, sync and create applications in `team-web`, and view the project itself. Nothing else.
- `role:readonly` is built in: it may view everything and change nothing.
- `admin` keeps the built-in `role:admin`.

Argo CD reads RBAC changes straight away; there's nothing to restart.

## 4. Work as alice

Log in as alice in a **separate CLI context**, so your admin login stays available:

```bash
argocd login localhost:8080 --plaintext --username alice --password "$ALICE_PW" --name alice
argocd context
argocd app list
```

`argocd context` lists `localhost:8080` (admin) and `alice`, with `*` next to `alice`. `argocd app list` shows only `web-dev`: alice can't even see apps in other projects.

Sync her team's app:

```bash
argocd app sync web-dev | grep -E "Phase|Message"
```

`Phase: Succeeded` and `successfully synced (all tasks run)`.

Now try to step outside the fence. First, an app in the `default` project:

```bash
argocd app create alice-test --project default \
  --repo "https://github.com/${GITHUB_USER}/gitops-lab.git" --path apps/web/overlays/dev \
  --dest-server https://kubernetes.default.svc --dest-namespace web-test
```

The CLI stops with `PermissionDenied desc = permission denied: applications, create, default/alice-test, sub: alice`. This is **RBAC** speaking: alice has no `create` permission in `default`.

Second, an app in her own project but aimed at `kube-system`:

```bash
argocd app create alice-test --project team-web \
  --repo "https://github.com/${GITHUB_USER}/gitops-lab.git" --path apps/web/overlays/dev \
  --dest-server https://kubernetes.default.svc --dest-namespace kube-system
```

This time the error is `InvalidArgument ... application destination server 'https://kubernetes.default.svc' and namespace 'kube-system' do not match any of the allowed destinations in project 'team-web'`. RBAC allowed the action; the **project** refused the destination. Two layers, two different messages: RBAC decides *who* may act, the project decides *what* an app may contain.

If you'd like to see the third check, change `--repo` to any other repository: the error says the repository `is not permitted in project 'team-web'`.

In the browser, open a private window, go to the Argo CD UI and log in as alice: the Applications page shows only `web-dev`.

## 5. Check bob with argocd account can-i

`argocd account can-i <action> <resource> <object>` asks the server whether the logged-in user is allowed something, without trying it:

```bash
argocd login localhost:8080 --plaintext --username bob --password "$BOB_PW" --name bob
unset ALICE_PW BOB_PW
argocd account can-i get applications 'team-web/*'
argocd account can-i sync applications 'team-web/*'
argocd account can-i update projects 'team-web'
argocd app list -o name
argocd app sync web-dev 2>&1 | tail -1
```

The answers are `yes`, `no`, `no`. bob's app list shows every application (read-only sees everything), but the sync fails with `permission denied: applications, sync, team-web/web-dev, sub: bob`.

Switch back to admin:

```bash
argocd context localhost:8080
argocd account get-user-info | head -2
```

It shows `Logged In: true` and `Username: admin`.

## 6. Give CI a project token

A pipeline shouldn't log in as a person. A **project role token** is a JWT signed by Argo CD that carries only the role's permissions, here `get` and `sync` in `team-web`. Create one that expires in 24 hours and keep it in a shell variable only:

```bash
CI_TOKEN=$(argocd proj role create-token team-web ci --expires-in 24h --token-only)
echo "${#CI_TOKEN} characters"
argocd proj role get team-web ci
```

The first line prints the token's length, not the token. `argocd proj role get` lists the role's two policies and a **JWT Tokens** table with one entry, its issue time and its expiry. Argo CD records the token's ID in the project's status, which is how it can check or revoke the token later; the token itself is shown only once. In a real pipeline you would store it as a CI secret (for example a GitHub Actions secret), never in a file in the repository.

Use it the way a pipeline would: no login, the token on the command line:

```bash
argocd app sync web-dev --auth-token "$CI_TOKEN" --server localhost:8080 --plaintext | grep -E "Phase|Message"
argocd app sync podinfo-dev --auth-token "$CI_TOKEN" --server localhost:8080 --plaintext 2>&1 | tail -1
unset CI_TOKEN
```

The first sync ends `Phase: Succeeded`. The second is refused with `permission denied`: the token can't touch anything outside `team-web`. Check who started the last sync of `web-dev`:

```bash
kubectl -n argocd get application web-dev -o jsonpath='{.status.operationState.operation.initiatedBy.username}{"\n"}'
```

It prints `proj:team-web:ci`, so the audit trail shows the pipeline's role, not a person.

## Check your work

- `argocd proj get team-web` shows your repository, `web-*` destinations, no cluster resources and orphaned-resource warnings on, and `web-dev` is in `team-web`.
- As alice, `argocd app sync web-dev` succeeded, while creating an app in `default` was refused by RBAC and targeting `kube-system` was refused by the project.
- As bob, `argocd account can-i sync applications 'team-web/*'` answered `no` and `get` answered `yes`.
- The sync with the project token succeeded for `web-dev` and was refused for `podinfo-dev`.

## Clean up

Keep the project, the users, their RBAC and the files in `platform/argocd/` for the next lab. The CI token expires by itself after 24 hours; to revoke it earlier, run `argocd proj role delete-token team-web ci <ID>` with the ID from `argocd proj role get team-web ci`. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
