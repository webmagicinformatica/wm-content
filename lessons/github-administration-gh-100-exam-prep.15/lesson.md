# Optimizing licenses and resources

Finance asks you to cut the GitHub bill without slowing anyone down. Cancelling features or banning workflows would save money and cost far more in lost time. The better approach is to remove waste: seats nobody uses, minutes spent on runs nobody needs, storage nobody reads. Each product has a few well-known levers.

## Licences

Every enterprise member, outside collaborator on a private or internal repository and pending invitation uses a licence.

- **Dormant users**: review the dormant users report (enterprise Compliance page on Enterprise Cloud; site admin on Enterprise Server) with managers, then remove people who left or no longer need access.
- **Outside collaborators**: remove stale ones from private and internal repositories; each one uses a licence.
- **Deprovision through SCIM**: when the identity provider removes or suspends someone, SCIM removes their access, so leavers stop using seats automatically. With Enterprise Managed Users this is the normal path.
- **Pending invitations**: cancel invitations nobody accepted; they use licences too.

## GitHub Advanced Security products

GitHub Secret Protection and GitHub Code Security on private and internal repositories are billed per **active committer**.

- **Target** the repositories that ship code to production or hold sensitive data first, using a security configuration applied to selected repositories, and check the estimated committer count before you apply it.
- **Turn features off or archive** repositories that are no longer developed, so they stop adding committers and alerts (check the current documentation for how archived repositories are counted).
- Remember that public repositories get these features free.

## GitHub Actions

| Lever | What it saves |
|---|---|
| Cache dependencies | Minutes spent downloading packages on every run |
| `concurrency` with `cancel-in-progress` | Minutes on runs made obsolete by a newer push |
| Smallest runner that works | Larger runners and Windows or macOS cost more per minute |
| `paths` filters | Runs for changes that do not affect the build, such as docs |
| Shorter artifact retention | Storage for artifacts nobody downloads |
| Self-hosted runners where cheaper | Hosted minutes, if you already run spare capacity; check the pricing page for any charges that apply |

```yaml
on:
  push:
    paths: ['src/**', 'package*.json']

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: npm
      - run: npm ci && npm run build
      - uses: actions/upload-artifact@v4
        with:
          name: dist
          path: dist
          retention-days: 5
```

This one workflow uses four levers: it runs only when source files change, cancels superseded runs on the same branch, caches npm packages and keeps its artifact for five days instead of the default.

At organization level, set the default artifact and log retention (**Settings > Actions > General**) to what you really need.

## GitHub Codespaces

Organization owners set Codespaces policies (**Settings > Codespaces > Policies**) for codespaces the organization pays for:

- a **maximum idle timeout**, so forgotten codespaces stop running (compute is billed only while running);
- a **maximum retention period**, so stopped codespaces are deleted (storage is billed until deletion);
- **allowed machine types**, so nobody leaves a large machine running for a small task;
- **prebuilds** only where start time matters, and in as few regions as needed, because prebuild storage is billed per region.

## GitHub Packages and Git LFS

- Delete old package versions you no longer need; a scheduled workflow can do this, for example with the `actions/delete-package-versions` action.
- Keep large binary files out of Git LFS when they belong in a package registry or artifact store, and review the biggest LFS users in the usage report.

## GitHub Copilot

Compare seat assignments with usage: the seat list shows each seat's last activity. Remove seats idle for weeks, and assign Copilot through teams so that leaving a team frees the seat.

## Worked example

A usage review shows the three biggest costs: idle licences, macOS minutes and codespace storage.

1. The dormant users report and stale outside collaborators free a group of seats.
2. The mobile team's workflow gets `paths` filters and `concurrency`, so it no longer runs for documentation changes or superseded pushes.
3. A Codespaces policy sets a short idle timeout and retention period.

Next month's usage report shows each line falling, and no team has lost a feature.

## Try it

1. Open a workflow in a repository you own and add the `concurrency` block shown above.
2. Push two commits quickly and watch the first run get cancelled.
3. Clean up: nothing to delete; keep the block if it suits the repository.

## Exam tips

- Dormant users, stale outside collaborators and pending invitations all use licences; SCIM deprovisioning removes leavers automatically.
- Advanced Security cost follows active committers; target repositories that ship code.
- Actions levers: cache, `concurrency` with `cancel-in-progress`, smaller runners, `paths` filters, shorter retention.
- Codespaces levers: idle timeout, retention period and allowed machine types in organization policies.

## Key terms

- **Active committer**: a person who pushed to a repository with an Advanced Security product enabled, counted for billing.
- **Superseded run**: a workflow run made obsolete by a newer push to the same branch.
- **Retention period**: how long artifacts, logs or stopped codespaces are kept before deletion.
- **Prebuild**: a codespace image prepared in advance so new codespaces start faster.
