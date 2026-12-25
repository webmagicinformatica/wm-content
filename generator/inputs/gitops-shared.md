# Shared GitOps lessons (wave 10: CB48 GitOps with Argo CD)

One lesson, one video, many courses (README "One lesson, many courses"). This file registers the GitOps keys so no
two sessions write the same lesson under different keys.

**Rule:** before writing a new GitOps or Argo CD lesson, look here, in `gitops-argo.*` and in `lessons/` on `main`.
If a key fits, list it in your course (with your own `exam` tags) instead of writing a new one. If you need one that
isn't here, take the next free number in the family, add a row here in the same pull request, and merge it to `main`
early. Shared lessons are written course-neutral: no course name, no "in this course", no exam domain names in the
script.

**Families and owners:**

| Family | Owner (writes it) | Scope |
|---|---|---|
| `gitops-argo.*` | CB9 Certified Argo Project Associate (CAPA) | GitOps principles, Argo CD core (architecture, install, Application, AppProject, sync, waves, diffing, Helm, Kustomize, reconciliation, app of apps, ApplicationSets, RBAC), Argo Rollouts (canary, blue-green, analysis) |
| `gitops.*` | CB48 GitOps with Argo CD | practitioner depth beyond `gitops-argo.*`: the lab, Argo CD 3.x changes, tracking and deletion, multi-source/OCI, plugins, repository layout, promotion, CI, Image Updater, Source Hydrator, ApplicationSets in depth, bootstrapping, secrets (Sealed Secrets, External Secrets Operator), SSO, hardening, sync windows, many clusters and the Agent, scaling, Argo CD with Rollouts, notifications, monitoring, Lua health checks, troubleshooting, upgrades and backups |

Reused as written by CB48 (not rewritten): `gitops-argo.01`–`.21`, `cloudnative.07` (Argo CD and Flux) and
`k8s-security.26` (Kubernetes Secrets). Platform Engineering and SRE (CB50) can list any `gitops.*` key below
(for example `.06` repository layouts, `.07` promotion, `.12` bootstrapping, `.13` secrets options, `.19` many clusters).

## Planned by CB48, written by the CB48 session

Checked against the current releases (25 Dec 2026): Argo CD 3.6.7 (3.7.0-rc1 out), Argo Rollouts 1.11.0, Argo CD
Image Updater 1.5.1, Argo CD Agent pre-1.0, Kubernetes 1.38.

| Key | Title | Minutes |
|---|---|---|
| `gitops.01` | A GitOps lab: kind, kubectl, Helm, the argocd CLI and a Git repository | 6 |
| `gitops.02` | Argo CD 3.x today: releases, support and what changed since 2.x | 6 |
| `gitops.03` | Resource tracking and deletion: what Argo CD owns, orphans and finalizers | 6 |
| `gitops.04` | Multiple sources and OCI: charts, values and manifests from more than one place | 7 |
| `gitops.05` | Config Management Plugins: rendering manifests with other tools | 6 |
| `gitops.06` | Repository layouts: app repos, config repos, monorepos and folders per environment | 7 |
| `gitops.07` | Promoting changes between environments with pull requests | 7 |
| `gitops.08` | Connecting CI to GitOps: build, push and update the manifest | 7 |
| `gitops.09` | Argo CD Image Updater: automatic image updates with the ImageUpdater resource | 7 |
| `gitops.10` | Rendered manifests and the Source Hydrator | 6 |
| `gitops.11` | ApplicationSets in depth: Go templates, pull request previews and progressive syncs | 7 |
| `gitops.12` | Bootstrapping a cluster and letting Argo CD manage itself | 6 |
| `gitops.13` | Secrets in GitOps: the options and the trade-offs | 6 |
| `gitops.14` | Sealed Secrets: encrypting Secrets that are safe to commit | 6 |
| `gitops.15` | External Secrets Operator: secrets from a store, defined in Git | 7 |
| `gitops.16` | Logging in: local users, SSO with Dex or OIDC, and API tokens | 6 |
| `gitops.17` | Hardening Argo CD: least privilege, impersonation, network and source integrity | 7 |
| `gitops.18` | Sync windows and change control in production | 5 |
| `gitops.19` | Managing many clusters: hub and spoke, cluster Secrets and the Argo CD Agent | 7 |
| `gitops.20` | Argo CD at scale: high availability, sharding and performance | 7 |
| `gitops.21` | Argo CD and Argo Rollouts together: health, resource actions and promotion | 6 |
| `gitops.22` | Argo CD notifications: triggers, templates and services | 6 |
| `gitops.23` | Monitoring Argo CD: metrics, dashboards and alerts | 6 |
| `gitops.24` | Custom health checks and resource actions with Lua | 6 |
| `gitops.25` | Troubleshooting Argo CD: OutOfSync loops, failed syncs and stuck deletions | 7 |
| `gitops.26` | Upgrading, backing up and recovering Argo CD | 6 |
