# ApplicationSets: list, cluster, Git and matrix generators

Your platform team runs the same logging agent on twenty clusters. With plain Applications, that is twenty almost identical files, and the twenty-first cluster needs someone to remember to copy one more. An **ApplicationSet** turns this around: you write one template and tell Argo CD where to find the values, and it generates one Application for each set of values. Add a cluster, and its Application appears on its own.

## How an ApplicationSet works

An ApplicationSet is a custom resource (`argoproj.io/v1alpha1`, kind `ApplicationSet`) that lives in the `argocd` namespace. The **ApplicationSet controller**, part of a standard Argo CD install, reads it and:

1. runs its **generators**, which produce a list of parameter sets, such as `{env: dev, namespace: dev}`;
2. fills the **template**, an Application spec with placeholders, once per parameter set;
3. creates, updates or deletes the generated Applications so they match.

The generated Applications are ordinary Applications. The application controller syncs them as usual.

## Template placeholders

By default, placeholders look like `{{env}}`. Most current examples set `goTemplate: true`, which uses Go templates: placeholders become `{{.env}}`, and you get functions such as `default` and `lower`. Adding `goTemplateOptions: ["missingkey=error"]` makes a typo in a parameter name an error instead of an empty string.

## The generators

| Generator | Parameters come from | Typical use |
|---|---|---|
| **List** | A fixed list of elements in the ApplicationSet | A few named environments |
| **Cluster** | The clusters registered in Argo CD, filtered by label selectors | One app on every cluster, or every production cluster |
| **Git directories** | Folders in a Git repository that match a path pattern | One app per folder in a monorepo |
| **Git files** | The fields inside JSON or YAML files in Git | One app per config file |
| **Matrix** | Every combination of two generators' parameters | Every app folder on every cluster |
| **Merge** | Two or more generators, merged on a shared key | Defaults with per-cluster overrides |
| **SCM Provider** | Repositories in an organization on GitHub, GitLab and others | One app per repository |
| **Pull Request** | Open pull requests in a repository | A preview environment per pull request |

A few details:

- The **Cluster** generator gives you parameters such as `name` and `server`. The local cluster has no cluster Secret by default, so a label selector doesn't match it.
- The **Git directories** generator gives you the folder's `path` and `path.basename`.
- The **Pull Request** generator gives you values such as `number` and `branch`, and checks for changes on a timer (30 minutes by default) unless you set up a webhook. When a pull request closes, its Application is removed.

## Worked example: a List generator

```yaml
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: guestbook-envs
  namespace: argocd
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  generators:
    - list:
        elements:
          - env: dev
            namespace: guestbook-dev
          - env: prod
            namespace: guestbook-prod
  template:
    metadata:
      name: 'guestbook-{{.env}}'
    spec:
      project: default
      source:
        repoURL: https://github.com/argoproj/argocd-example-apps.git
        targetRevision: HEAD
        path: guestbook
      destination:
        server: https://kubernetes.default.svc
        namespace: '{{.namespace}}'
      syncPolicy:
        automated:
          prune: true
        syncOptions:
          - CreateNamespace=true
```

This creates `guestbook-dev` and `guestbook-prod`. Add a third element and a third Application appears. Remove one and, with the default policy, its Application is deleted.

## Worked example: a Matrix generator

```yaml
generators:
  - matrix:
      generators:
        - git:
            repoURL: https://github.com/my-org/platform.git
            revision: HEAD
            directories:
              - path: addons/*
        - clusters:
            selector:
              matchLabels:
                env: prod
```

With three folders under `addons/` and two clusters labelled `env: prod`, you get six Applications. The template can use both sets of parameters, for example `name: '{{.path.basename}}-{{.name}}'`.

## The ApplicationSet's sync policy

The ApplicationSet controller owns the Applications it generates. Two settings control how far that goes:

- `syncPolicy.applicationsSync`: what the controller may do to generated Applications. `sync` (the default) creates, updates and deletes; `create-only`, `create-update` and `create-delete` limit it. A policy set on the controller itself can take precedence.
- `syncPolicy.preserveResourcesOnDeletion: true`: keeps the deployed resources when a generated Application is deleted. By default, generated Applications get the resources finalizer, so deleting them deletes their workloads.

Deleting the ApplicationSet deletes its Applications too, because they carry an owner reference to it.

## App of apps or ApplicationSet

| | App of apps | ApplicationSet |
|---|---|---|
| Children | Written by hand | Generated from a template |
| Best for | A mixed set of different apps | Many similar apps, clusters or environments |
| New cluster or folder | Add a file | Appears on its own |

The two combine well: a root Application can deploy your ApplicationSets.

## Try it

1. Save the List example above as `appset.yaml` and run `kubectl apply -n argocd -f appset.yaml`.
2. Run `argocd app list`. You see `guestbook-dev` and `guestbook-prod`.
3. Clean up: `kubectl delete applicationset guestbook-envs -n argocd`, then `kubectl delete namespace guestbook-dev guestbook-prod`.

## Exam tips

- List for a fixed set of values, Cluster for registered clusters, Git directories or files for folders and config files in Git.
- Matrix combines two generators into every combination; Merge joins generators on a key.
- The Pull Request generator creates preview environments for open pull requests and removes them when they close.
- `goTemplate: true` switches placeholders from `{{name}}` to `{{.name}}`.
- `preserveResourcesOnDeletion` and `applicationsSync` limit what the ApplicationSet controller deletes or changes.

## Key terms

- **ApplicationSet**: a resource that generates Applications from a template and generators.
- **Generator**: a source of parameter sets, such as a list, clusters or Git folders.
- **Template**: the Application spec with placeholders.
- **Preview environment**: a short-lived deployment of a pull request for testing.
