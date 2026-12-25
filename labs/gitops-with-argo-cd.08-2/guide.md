# Lab: Sync windows: block production syncs outside a change slot

**Goal.** Put production behind a change calendar. You add a **deny** window that blocks syncs of `podinfo-prod` right now and an **allow** window for a later change slot, see the sync refused in the UI and the CLI, open an emergency exception with **manual sync**, and then remove the windows and confirm that syncs work again.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. Sync windows are a setting on the project; no cloud account and no cost. Time: about 20 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app get podinfo-prod | grep -E "Project|Sync Policy|Sync Status|Health Status"
```

`podinfo-prod` should be in project `default`, with sync policy `Manual` (your ApplicationSet leaves production on manual sync). If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. How sync windows decide

A **sync window** is a schedule on a project. Each window has:

- a **kind**: `allow` or `deny`;
- a **schedule** in cron format (minute, hour, day of month, month, day of week) that says when it *starts*, and a **duration** that says how long it stays open;
- what it applies to: application names, namespaces or clusters (wildcards allowed);
- a **time zone** for the schedule (UTC if you don't set one);
- options such as **manualSync**, which still lets a person sync by hand while the window blocks.

The rules, in short:

| Situation for an app | Result |
|---|---|
| No window matches it | Syncs whenever |
| An active **deny** window matches | Blocked (deny always wins) |
| **Allow** windows match, and one is active | Allowed |
| **Allow** windows match, and none is active | Blocked: outside the change slot |

That last row matters: an allow window does not just open a slot, it also closes everything outside it. You'll see it happen in step 5.

`podinfo-prod` is in the `default` project. `default` isn't defined in your repository (Argo CD creates it), so in this lab you manage its windows with the CLI. In a team setup, production would live in its own project in Git, with the windows in its YAML under `spec.syncWindows`.

## 2. Add a deny window now and an allow window later

Pick your time zone (an IANA name such as `Asia/Kolkata`, `Europe/London` or `America/New_York`) and work out the current hour in it:

```bash
TZ_NAME=Asia/Kolkata
NOW_HOUR=$(TZ=$TZ_NAME date +%H)
LATER_HOUR=$(( (10#$NOW_HOUR + 3) % 24 ))
echo "Now: $NOW_HOUR:00, change slot: $LATER_HOUR:00 ($TZ_NAME)"
```

`10#` makes the shell read hours like `08` as decimal numbers. Now add the two windows:

```bash
argocd proj windows add default \
  --kind deny \
  --schedule "0 $NOW_HOUR * * *" \
  --duration 2h \
  --applications podinfo-prod \
  --time-zone "$TZ_NAME"

argocd proj windows add default \
  --kind allow \
  --schedule "0 $LATER_HOUR * * *" \
  --duration 1h \
  --applications podinfo-prod \
  --time-zone "$TZ_NAME"

argocd proj windows list default
```

The deny window starts at the beginning of the current hour and lasts two hours, so it is open now whatever the minute. The list shows two rows:

- ID `0`, **STATUS** `Active`, **KIND** `deny`, your schedule, `2h`, `podinfo-prod`, **MANUALSYNC** `Disabled`, your time zone;
- ID `1`, **STATUS** `Inactive`, **KIND** `allow`, the later hour, `1h`.

Both windows only match `podinfo-prod`, so your other apps in `default` (`podinfo-dev`, `podinfo-staging` and the platform apps) keep syncing as before.

## 3. Try to sync production

Make production differ from Git, so a sync has something to do:

```bash
kubectl -n podinfo-prod scale deployment prod-podinfo --replicas=4
argocd app get podinfo-prod --refresh | grep -E "SyncWindow|Sync Status"
```

The app shows `SyncWindow: Sync Denied` and `Sync Status: OutOfSync`. Production has drifted, and with manual sync nothing fixes it until someone syncs.

From the CLI:

```bash
argocd app sync podinfo-prod
```

The command fails with `PermissionDenied desc = cannot sync: blocked by sync window`.

From the UI:

1. Open the **podinfo-prod** application. The summary at the top includes the app's sync window status, which now says that syncs are denied.
2. Click **Sync**, then **Synchronize**.
3. An error appears saying the sync is blocked by a sync window, and nothing is applied.

To see all the windows of the project in the UI, open **Settings > Projects > default**; the sync windows are listed on the project page with their kind, schedule and whether they're active.

## 4. Allow an emergency fix by hand

Suppose production needs a fix during the freeze. Rather than deleting the window, turn on **manualSync** for it. Automated syncs stay blocked, but a person can sync on purpose:

```bash
argocd proj windows enable-manual-sync default 0
argocd proj windows list default
```

Window `0` now shows **MANUALSYNC** `Enabled`. Sync again:

```bash
argocd app sync podinfo-prod | grep -E "Phase|Message"
kubectl -n podinfo-prod get deployment prod-podinfo
```

The sync ends `Phase: Succeeded`, and the Deployment is back to the replica count in Git. In a real team you would record who did this and why; the app's sync history in the UI shows who started it and when.

## 5. Remove the deny window

The freeze is over. Delete the deny window. Window IDs are positions in the list, so check them first:

```bash
argocd proj windows list default
argocd proj windows delete default 0
argocd proj windows list default
```

Only the allow window is left, and it is now ID `0`. Drift production again and try a sync:

```bash
kubectl -n podinfo-prod scale deployment prod-podinfo --replicas=4
argocd app get podinfo-prod --refresh | grep SyncWindow
argocd app sync podinfo-prod 2>&1 | tail -1
```

It is still blocked: `SyncWindow: Sync Denied` and `cannot sync: blocked by sync window`. That's the allow window at work. An allow window matches `podinfo-prod`, and it isn't active right now, so production may only sync inside the change slot. Remove it as well:

```bash
argocd proj windows delete default 0
argocd proj windows list default
argocd app get podinfo-prod --refresh | grep SyncWindow
argocd app sync podinfo-prod | grep -E "Phase|Message"
argocd app get podinfo-prod | grep -E "Sync Status|Health Status"
```

The list shows only its header row, the app shows `SyncWindow: Sync Allowed`, and the sync ends `Phase: Succeeded`. The app is `Synced` and `Healthy` with the replica count from Git.

## 6. Where windows belong in a real setup

- Put production in its own AppProject in Git and write its windows under `spec.syncWindows`, so changing the change calendar is itself a reviewed commit.
- Use deny windows for freezes (a release weekend, a holiday period) and allow windows for regular change slots.
- Keep `manualSync` off by default and turn it on only for a documented emergency.
- Look at the window option `syncOverrun` if a sync that started inside an allow window must be able to finish after the slot ends.

## Check your work

- While the deny window was active, `argocd proj windows list default` showed it `Active`, and both the CLI and the UI refused the sync with a sync-window error.
- With `manualSync` enabled on that window, `argocd app sync podinfo-prod` succeeded.
- After removing the deny window, the remaining allow window still blocked the sync outside its slot; after removing it too, `argocd app sync podinfo-prod` succeeded and the app is `Synced` and `Healthy`.

## Clean up

Make sure no sync windows are left on the project:

```bash
argocd proj windows list default
```

It should show only the header row; if a window remains, remove it with `argocd proj windows delete default <ID>`. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
