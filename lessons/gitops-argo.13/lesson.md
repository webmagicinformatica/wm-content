# The reconciliation loop: polling, webhooks, caching and timeouts

You push a commit, open the Argo CD UI, and the app still says Synced at the old revision. A minute later it changes. Nothing is broken: Argo CD simply hasn't looked yet. Knowing when Argo CD looks at Git, what it caches and what makes it look sooner helps you explain those delays, speed them up, and keep a large installation from doing work it doesn't need.

## What one reconciliation does

For each Application, the application controller runs the same loop:

1. **Refresh**: find the latest commit for the target revision and get the desired manifests for it from the repo server.
2. **Compare**: diff the desired manifests against the live objects and set the sync status and health status.
3. **Sync**, only if automated sync is on and the app is OutOfSync.

Three things start a refresh: the timer, a Git webhook, and a person or tool asking for one (the **Refresh** button, `argocd app get --refresh`, or the `argocd.argoproj.io/refresh` annotation).

## The timer: polling

The controller refreshes every Application on a timer set by `timeout.reconciliation` in the `argocd-cm` ConfigMap. The default is `120s`, plus a random jitter of up to `60s` (`timeout.reconciliation.jitter`). So without a webhook, Argo CD notices a new commit within about three minutes. The jitter spreads the refreshes out, so hundreds of apps don't all ask the repo server at the same moment.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-cm
  namespace: argocd
data:
  timeout.reconciliation: 120s
  timeout.reconciliation.jitter: 60s
```

After you change these keys, restart the application controller and the repo server. Setting `timeout.reconciliation` to `0` turns polling off, which is not recommended: if a webhook is lost, nothing would notice the change.

## Webhooks: react at once

A Git webhook makes the Git provider tell Argo CD about a push straight away. You add a webhook in GitHub, GitLab, Bitbucket and others that points at `https://<your-argocd-host>/api/webhook`, and store the shared secret in the `argocd-secret` Secret (for GitHub, the key is `webhook.github.secret`). Argo CD then refreshes the Applications that use that repository and branch immediately. Polling still runs as a safety net, and many teams lengthen the timer once webhooks work.

## Caching: refresh and hard refresh

Rendering manifests can be slow, especially for large Helm charts. The repo server therefore caches the rendered manifests, keyed by the commit SHA and the Application's source settings. A new commit means a new key, so a normal refresh is cheap when nothing changed.

| | Refresh | Hard refresh |
|---|---|---|
| What it does | Checks Git for a new commit and compares again | Also throws away the cached manifests and renders again |
| When to use it | Normal use | The output can change without a new commit, for example a Helm chart dependency or a plugin that reads outside data |
| CLI | `argocd app get my-app --refresh` | `argocd app get my-app --hard-refresh` |

## Monorepos: manifest-generate-paths

In a monorepo, every commit changes the SHA, so every Application in it would re-render, even if its folder didn't change. The `argocd.argoproj.io/manifest-generate-paths` annotation lists the paths an Application depends on (separated by semicolons; `.` means the Application's own path). If a new commit doesn't touch those paths, Argo CD keeps the cached manifests and skips the work. It works with webhooks and with polling.

## Worked example

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: billing
  namespace: argocd
  annotations:
    argocd.argoproj.io/manifest-generate-paths: .;../shared
spec:
  project: default
  source:
    repoURL: https://github.com/my-org/platform.git
    targetRevision: main
    path: apps/billing
  destination:
    server: https://kubernetes.default.svc
    namespace: billing
```

A commit that changes only `apps/search` leaves `billing` alone. A commit to `apps/billing` or `apps/shared` makes Argo CD render `billing` again. With a GitHub webhook set up, that happens seconds after the push instead of within three minutes.

## Self-heal timing

With `selfHeal: true`, the controller syncs again when the live state drifts from Git. It doesn't do this in a tight loop: it waits a short timeout between self-heal attempts, and backs off when attempts keep repeating. The timing is set by flags on the application controller; check the current documentation for their names and defaults. If an app syncs over and over, look for another controller that changes the same field, such as an autoscaler setting `replicas`. The fix is usually an `ignoreDifferences` rule, not a different timeout.

## Scaling the controller

One application controller handles every cluster by default. With many clusters, run more replicas of the `argocd-application-controller` StatefulSet and set `ARGOCD_CONTROLLER_REPLICAS` to the same number. The clusters are then split into **shards**, and each replica reconciles only the clusters in its shard.

## Try it

1. Pick an app with manual sync, push a commit that changes it, and run `argocd app get my-app` at once. It may still show the old revision.
2. Run `argocd app get my-app --refresh`. It now shows OutOfSync with the new revision.
3. Run `argocd app get my-app --hard-refresh` and notice it takes a little longer, because the manifests are rendered again.
4. Revert your commit and push, so the app matches Git again.

## Exam tips

- Argo CD polls Git about every three minutes by default: `timeout.reconciliation` of 120 seconds plus up to 60 seconds of jitter.
- A Git webhook to `/api/webhook` makes Argo CD refresh at once on a push; polling remains as a backup.
- A hard refresh also clears the repo server's manifest cache; a normal refresh doesn't.
- `argocd.argoproj.io/manifest-generate-paths` stops unrelated monorepo commits from re-rendering an app.
- Constant self-heal syncs usually mean a missing `ignoreDifferences`.

## Key terms

- **Reconciliation**: refresh, compare and, when automated, sync.
- **Jitter**: a random delay added to spread refreshes out.
- **Webhook**: an HTTP call from the Git provider when something is pushed.
- **Hard refresh**: a refresh that also regenerates the cached manifests.
- **Shard**: the share of clusters one application controller replica handles.
