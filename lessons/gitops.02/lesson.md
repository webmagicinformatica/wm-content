# Argo CD 3.x today: releases, support and what changed since 2.x

You inherit an Argo CD installation that has not been touched for a year. It still works, but a security advisory mentions versions you don't recognise, a blog post's YAML fails on your cluster, and a colleague says "that's not how RBAC works any more". Before you change anything, you need to know how Argo CD is released, which versions are supported, and what the 3.x releases changed.

## How Argo CD is released

- A new **minor version** (3.5, 3.6, 3.7) comes out about **every three months**. Each one starts as a release candidate (for example `v3.7.0-rc1`) for testing, then becomes generally available.
- **Patch releases** (3.6.6, 3.6.7) fix bugs and security issues and never contain breaking changes.
- The **latest three minor versions** get patches. In December 2026 that is **3.6, 3.5 and 3.4**; 3.7 is in release candidate. When 3.7 ships, 3.4 stops getting fixes.
- A **major version** (2 to 3) may break backward compatibility. Argo CD 3.0 arrived in 2025.

To see what you run:

```bash
argocd version            # client and server versions
kubectl -n argocd get deploy argocd-server \
  -o jsonpath='{.spec.template.spec.containers[0].image}'
```

## Argo CD 3.0: new defaults

Version 3.0 changed defaults that many older tutorials still assume:

| Area | Before 3.0 | Since 3.0 |
|---|---|---|
| Resource tracking | the `app.kubernetes.io/instance` label | the `argocd.argoproj.io/tracking-id` annotation |
| RBAC for `update` and `delete` | also covered an app's resources | apply only to the Application; grant `update/*` or `delete/*` for its resources |
| Logs | could be viewed without a logs permission | a `logs, get` permission is always required |
| Repositories | could be listed in `argocd-cm` | only as Secrets labelled `argocd.argoproj.io/secret-type: repository` |
| Noisy kinds | watched | `Endpoints`, `Lease` and similar high-churn kinds excluded by default; status-only updates ignored |
| Metrics | `argocd_app_sync_status`, `argocd_app_health_status` | removed; use the labels on `argocd_app_info` |

## 3.1 to 3.3

- **3.1:** OCI registries can be application sources (Helm charts and manifests stored as OCI artifacts); a new resource actions endpoint that accepts parameters.
- **3.2:** Source Hydrator paths must be subfolders, not the repository root; CronJob health now counts towards the application's health.
- **3.3:** the ApplicationSet CRD became too large for client-side apply, so installs and upgrades use **`kubectl apply --server-side --force-conflicts`**; PreDelete hooks; the Source Hydrator records its state in a git note.

## 3.4 to 3.6

- **3.4:** cluster versions are shown as `v1.x.y`; an application reports **Missing** only when all of its resources are missing.
- **3.5:** **Helm 4** is bundled (some charts render slightly differently after the upgrade); **Source Integrity** replaces the old GnuPG signature keys on projects; impersonation applies to every API operation; mutual TLS between components and the repo server is available as an opt-in.
- **3.6:** applications that use the `ServerSideApply=true` sync option use **Server-Side Diff**; rollback can be its own RBAC permission (`server.rbac.rollback.enforce.enable`); OpenTelemetry settings changed; the application controller uses noticeably less memory.

## How to read the upgrade notes

The documentation has an **"Upgrading"** page for every step (for example "3.5 to 3.6"). Before an upgrade:

1. Note your current version and the target.
2. Read **every** upgrading page in between, not just the last one.
3. In production, upgrade **one minor version at a time**, and run each in a test installation first.
4. After each step, check that no application changed sync or health status unexpectedly.

## Worked example: an old installation on 2.14

The installation you inherited runs 2.14, which no longer gets patches. The path is 2.14 to 3.0, then 3.0 to 3.1, and so on to 3.6. The 2.14 to 3.0 page warns that tracking moves to annotations, so apps that use `ApplyOutOfSyncOnly` may need one manual sync, and that RBAC policies granting `update` now need `update/*` if people edit resources. The 3.3 page says to switch the install to server-side apply. You note each of these in an upgrade plan before touching the cluster.

## Try it

1. Run `argocd version` against any Argo CD you can reach (or `argocd version --client`).
2. Open the Argo CD documentation, go to **Operator Manual > Upgrading**, and list the pages between your version and the latest.
3. Read the 2.14 to 3.0 page and write down which three changes would affect you most.
4. Clean up: nothing to delete.

## Common mistakes

- Following a pre-3.0 tutorial that adds repositories to `argocd-cm` or grants only `update` for resource edits.
- Upgrading with plain `kubectl apply` and hitting the ApplicationSet CRD size error.
- Jumping several minor versions in production without reading the notes in between.
- Staying on an unpatched minor version.

## Key terms

- **Minor version:** a release such as 3.6 that adds features and can need small workarounds.
- **Release candidate (RC):** a test build before a minor version is final.
- **Resource tracking:** how Argo CD marks which live resources belong to which application.
- **Server-side apply:** applying manifests so the API server merges fields and records field managers.
