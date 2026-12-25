# Promoting changes between environments with pull requests

A new version of the shop service works in dev. Now it has to reach staging, and after a day of testing, production. Somebody asks: "Do I just run a sync in production?" In GitOps the answer is no. Promotion is a **change in Git**: the same version moves from one environment's folder to the next, one reviewed commit at a time.

## Promotion is a commit

With one folder per environment, each environment pins its own version:

```yaml
# apps/shop/overlays/staging/kustomization.yaml
resources:
  - ../../base
images:
  - name: ghcr.io/my-org/shop
    newTag: "4f2c9a1"        # the commit SHA the image was built from
```

Promoting to staging means changing `newTag` in the **staging** folder to the tag that dev already runs. Promoting to production is the same change in the **prod** folder. Each step is its own commit, so the history shows exactly when each environment received each version.

## Pull requests as the gate

Each promotion goes through a pull request:

- **Review:** the owners of that environment approve. With CODEOWNERS on `overlays/prod/`, production approvers are required automatically.
- **Required checks:** CI renders the overlay (`kubectl kustomize` or `helm template`), validates the manifests against the Kubernetes schemas, and can run policy checks before anyone merges.
- **A record:** the pull request links the change, the review and the discussion.

## What to promote, and what not to

Promote what should be identical everywhere:

- the **image tag or digest** (never `latest`),
- versioned configuration that belongs to the release.

Keep environment-only settings out of promotions: replica counts, resource sizes, hostnames, feature flags meant for one environment. If promoting means copying a whole file, environment differences get dragged along.

## Is the environment ready?

Before promoting from dev to staging, check that dev is really good:

- the application is **Synced** to the commit you expect and **Healthy**,
- tests and smoke checks passed,
- metrics and error rates look normal.

```bash
argocd app get shop-dev
argocd app wait shop-dev --health --sync --timeout 300
```

`argocd app wait` is handy in a pipeline: it blocks until the app is Synced and Healthy, or fails after the timeout.

## Automating promotion

Promotion can be fully manual (someone edits the file and opens a pull request) or automated:

- CI opens the promotion pull request when dev is healthy, and a person approves it.
- **Kargo** (from Akuity) and **GitOps Promoter** (an Argo Labs project) manage promotion pipelines on top of Argo CD: they watch what is healthy in each stage and open or apply the promotion change.

Whatever does the work, the result is still a commit in Git.

## Rolling back

A rollback is also a Git change: **`git revert`** the promotion commit and merge. Argo CD then syncs the previous version, and Git and the cluster agree.

`argocd app rollback` exists for emergencies, but it makes the cluster differ from Git. It needs automated sync to be off, and the next sync from Git undoes it. Use it only to buy time while the revert is merged.

## Sync policy per environment

| Environment | Typical sync policy |
|---|---|
| dev | automated, prune and self-heal |
| staging | automated, prune and self-heal |
| production | automated with self-heal, or manual sync after merge, often with sync windows |

Manual sync in production adds a second gate after the merge. Many teams start that way and move to automated sync once their checks are trusted.

## Worked example

1. CI builds `shop` from commit `4f2c9a1` and updates `overlays/dev`. Dev syncs automatically.
2. The pipeline runs `argocd app wait shop-dev --health --sync`, then opens a pull request that sets `newTag: "4f2c9a1"` in `overlays/staging`.
3. A tester approves and merges; staging syncs.
4. The next morning a release manager opens the production pull request; CODEOWNERS requires two approvals; after the merge, an operator syncs production during the change window.
5. An error spike appears; the operator reverts the production commit, and Argo CD returns production to the previous tag.

## Try it

1. In a repository with `overlays/dev` and `overlays/staging`, change the image tag in dev and commit.
2. Open a pull request that copies only that tag into `overlays/staging`.
3. Run `git diff main -- overlays/` in the branch to check that only one line changed.
4. Merge, then revert the merge commit with `git revert -m 1 <sha>`.
5. Clean up: delete the branch.

## Common mistakes

- Promoting by syncing a different branch or by running commands against production.
- Copying whole files between environments and carrying environment-only settings.
- Using `argocd app rollback` instead of reverting in Git, and then being surprised when the next sync undoes it.
- Promoting from an environment that is not yet Healthy.

## Key terms

- **Promotion:** moving a tested version from one environment to the next.
- **Image tag pinning:** each environment names the exact image version it runs.
- **`argocd app wait`:** waits until an application reaches the given sync and health state.
- **Kargo / GitOps Promoter:** tools that automate promotion between stages on top of Argo CD.
