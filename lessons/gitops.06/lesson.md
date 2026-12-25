# Repository layouts: app repos, config repos, monorepos and folders per environment

A team starts with GitOps by dropping a few YAML files into the application's own repository. Six months later there are four services, three environments and two clusters. Every change to a replica count triggers a full build, a developer accidentally edits production while fixing staging, and nobody can say in one glance how staging differs from production. None of this is a tool problem. It is a repository layout problem, and it is much cheaper to get right early.

## Separate the code from the configuration

Two kinds of files are involved in a GitOps deployment:

- **Application source code**: the code, its tests and its Dockerfile. CI builds it into an image.
- **Deployment configuration**: the Kubernetes manifests, Helm values or Kustomize overlays that say which image runs where, with which settings. Argo CD reads these.

Many teams keep the deployment configuration in its **own repository** (a config repo or GitOps repo). The reasons are practical:

- A change to a replica count or a setting doesn't start a build and test run of the application.
- Access can differ: developers push code freely, while merges to production configuration need an approver.
- The history of the config repo is a clean record of every deployment.
- CI can commit a new image tag to the config repo without looping back into its own pipeline.

Keeping manifests next to the code also works for a small team with one service. When you do that, put them in a clear folder (such as `deploy/`) and filter CI so changes there don't trigger a build.

## Monorepo or polyrepo for configuration

| | One config repo for everything (monorepo) | One config repo per team or app (polyrepo) |
|---|---|---|
| Overview | Everything in one place, easy to search | Each team sees only its own |
| Access control | Needs folder rules (CODEOWNERS) | Repository permissions do it |
| Argo CD | One repository to cache; a push refreshes many apps, so use webhooks and the `argocd.argoproj.io/manifest-generate-paths` annotation | More repositories and credentials to manage |
| Shared changes | One pull request can change many apps | Changes across teams need several pull requests |

There is no single right answer. Small and medium organisations often start with one config repo; large ones usually split by team or by platform versus applications.

## Environments as folders, not branches

The recommended pattern is **one branch** (usually `main`) with **one folder per environment**:

```text
apps/
  shop/
    base/                 # what every environment shares
      deployment.yaml
      service.yaml
      kustomization.yaml
    overlays/
      dev/kustomization.yaml       # image tag, replicas, settings for dev
      staging/kustomization.yaml
      prod/kustomization.yaml
```

With Helm, the same idea is one chart and one values file per environment (`values-dev.yaml`, `values-prod.yaml`).

Why not a branch per environment (`dev`, `staging`, `prod` branches)? It looks natural, but it goes wrong over time:

- Long-lived branches **drift**. Changes merged to one and forgotten on another pile up.
- Promotion becomes merges and **cherry-picks**, and merge conflicts appear in files nobody meant to change.
- You can't see what differs between environments without comparing branches commit by commit.
- Environment-only settings (production replicas, staging URLs) get carried along by merges.

With folders, `diff -r overlays/staging overlays/prod` shows every difference, and promotion is a small, readable commit.

## A layout that scales

```text
gitops-config/
  apps/<app>/base/                    # shared manifests
  apps/<app>/overlays/<env>/          # per-environment differences
  clusters/<cluster>/                 # what each cluster runs (Applications or an ApplicationSet)
  argocd/                             # AppProjects, ApplicationSets, Argo CD settings
```

- `apps/` holds what is deployed.
- `clusters/` says where: the folder Argo CD's root application reads for each cluster.
- `argocd/` holds Argo CD's own configuration, so it is reviewed like everything else.

Keep each environment's difference **small and visible**: the image tag, replicas, resource requests, a few settings and hostnames. If overlays grow large, something that should be shared is being copied.

## Who can change production

Folders make access rules easy:

- **Branch protection** on `main`: changes only through pull requests, with required checks (render and validate manifests) and reviews.
- **CODEOWNERS**: `apps/*/overlays/prod/` owned by the people who approve production changes, so their review is required for those paths.

## Worked example

A team has two services, `shop` and `cart`, and three environments. Their config repo holds `apps/shop/{base,overlays/dev,overlays/staging,overlays/prod}`, the same for `cart`, `clusters/nonprod/` (dev and staging Applications) and `clusters/prod/`. A promotion of `shop` to production is a pull request that changes one line in `apps/shop/overlays/prod/kustomization.yaml`, and CODEOWNERS makes the production approvers review it.

## Try it

1. In any Git repository, create `apps/demo/base` with a Deployment and a `kustomization.yaml`.
2. Create `overlays/dev` and `overlays/prod`, each with a `kustomization.yaml` that uses `../../base` and sets a different `replicas` count.
3. Run `kubectl kustomize apps/demo/overlays/dev` and `kubectl kustomize apps/demo/overlays/prod` and compare the output.
4. Run `diff -r apps/demo/overlays/dev apps/demo/overlays/prod` to see the whole difference between the environments.
5. Clean up: delete the folders if you don't need them.

## Common mistakes

- Using a branch per environment and promoting with merges.
- Copying full manifests into every environment folder instead of a shared base.
- Letting the CI pipeline that builds the image also trigger on its own config commits, which makes a loop.
- Putting production behind the same review rules as dev.

## Key terms

- **Config repo (GitOps repo):** a repository that holds deployment configuration, not application code.
- **Monorepo / polyrepo:** one repository for everything, or one per team or application.
- **Overlay:** a Kustomize folder that changes a shared base for one environment.
- **CODEOWNERS:** a GitHub file that names who must review changes to which paths.
