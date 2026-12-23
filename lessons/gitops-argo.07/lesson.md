# Manual and automated sync: prune, self-heal and allow-empty

You merge a change to your manifests on a Friday afternoon. An hour later it still isn't running. Nothing is broken: the application simply uses manual sync, and nobody pressed the button. On another team, someone deletes a file from Git and is surprised that the Service is still running in the cluster. Both surprises come from the sync policy, and both are easy to predict once you know the defaults.

## Manual sync: nothing happens until you ask

By default an Application has no automated sync policy. Argo CD still watches Git and the cluster, and it marks the app **OutOfSync** when they differ. But it changes nothing until someone syncs:

- in the UI, with the **Sync** button on the application, or
- with the CLI: `argocd app sync <name>`.

Manual sync suits production apps where a person must approve each change, and it is the safe default while you are learning.

## Automated sync

Add `syncPolicy.automated` and Argo CD syncs on its own whenever the desired state in Git differs from the live state.

```yaml
spec:
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
      allowEmpty: false
    retry:
      limit: 5
      backoff:
        duration: 5s
        factor: 2
        maxDuration: 3m
```

How quickly does it notice a new commit? Argo CD **polls** Git every 120 seconds, plus up to 60 seconds of random delay (jitter), so about **every three minutes** at most. The interval is the `timeout.reconciliation` setting in the `argocd-cm` ConfigMap. If you configure a **webhook** from your Git provider to Argo CD, it refreshes **at once** when you push.

The same policy from the CLI:

```bash
argocd app set my-app --sync-policy automated --auto-prune --self-heal
```

## Prune: delete what was removed from Git

When you delete a manifest from Git, the matching object is still in the cluster. Argo CD marks it as needing pruning, and the app is OutOfSync.

- With `prune: false` (the **default**), automated sync will **not** delete it. This is a safety measure: a bad commit, or a wrong path, should not wipe out your workloads.
- With `prune: true`, automated sync deletes live resources that are no longer in Git.

With manual sync you can always prune on request: tick **Prune** in the sync dialog, or run `argocd app sync <name> --prune`.

## Self-heal: undo changes made in the cluster

Without self-heal, automated sync reacts only to changes in **Git**. If someone runs `kubectl edit` or `kubectl scale` on a live object, the app turns OutOfSync, and stays that way.

With `selfHeal: true`, Argo CD also syncs when the **live state drifts** from Git. It puts the object back, after a short delay (five seconds by default). Self-heal is **off by default**, and it only works together with automated sync.

## Allow-empty: protection against an empty app

With automated sync and prune, Argo CD refuses a sync that would leave the application with **no resources at all**. That usually means a mistake, such as a wrong path or a deleted folder. If an empty app is really what you want, set `allowEmpty: true`.

## Each commit is synced once

Automated sync has some rules worth knowing:

- It only syncs an app that is **OutOfSync**.
- It tries **one sync per commit** (and set of parameters). If the last sync of that commit already succeeded, it doesn't sync it again, unless self-heal finds drift.
- If the sync of a commit **fails**, automated sync does not start a fresh sync for that same commit. The **retry policy** decides how many times the failed operation is retried. Set `syncPolicy.retry` with a `limit` and a `backoff` (`duration`, `factor`, `maxDuration`). In current versions, an automated sync without a `retry` field is retried 5 times by default; the `application.sync.retry.limit` setting in `argocd-cm` changes that default. Check the current documentation for your version.
- After that, you fix the problem with a **new commit**, or sync by hand.

## Rollback

`argocd app history <name>` lists the revisions that were synced, each with an ID. `argocd app rollback <name> <id>` syncs the app back to one of them.

A rollback is **rejected while automated sync is on**, because the next automated sync would just deploy the newer commit again. Turn automated sync off first, roll back, fix Git, then turn it back on. Recent versions also offer an opt-in "rollback-aware" automated sync; check the current documentation if you need it.

## Worked example: one timeline, three events

| Event | Manual sync | Automated | Automated + prune | Automated + prune + selfHeal |
|---|---|---|---|---|
| New commit changes replicas | OutOfSync until you sync | Applied within about 3 minutes | Applied | Applied |
| Someone runs `kubectl scale` | OutOfSync | OutOfSync, not changed | OutOfSync, not changed | Put back in seconds |
| A Service file is deleted from Git | OutOfSync | Service stays (needs pruning) | Service deleted | Service deleted |

## Try it

1. Pick an application that uses manual sync and run `argocd app set <name> --sync-policy automated`.
2. Change a value in Git, push, and run `argocd app get <name> --refresh` to see it sync without a click.
3. Run `kubectl scale` on one of its Deployments. It stays OutOfSync. Now run `argocd app set <name> --self-heal` and watch the replica count go back.
4. Clean up: if you want manual sync back, run `argocd app set <name> --sync-policy none`.

## Exam tips

- Automated sync, `prune` and `selfHeal` are separate switches. `prune` and `selfHeal` are both **off by default**.
- The default polling interval is about three minutes (120 seconds plus jitter); a webhook makes it immediate.
- `selfHeal` reverts changes made in the cluster. `prune` deletes resources removed from Git. Don't mix them up.
- A rollback isn't allowed while automated sync is on.
- `allowEmpty` lets an automated sync with prune leave the app with zero resources.

## Key terms

- **Sync policy**: the `spec.syncPolicy` block that controls automated sync, retries and sync options.
- **Prune**: deleting live resources that are no longer in Git.
- **Self-heal**: syncing again when the live state drifts from Git.
- **Drift**: a difference between the live state and Git caused by a change in the cluster.
- **Retry policy**: how many times, and how far apart, a failed sync is retried.
