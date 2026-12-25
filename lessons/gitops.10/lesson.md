# Rendered manifests and the Source Hydrator

A reviewer approves a one-line change to a shared Kustomize base: a new label. After the merge, Argo CD shows that forty resources in three environments changed, including a Deployment's selector that can't be changed in place. The pull request showed one line; the cluster got forty changes. The problem is that people review **templates**, while the cluster receives **rendered output**. The rendered-manifests pattern, and Argo CD's **Source Hydrator**, put the rendered output in front of reviewers.

## Dry and hydrated

- **Dry** source: what people write. Helm charts with values, Kustomize bases and overlays. Short and reusable ("don't repeat yourself").
- **Hydrated** manifests: what the cluster gets. Plain YAML, one file or folder per environment, with every value filled in.

In the usual setup Argo CD hydrates on the fly: the repo server renders the dry source each time it compares. Nobody sees the hydrated result in a pull request.

## The rendered-manifests pattern

Render the templates and **commit the plain YAML** too:

- Reviewers see the exact change to every resource in the pull request.
- Argo CD syncs plain YAML, so rendering tools and their versions can't change the output unexpectedly at sync time.
- `git diff` between environments shows real differences.

The cost is more files, and something must render and commit reliably on every change. Teams have done this with CI jobs for years.

## The Source Hydrator

Argo CD's Source Hydrator automates the pattern. An Application gets `spec.sourceHydrator` instead of `spec.source`:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: shop-dev
  namespace: argocd
spec:
  project: default
  destination:
    server: https://kubernetes.default.svc
    namespace: shop-dev
  sourceHydrator:
    drySource:
      repoURL: https://github.com/my-org/gitops-config
      path: apps/shop/overlays/dev
      targetRevision: main
    syncSource:
      targetBranch: environments/dev
      path: shop
```

- **`drySource`**: where the templates are.
- **`syncSource`**: the branch and folder Argo CD writes the hydrated YAML to, and syncs from.
- **`hydrateTo`** (optional): write to a different branch first (for example `environments/dev-next`) so a promotion step or a pull request moves it into the sync branch.

On each new commit to the dry source, Argo CD renders it and commits the result to the sync branch, with a README that records which dry commit produced it.

## Requirements and limits

- A separate **commit server** component must run, and hydration is turned on with `hydrator.enabled: "true"` in `argocd-cmd-params-cm` (or an install manifest variant that includes it).
- It needs **push** credentials: a Secret labelled `argocd.argoproj.io/secret-type: repository-write`, kept separate from the read credentials.
- `syncSource.path` must be a **subfolder**, not the repository root (since 3.2).
- Since 3.3 it commits only when the rendered output really changes, and stores its state in a git note.
- It does not delete stale files when a path changes; clean up yourself.
- Git only: OCI repositories can't be a dry source or a destination.
- Never inject secrets during hydration: the output is committed. Use a secrets operator in the cluster instead.

**Maturity:** the Source Hydrator is **beta** since Argo CD 3.5, and signing hydrated commits is alpha (3.6). Check the current documentation before relying on it in production.

## GitOps Promoter

**GitOps Promoter**, an Argo Labs project, builds on hydrated branches: it promotes a hydrated change from one environment's branch to the next through pull requests, with checks between them. Argo CD 3.6 includes health checks for its resources.

## Worked example

A team switches `shop-dev` to the hydrator. A developer changes a label in the shared base and merges. The hydrator commits the new YAML to `environments/dev` under `shop/`. Before anything reaches staging, the hydrated diff in the staging pull request shows that the label is also added to the Deployment's selector, which is immutable. The team catches it before production.

## Try it

1. Take a Kustomize overlay you have and run `kubectl kustomize <overlay> > rendered/dev/manifest.yaml`.
2. Commit the rendered file, change the base, render again and look at the `git diff` of the rendered file.
3. Read the **Source Hydrator** page in the Argo CD user guide and note what your installation would need.
4. Clean up: delete the `rendered/` folder if you don't keep it.

## Common mistakes

- Pointing `syncSource.path` at the repository root.
- Using the same credentials for reading and pushing.
- Hydrating secrets into Git.
- Treating a beta feature as production-proven without testing it in your setup.

## Key terms

- **Dry source:** the templates people write (Helm, Kustomize).
- **Hydrated manifests:** the rendered plain YAML the cluster receives.
- **Rendered-manifests pattern:** committing rendered YAML so reviewers and Argo CD use it.
- **Commit server:** the Argo CD component that pushes hydrated commits.
