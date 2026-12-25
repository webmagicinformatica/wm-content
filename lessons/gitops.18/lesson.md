# Sync windows and change control in production

It is three in the morning. A developer merges a small change to a production values file, automated sync applies it at once, and nobody on call knows anything has changed until the alerts start. Your organisation has a rule that production changes happen only during the Tuesday change slot, and nothing at all during the end-of-year freeze. Git reviews decide **what** may change. Sync windows decide **when** Argo CD may apply it.

A sync window is like a loading dock's opening hours: deliveries are only accepted when the door is open, unless the manager signs for an urgent one.

## What a sync window is

Sync windows are defined on an **AppProject**, in `spec.syncWindows`. Each window has:

- `kind`: `allow` or `deny`.
- `schedule`: when the window opens, as a cron expression.
- `duration`: how long it stays open, such as `3h` or `30m`.
- `timeZone`: the time zone for the schedule, such as `Europe/London`. Without it, the schedule is read in UTC.
- What it applies to: `applications`, `namespaces` and `clusters`, each a list of names or patterns such as `*` or `prod-*`.
- `manualSync`: whether people may still sync by hand while the window blocks syncs.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: shop
  namespace: argocd
spec:
  syncWindows:
    - kind: allow
      schedule: "0 9 * * 2"        # Tuesdays at 09:00
      duration: 3h
      timeZone: Europe/London
      applications: ["*-prod"]
    - kind: deny
      schedule: "0 0 20 12 *"      # 20 December at midnight
      duration: 336h                # two weeks
      timeZone: Europe/London
      applications: ["*"]
      manualSync: true
```

## The rules

- **No windows** match an application: it may sync at any time.
- **Allow windows** match it: it may sync only while one of them is active.
- **Deny windows** match it: it may not sync while one is active.
- **Deny wins over allow.** When an allow and a deny window are both active, syncs are blocked.
- **manualSync: true** lets an operator press Sync, or run `argocd app sync`, while the window blocks syncs. Automated sync still waits. This is how you ship an urgent hotfix during a freeze without removing the freeze.

## What a window blocks, and what it doesn't

A window blocks **sync operations**: automated syncs always, and manual syncs too unless `manualSync` is true. It does **not** stop Argo CD from fetching Git and comparing. During a deny window, the application still shows **OutOfSync** when Git changes, and drift is still detected. When the window closes, automated sync applies whatever Git says at that moment.

That means a change merged during a freeze isn't lost: it waits. If you don't want it to go out when the freeze ends, don't merge it.

## Seeing the windows

- `argocd proj windows list shop` lists the project's windows and whether each is active.
- In the UI, the application's sync status panel shows when a window is blocking syncs, and the project's page lists its windows.
- You can add windows from the CLI too, for example `argocd proj windows add shop --kind deny --schedule "0 22 * * *" --duration 8h --applications "*"`, but in a GitOps setup the AppProject should come from Git, so change the YAML instead.
- Argo CD 3.7, in release candidate as of December 2026, adds metrics for sync windows, so you can alert on syncs held by a window. Check the current documentation before you rely on them.

## Change control in Git

Sync windows control timing. The rest of change control lives in Git, where it is visible and reviewable:

- **Branch protection** on the main branch: changes only through pull requests, with required checks.
- **Required reviews**, and **CODEOWNERS** that make the production approvers review any change under the production folders.
- The **pull request is the change record**: who asked, who approved, what changed, and when it merged. Link it from your change ticket instead of copying details.

Together they answer an auditor's questions: who approved this change, and when was it allowed to reach production?

## Common patterns

| Need | Window |
|---|---|
| Weekly change slot | An `allow` window on production apps, for example Tuesdays 09:00 to 12:00 |
| Release freeze | A `deny` window over the freeze dates, with `manualSync: true` for hotfixes |
| Quiet nights | A daily `deny` window for production at night |
| Maintenance | A `deny` window on one cluster while it is upgraded |

Keep development and staging outside these windows, so teams can keep testing during a freeze.

## Worked example

The shop team's AppProject has the Tuesday allow window and the December deny window from the YAML above. On a Monday night, a developer merges a change to `apps/shop/overlays/prod`. Argo CD shows `shop-prod` as OutOfSync but doesn't sync. On Tuesday at 09:00 the allow window opens and automated sync applies it. During the freeze, a security fix is approved: an operator syncs `shop-prod` by hand, which `manualSync: true` permits, and the pull request records the approval.

## Try it

1. In a test project, add a `deny` window with schedule `"* * * * *"` and duration `1h` for all applications.
2. Run `argocd proj windows list <project>` and confirm the window is active.
3. Change something in Git for an application in that project and watch it stay OutOfSync.
4. Try `argocd app sync <app>`: it is refused. Add `manualSync: true` to the window and try again.
5. Clean up: remove the window from the project.

## Common mistakes

- Expecting a deny window to stop drift detection; it only stops syncs.
- Adding an allow window and forgetting that every other hour is now closed.
- Forgetting `timeZone`, so the window opens at the wrong local time.
- Merging risky changes during a freeze, so they all go out when it ends.

## Key terms

- **Sync window:** a scheduled period that allows or denies syncs for chosen applications.
- **manualSync:** a window setting that lets people sync by hand while it blocks syncs.
- **Change freeze:** a period when no routine changes reach production.
- **CODEOWNERS:** a file naming who must review changes to which paths.
