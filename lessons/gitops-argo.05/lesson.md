# Projects (AppProject): limiting sources, destinations and resources

Two teams share one Argo CD. The payments team deploys to `payments`, and the web team deploys to `web`. Nothing stops someone on the web team from writing an Application that points at the `payments` namespace, or that creates a ClusterRole. Projects, the **AppProject** resource, are how Argo CD fences each team in.

## The default project allows everything

Every Application belongs to exactly one project. If you don't set one, it uses `default`, which Argo CD creates for you. Out of the box, `default` allows any source repository, any destination cluster and namespace, and every resource kind. It can be edited but not deleted.

That is fine for a first test. For real teams, create one AppProject per team or per area, and tighten `default` or stop using it.

## What a project can restrict

An AppProject is a custom resource (`argoproj.io/v1alpha1`, `kind: AppProject`) in the `argocd` namespace.

| Field | What it limits |
|---|---|
| `sourceRepos` | Which repositories the project's Applications may deploy from. Globs such as `https://github.com/my-org/*` work. |
| `destinations` | Which clusters (`server` or `name`) and `namespace`s they may deploy to. |
| `clusterResourceWhitelist` | Which cluster-scoped kinds (Namespace, ClusterRole, CRDs) are allowed. Cluster-scoped kinds are controlled by an **allow list**: if this is empty, none are allowed. |
| `namespaceResourceBlacklist` | Which namespaced kinds are denied. Namespaced kinds are controlled by a **deny list**: everything not listed is allowed. |

There are also `clusterResourceBlacklist` and `namespaceResourceWhitelist` for the opposite cases.

If an Application breaks a rule, for example its destination namespace isn't allowed, Argo CD refuses to sync it and shows an error condition on the Application.

## Worked example: the payments project

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: payments
  namespace: argocd
spec:
  description: Payments team applications
  sourceRepos:
    - https://github.com/my-org/payments-config.git
  destinations:
    - server: https://kubernetes.default.svc
      namespace: payments
  clusterResourceWhitelist: []
  namespaceResourceBlacklist:
    - group: ''
      kind: ResourceQuota
    - group: ''
      kind: LimitRange
```

An Application with `project: payments` can deploy only from the payments config repository, only to the `payments` namespace of the cluster Argo CD runs in, and it can't create cluster-scoped resources, ResourceQuotas or LimitRanges. If it points at the `web` namespace, the sync is blocked.

## Project roles and tokens for CI

A project can define **roles**. Each role has policies, and can be bound to SSO groups or used through **JWT tokens**. This is how you give a CI system just enough access, for example the right to sync one application:

```yaml
  roles:
    - name: ci
      description: Sync rights for the CI pipeline
      policies:
        - p, proj:payments:ci, applications, sync, payments/*, allow
```

Create a token with `argocd proj role create-token payments ci`. Argo CD doesn't keep the token itself; it records when it was issued, so you can revoke it with `argocd proj role delete-token`. The CI job then calls the CLI with `--auth-token`.

## Sync windows

**Sync windows** set when syncs may happen. Each window has a `kind` (`allow` or `deny`), a cron `schedule`, a `duration`, and the `applications`, `namespaces` or `clusters` it matches:

```yaml
  syncWindows:
    - kind: deny
      schedule: '0 22 * * *'
      duration: 8h
      applications:
        - '*'
      manualSync: true
```

The rules:

- No matching windows: syncs are always allowed.
- If any `allow` windows match an application, it may sync only while one of them is active.
- An active `deny` window blocks syncs, and **deny wins** over allow when both are active.
- `manualSync: true` still lets people sync by hand during the window.

## Orphaned resource monitoring

With `orphanedResources: {warn: true}`, Argo CD warns about **orphaned resources**: top-level resources in an Application's target namespace that no Application manages. It is a good way to spot things someone created by hand. Enable it only for well-scoped namespaces, because it costs performance.

## Projects and RBAC

Argo CD RBAC policies in the `argocd-rbac-cm` ConfigMap refer to applications as `project/application`:

```
p, role:payments-dev, applications, sync, payments/*, allow
g, my-org:payments-team, role:payments-dev
```

The format is `p, subject, resource, action, object, effect`. The first line lets the role sync any application in the `payments` project. The second binds an SSO group to that role. Projects say **what may be deployed where**; RBAC says **who may do what** to the applications in them.

## Try it

1. Save the payments AppProject above and run `kubectl apply -f payments-project.yaml`.
2. Run `argocd proj get payments` and read the sources and destinations.
3. Create an Application with `project: payments` whose destination is the `default` namespace. Run `argocd app get` on it and read the error condition.
4. Clean up: delete that Application, then `kubectl delete appproject payments -n argocd`.

## Exam tips

- The `default` project allows everything; it can be changed but not deleted.
- `sourceRepos`, `destinations`, `clusterResourceWhitelist` and `namespaceResourceBlacklist` are the main limits. Cluster-scoped kinds use an allow list; namespaced kinds use a deny list.
- Project roles with JWT tokens give CI narrow access.
- In sync windows, deny overrides allow, and `manualSync: true` allows manual syncs during a window.
- RBAC objects are written `project/application`.

## Key terms

- **AppProject**: a group of Applications with shared limits.
- **Sync window**: a scheduled time when syncs are allowed or denied.
- **Project role**: a set of policies within a project, usable with JWT tokens.
- **Orphaned resource**: a resource in a target namespace that no Application manages.
