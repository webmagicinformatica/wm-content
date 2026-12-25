# Capstone: a GitOps platform for three environments

Picture a new team joining your company tomorrow. They get one Git repository and an empty cluster. By the end of the day they should have Argo CD running and managing itself, the platform add-ons installed, and their application running in dev, staging and production, with safe promotion, secrets that never appear in Git, and alerts when something breaks. Then someone deletes the cluster, and everything comes back from Git.

That is the capstone. It is the dress rehearsal: every part you have practised, on stage together.

## The brief

Build one Git repository that can **bootstrap a fresh cluster** into a complete platform:

- **Argo CD managing itself**, installed from a pinned version and upgraded through Git.
- **Platform add-ons**: Sealed Secrets or External Secrets Operator, and Argo Rollouts.
- **One application in three environments**: dev, staging and prod. In a practice setup these can be namespaces in one cluster; in a real company they are usually separate clusters.

## Structure

```text
gitops-config/
  bootstrap.sh                     # installs Argo CD, applies the root app
  clusters/
    lab/root.yaml                  # the root application
  argocd/
    install/                       # Argo CD itself (pinned manifest or Helm values)
    projects/                      # AppProjects: platform, shop
    applicationsets/               # one ApplicationSet for the app's environments
    platform/                      # Sealed Secrets or ESO, Argo Rollouts
  apps/
    shop/
      base/
      overlays/dev/
      overlays/staging/
      overlays/prod/
```

- The **root application** points at `argocd/`, so everything else is its child (the app-of-apps pattern).
- An **ApplicationSet** with a list or Git directory generator creates `shop-dev`, `shop-staging` and `shop-prod` from the three overlay folders.
- Each environment is a **folder**, not a branch. The difference between environments is small and visible: an image tag, replicas and a few settings.

## Delivery

- **CI** builds the image, tags it with an immutable tag (the commit SHA or a version), and pushes it to a registry.
- **Dev updates automatically**: CI (or Argo CD Image Updater) commits the new tag to `overlays/dev`, and automated sync deploys it.
- **Staging and prod are promoted by pull request**: copy the tested tag into the next overlay. The pull request is the record of who approved what.
- **Prod is protected**: either manual sync, or automated sync limited by a **sync window** (an allow window for the change slot), plus CODEOWNERS on `overlays/prod/`.

## Safety

- A **team project** (`shop`) that allows only the app's repository and its three namespaces, with an RBAC role for the team that can sync but not change the project.
- **Secrets** as SealedSecrets or ExternalSecrets, never plain Secrets. Back up the sealing keys (or document the store access) outside the cluster.
- **Canary releases in prod**: the prod overlay uses an Argo Rollouts `Rollout` with canary steps and an **AnalysisTemplate** that checks the error rate, so a bad release aborts itself.

## Operations

- **Notifications** on sync failures and degraded health, to a channel the team watches.
- A **custom health check** in Lua for any custom resource whose readiness matters, so sync waves wait correctly.
- A scheduled **export** of Argo CD's settings with `argocd admin export`, stored encrypted.

## The acceptance test

The capstone is finished when this works:

1. Export Argo CD and back up the sealing keys.
2. **Delete the cluster** completely.
3. Create a new cluster, restore the sealing keys, and run `bootstrap.sh`.
4. Wait. Every application should end **Synced and Healthy**, sealed secrets decrypted, without any manual `kubectl apply` other than the bootstrap.
5. Promote a release through dev, staging and prod by pull request on the rebuilt cluster.

Time step 3 and 4. That number is your recovery time, and it should only get shorter.

## Worked example

A `bootstrap.sh` can be short:

```bash
#!/usr/bin/env bash
set -euo pipefail
kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/manifests/install.yaml
kubectl wait -n argocd --for=condition=Available deployment --all --timeout=300s
kubectl -n argocd rollout status statefulset/argocd-application-controller --timeout=300s
kubectl apply -n argocd -f clusters/lab/root.yaml
```

After that, Argo CD reads `argocd/`, installs Sealed Secrets and Argo Rollouts, creates the projects and the ApplicationSet, and the ApplicationSet creates the three `shop` applications. Sync waves make sure the platform add-ons are healthy before the applications that need them.

## Try it

1. Draw your repository tree on paper before you move any files, and mark which folder each Argo CD object lives in.
2. List every secret the platform needs and where its key or store access is backed up.
3. Write the five acceptance-test steps as a checklist and run them in order.
4. Record how long the rebuild took and what, if anything, needed a manual step.
5. Clean up: delete the test cluster and the local key backup when you've finished.

## Common mistakes

- Leaving one component outside the root app, so it doesn't come back after a rebuild.
- Forgetting the sealing keys, so the rebuilt cluster can't decrypt anything.
- Using mutable tags such as `latest`, so promotion doesn't promote a fixed version.
- Testing the rebuild once and never again.

## Key terms

- **Bootstrap:** the one manual step that installs Argo CD and applies the root app.
- **Root application:** the app whose children are every other Argo CD object.
- **Acceptance test:** the rebuild that proves everything comes from Git.
- **Immutable tag:** an image tag that always points at the same image.
