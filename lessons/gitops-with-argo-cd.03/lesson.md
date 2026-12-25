# Production checklist and where to go next

Before a plane takes off, the pilots read through a checklist. It is short, a little boring, and it is the reason the flight lands safely. A GitOps platform going into production deserves the same: a list you can walk through with your team in half an hour, with a clear yes or no for each item, and a plan for every no.

Use the checklist below on your own setup. Then choose your next step.

## 1. Argo CD itself

- [ ] Running a **supported minor version**. Only the latest three minor versions get patches; in December 2026 those are 3.6, 3.5 and 3.4.
- [ ] **Installed and upgraded from Git**: the version is pinned in a manifest or Helm values file, and upgrades are pull requests.
- [ ] Upgrades follow the **upgrading pages**, one minor version at a time, staging first.
- [ ] A scheduled, encrypted **export** (`argocd admin export`) and a **tested** recovery procedure.

## 2. Access

- [ ] **Single sign-on** through Dex or OIDC, with groups mapped to roles.
- [ ] The **admin account disabled** once SSO works.
- [ ] **Projects per team**, each limited to its repositories, destinations and resource kinds. The `default` project is not used for real work.
- [ ] **Least-privilege RBAC**: no `role:admin` by default, `policy.default` set on purpose, logs and exec only where needed.
- [ ] **Impersonation** turned on where several teams share clusters, so syncs run as limited service accounts.
- [ ] CI uses **project tokens with an expiry**, never a person's login.
- [ ] The API server is **not exposed** to the public internet.

## 3. Secrets

- [ ] **No plain Secrets in Git**, and a CI check that rejects them.
- [ ] Secrets come from **Sealed Secrets, SOPS or External Secrets Operator**, not from a plugin that injects values into rendered manifests.
- [ ] The **sealing keys** or the **store credentials** are backed up outside the cluster, and the restore has been tested.

## 4. Repository and delivery

- [ ] **Folders per environment** on one branch, with a shared base and small overlays.
- [ ] **Promotion by pull request**, with branch protection, required checks and CODEOWNERS for production folders.
- [ ] **Immutable image tags** (a commit SHA or a version), never `latest`.
- [ ] **Automated sync with self-heal** where appropriate (usually dev and staging; production too once the team trusts it), and **sync windows** where your change process needs them.
- [ ] Pruning is enabled deliberately, and important resources are protected from accidental deletion.

## 5. Releases and operations

- [ ] **Progressive delivery with analysis** (Argo Rollouts canary or blue-green with an AnalysisTemplate) for important services.
- [ ] **Notifications** on failed syncs and degraded health that reach the owning team.
- [ ] **Metrics and alerts** in Prometheus or your monitoring system, with `for:` durations, routed to people.
- [ ] **Custom health checks** for custom resources whose readiness matters.
- [ ] The team has practised the common **troubleshooting** steps.

Every "no" becomes a tracked task with an owner. Some will be quick, such as disabling the admin account; others, such as impersonation, need planning.

## Worked example

A team walks through the list for their platform. Most items are ticked. Three are not: the admin account is still enabled, the sealing key backup has never been restored, and production apps have no alert for Degraded health. They create three tasks, fix the admin account the same day, run a restore drill the following week on a test cluster, and add the alert with a 15-minute `for:` duration. A month later they run the checklist again, and it becomes a quarterly habit.

## Where to go next

**Certification.** The **Certified Argo Project Associate (CAPA)** exam from the CNCF and the Linux Foundation covers the four Argo projects: Argo CD, Argo Workflows, Argo Rollouts and Argo Events. You already know Argo CD and Argo Rollouts well; study Argo Workflows (running multi-step jobs and pipelines as Kubernetes resources) and Argo Events (event-driven triggers) to cover the rest. Check the exam page for the current curriculum, format and price.

**Other GitOps tools.** **Flux** is the other major CNCF GitOps project, with a different, more toolkit-like design; learning it will sharpen your understanding of the ideas both share. **Kargo** focuses on promotion between environments, on top of Argo CD.

**Platform engineering.** GitOps is one building block of an internal developer platform: self-service templates, golden paths, and portals that let teams create and run services without filing tickets. It is a natural next area once your GitOps foundation is solid.

## Try it

1. Copy the checklist into a document or an issue in your repository.
2. Walk through it with one other person and mark each item yes or no.
3. Turn every "no" into a task with an owner and a date.
4. Pick one next step: the CAPA curriculum, a Flux tutorial, or a platform engineering reading list.
5. Clean up: nothing to clean up, but put the next checklist review in your calendar.

## Common mistakes

- Treating the checklist as a one-off instead of a regular review.
- Ticking "backed up" for keys that have never been restored.
- Letting production stay on a minor version that no longer gets patches.

## Key terms

- **Production checklist:** a short list of yes or no checks run before and during production use.
- **CAPA:** the Certified Argo Project Associate exam, covering Argo CD, Workflows, Rollouts and Events.
- **Flux:** another CNCF GitOps tool.
- **Kargo:** a tool for promoting changes between environments, built on Argo CD.
- **Platform engineering:** building internal platforms that give developers self-service paths.
