# RBAC in practice: Roles, ClusterRoles, bindings and kubectl auth can-i

A developer asks for "read access to the staging namespace". Ten minutes later they have it, through a binding to a role someone wrote months ago that also lets them read Secrets and exec into any pod. RBAC mistakes rarely look dangerous when they are made. Being able to create, test and trim permissions quickly is how you keep them small.

## The four objects

| Object | Scope | What it does |
|---|---|---|
| **Role** | One namespace | Lists allowed verbs on resources in that namespace |
| **ClusterRole** | Cluster | Lists allowed verbs on any resources, including cluster-scoped ones such as nodes |
| **RoleBinding** | One namespace | Grants a Role, **or a ClusterRole**, to subjects, only inside its namespace |
| **ClusterRoleBinding** | Cluster | Grants a ClusterRole to subjects in every namespace |

Subjects are users, groups or service accounts. A **RoleBinding to a ClusterRole** is a common, useful pattern: define a role once as a ClusterRole (for example the built-in `view`), and grant it namespace by namespace.

RBAC is **additive only**: there are no deny rules. A subject can do the union of everything all its bindings grant.

## Creating permissions from the command line

```bash
kubectl create role cm-reader -n staging --verb=get,list,watch --resource=configmaps
kubectl create rolebinding cm-reader-dev -n staging --role=cm-reader --user=dev1
kubectl create rolebinding app-view -n staging --clusterrole=view --serviceaccount=staging:app
kubectl create clusterrole node-reader --verb=get,list --resource=nodes
kubectl create clusterrolebinding node-reader-ops --clusterrole=node-reader --group=ops
```

- `--resource-name=app-config` limits a rule to named objects (it works for `get`, `update`, `delete`, not `list` or `create`).
- Sub-resources are written with a slash: `pods/log`, `pods/exec`.
- Add `--dry-run=client -o yaml` to get YAML you can edit.

## Testing with kubectl auth can-i

```bash
kubectl auth can-i list configmaps -n staging --as=dev1                 # yes
kubectl auth can-i get secrets -n staging --as=dev1                     # no
kubectl auth can-i create pods -n staging --as=system:serviceaccount:staging:app
kubectl auth can-i --list -n staging --as=dev1                          # everything dev1 can do
```

`--as` impersonates a user (your own account needs the `impersonate` permission, which cluster admins have). A service account is written `system:serviceaccount:<namespace>:<name>`. Test the actions that must be refused as well as the ones that must be allowed.

## The permissions to grant almost never

| Permission | Why it is dangerous |
|---|---|
| `get`, `list`, `watch` on `secrets` | Reads every credential in the namespace; `list` returns their values too |
| `create` on `pods` (or Deployments, Jobs) | A pod can mount any Secret and use any service account in the namespace |
| `create` on `pods/exec`, `pods/attach` | A shell in running containers |
| `escalate` and `bind` on roles | Lets a subject create or bind roles with more permission than it has |
| `impersonate` on users, groups, service accounts | Acts as anyone, including admins |
| `nodes/proxy` | Reaches the kubelet API, including exec, bypassing some API server checks |
| `*` (any verb or resource) | Includes everything above, and anything added in future |

Also watch the built-in roles: `cluster-admin` is everything; `admin` and `edit` include reading Secrets and creating pods; `view` deliberately excludes Secrets.

## Finding who has a permission

- `kubectl get rolebindings,clusterrolebindings -A -o wide` lists bindings with their roles and subjects.
- `kubectl describe clusterrole <name>` shows the rules.
- `kubectl auth can-i --list --as=<subject>` shows the effective result.

Look especially for ClusterRoleBindings to `cluster-admin` and for subjects such as `system:anonymous`, `system:unauthenticated` or default service accounts.

## A worked example

The app's service account in `staging` was bound to `edit`. It only reads one ConfigMap. You create a Role allowing `get` on `configmaps` with `--resource-name=app-config`, bind it to the service account, delete the old `edit` binding, then check: `can-i get configmap/app-config` says yes, `can-i get secrets` and `can-i create pods` say no.

## Try it

1. Create a namespace `rbac-test` and a service account `reader` in it.
2. Create a Role allowing `get,list` on `pods` and bind it to the service account.
3. Run `kubectl auth can-i list pods -n rbac-test --as=system:serviceaccount:rbac-test:reader` (yes) and the same for `secrets` (no).
4. Run `kubectl auth can-i --list` for the account and read the output.
5. Clean up: `kubectl delete namespace rbac-test`.

## Exam tips

- Read whether the task wants one namespace (Role, RoleBinding) or the whole cluster (ClusterRole, ClusterRoleBinding).
- A RoleBinding can reference a ClusterRole and still only grants inside its namespace.
- Prove every change with `kubectl auth can-i`, including what must be denied.
- You can't edit a binding's `roleRef`; delete and recreate the binding instead.

## Key terms

- **Role / ClusterRole**: lists of allowed verbs on resources, namespaced or cluster-wide.
- **RoleBinding / ClusterRoleBinding**: grants a role to subjects.
- **Subject**: a user, group or service account.
- **Impersonation**: acting as another subject, as `--as` does.
