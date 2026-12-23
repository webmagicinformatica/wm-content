# Multi-cluster, users and RBAC in Argo CD

Your company now has a staging cluster and a production cluster, and five teams want to use Argo CD. Two questions come up at once. How does one Argo CD deploy to a cluster it doesn't run in? And how do you make sure the payments team can sync its own apps, but can't touch anyone else's? This is about registering clusters, adding users, and writing role-based access control (RBAC) policies.

## Registering a cluster

Argo CD always knows the cluster it runs in, as `https://kubernetes.default.svc` (named `in-cluster`). Other clusters must be registered. The usual way is the CLI, with a context from your kubeconfig:

```bash
kubectl config get-contexts -o name
argocd cluster add staging-context
argocd cluster list
```

`argocd cluster add` does two things:

1. In the **target cluster**, it creates a ServiceAccount called `argocd-manager` in the `kube-system` namespace and binds it to an admin-level ClusterRole (`argocd-manager-role`).
2. In the **Argo CD namespace**, it stores a Secret with the label `argocd.argoproj.io/secret-type: cluster`. The Secret holds the cluster's API server address and the ServiceAccount's bearer token, plus TLS settings.

The command uses your own kubeconfig credentials only to create that account; after that, Argo CD uses the stored token.

Applications then name that cluster in `spec.destination.server` or `spec.destination.name`. You can also create the cluster Secret declaratively, and you can narrow the `argocd-manager-role` permissions if Argo CD should manage only some namespaces.

## Hub and spoke, or one Argo CD per cluster

| | Hub and spoke | One Argo CD per cluster |
|---|---|---|
| Shape | One Argo CD manages many clusters | Each cluster runs its own Argo CD |
| Strengths | One UI, one place for policies and ApplicationSets across clusters | Clusters are isolated; no cluster holds credentials for others |
| Costs | The hub holds credentials to every cluster and must reach their API servers | More instances to install, upgrade and watch |

Many organizations use a hub per environment or region, which sits between the two.

## Users and single sign-on

- **The `admin` user** exists from the install. Use it to set things up, then consider disabling it with `admin.enabled: "false"` in `argocd-cm`.
- **Local users** are declared in `argocd-cm`, for example `accounts.alice: apiKey, login`. `login` lets the user log in to the UI and CLI; `apiKey` lets them generate API tokens. Set a password with `argocd account update-password --account alice`. To switch a user off without deleting it, set `accounts.alice.enabled: "false"`.
- **Single sign-on (SSO)**: Argo CD ships with **Dex**, which connects to GitHub, LDAP, SAML and other identity providers (`dex.config` in `argocd-cm`). Or connect directly to an OIDC provider with `oidc.config`. SSO groups can then be used in RBAC policies.

## RBAC policies in argocd-rbac-cm

Permissions live in the `argocd-rbac-cm` ConfigMap, in Casbin-style CSV lines under `policy.csv`. There are two kinds of line:

- **Policy**: `p, <subject>, <resource>, <action>, <object>, <effect>`. The subject is a role, user or group. Resources include `applications`, `applicationsets`, `clusters`, `projects`, `repositories`, `logs` and `exec`. Actions include `get`, `create`, `update`, `delete`, `sync` and `override`. For applications, the object is `<project>/<application>`. The effect is `allow` or `deny`.
- **Group**: `g, <user or group>, <role>` puts a user or SSO group into a role.

Two built-in roles exist: `role:readonly`, which can see everything, and `role:admin`, which can do everything. `policy.default` is the role every authenticated user gets on top of any other roles. If it is empty, a user with no role can log in but sees nothing.

## Worked example

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-rbac-cm
  namespace: argocd
data:
  policy.default: role:readonly
  policy.csv: |
    p, role:payments-dev, applications, get, payments/*, allow
    p, role:payments-dev, applications, sync, payments/*, allow
    g, my-org:payments, role:payments-dev
    g, alice, role:admin
```

Read it line by line:

- Every logged-in user can view everything, because `policy.default` is `role:readonly`.
- `role:payments-dev` may view and sync any Application in the `payments` project. Because every user also has `role:readonly`, members can view the rest, but they can't sync it.
- Members of the SSO group `my-org:payments` get that role.
- The local user `alice` is an admin.

To test a policy, log in as the user and run `argocd account can-i sync applications 'payments/*'`, which prints `yes` or `no`. To test a policy file before you apply it, use `argocd admin settings rbac can`.

## Keeping secrets out of Git

GitOps puts everything in Git, but a plain Secret in Git is readable by anyone with the repository. Common answers:

- **Sealed Secrets**: you commit an encrypted SealedSecret; a controller in the cluster decrypts it into a Secret.
- **External Secrets Operator**: you commit an ExternalSecret that points at a store such as a cloud secret manager or Vault; the operator creates the Secret.
- **A secrets plugin**: a config management plugin injects values while rendering manifests. The Argo CD documentation prefers the first two, because the plugin approach puts secrets into the generated manifests.

## Try it

You need Argo CD and a logged-in `argocd` CLI.

1. Run `argocd account can-i sync applications '*'` as `admin`. It prints `yes`.
2. Run `argocd cluster list`. You see `in-cluster` at `https://kubernetes.default.svc`.
3. Run `kubectl get configmap argocd-rbac-cm -n argocd -o yaml` and read the current policy. Nothing was changed, so there is nothing to clean up.

## Exam tips

- `argocd cluster add` creates the `argocd-manager` ServiceAccount in the target cluster and a cluster Secret in the Argo CD namespace.
- Policy lines read `p, subject, resource, action, object, effect`; for applications the object is `project/app`.
- `g` lines map users or SSO groups to roles.
- `policy.default` is the role every authenticated user gets; `role:readonly` is a common choice.
- The built-in roles are `role:readonly` and `role:admin`.

## Key terms

- **Cluster Secret**: a Secret labelled `argocd.argoproj.io/secret-type: cluster` that stores a cluster's address and credentials.
- **Hub and spoke**: one Argo CD managing many clusters.
- **Dex**: the identity broker bundled with Argo CD for SSO.
- **RBAC**: role-based access control, set in `argocd-rbac-cm`.
- **`policy.default`**: the fallback role for every authenticated user.
