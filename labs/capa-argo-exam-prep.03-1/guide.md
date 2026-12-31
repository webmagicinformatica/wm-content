# Lab: Turn on automated sync, prune and self-heal

**Goal:** see the difference between manual sync and automated sync, then watch prune delete a resource that left Git and self-heal undo a change made in the cluster.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 15 minutes. Free.

**Before you start:** continue from the guestbook lab: the `guestbook` Application in project `lab`, your `guestbook-app.yaml` file, and your clone of your fork (`argocd-example-apps`). Start the port-forward again in a second terminal if it isn't running, and log in if the CLI asks you to:

```bash
kubectl port-forward svc/argocd-server -n argocd 8080:443
argocd login localhost:8080 --insecure
```

In the steps, `my-user` is your GitHub user name.

## Sync a change by hand

1. In your clone, open `guestbook/guestbook-ui-deployment.yaml` and change `replicas: 1` to `replicas: 2`. Commit and push:

   ```bash
   cd argocd-example-apps
   git pull
   git add guestbook/guestbook-ui-deployment.yaml
   git commit -m "Scale guestbook-ui to 2 replicas"
   git push
   ```

2. Ask Argo CD to compare at once instead of waiting for the next poll (about three minutes):

   ```bash
   argocd app get guestbook --refresh
   ```

   The output shows `Sync Status: OutOfSync`, and the Deployment row is `OutOfSync`. Nothing changes in the cluster yet, because the app uses manual sync. In the UI, the same refresh is the **Refresh** button on the app page.

3. Sync it by hand:

   ```bash
   argocd app sync guestbook
   kubectl get deployment guestbook-ui -n guestbook
   ```

   The Deployment shows `READY 2/2` once the second pod is running.

## Turn on automated sync

4. Open `guestbook-app.yaml` and add a `syncPolicy` block at the end of `spec`. The whole file now looks like this:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Application
   metadata:
     name: guestbook
     namespace: argocd
     finalizers:
       - resources-finalizer.argocd.argoproj.io
   spec:
     project: lab
     source:
       repoURL: https://github.com/my-user/argocd-example-apps.git
       targetRevision: HEAD
       path: guestbook
     destination:
       server: https://kubernetes.default.svc
       namespace: guestbook
     syncPolicy:
       automated:
         prune: true
         selfHeal: true
   ```

5. Apply it and check the policy:

   ```bash
   kubectl apply -f guestbook-app.yaml
   argocd app get guestbook
   ```

   The output shows `Sync Policy: Automated (Prune)`. In the UI, open the app, select **Details**, and look at **Sync Policy**: automated sync is enabled, with **Prune Resources** and **Self Heal** turned on.

   CLI fallback: `argocd app set guestbook --sync-policy automated --auto-prune --self-heal`. Prefer the file, so the YAML stays the source of truth.

## Watch self-heal

6. Change the live Deployment behind Argo CD's back:

   ```bash
   kubectl scale deployment guestbook-ui -n guestbook --replicas=4
   kubectl get deployment guestbook-ui -n guestbook -w
   ```

   For a few seconds you see 4 replicas. Then Argo CD detects the drift and syncs again, and the count goes back to 2, the value in Git. Press **Ctrl+C** to stop watching. On the app page, select **Sync Status** to see the last operation: it was started by automation and synced only the Deployment.

## Watch prune

7. Delete the Service manifest from Git:

   ```bash
   git rm guestbook/guestbook-ui-svc.yaml
   git commit -m "Remove the guestbook-ui Service"
   git push
   argocd app get guestbook --refresh
   ```

8. Within a few seconds of the refresh (or about three minutes without it), automated sync runs with prune:

   ```bash
   kubectl get service -n guestbook
   ```

   Expected output: `No resources found in guestbook namespace.` The Service is gone from the resource tree in the UI too. Without `prune: true`, it would still be running and the app would stay OutOfSync.

## Restore the Service and read the history

9. Bring the file back from the previous commit and push:

   ```bash
   git revert --no-edit HEAD
   git push
   argocd app get guestbook --refresh
   ```

10. Check that the Service is back, then list the history:

    ```bash
    kubectl get service guestbook-ui -n guestbook
    argocd app history guestbook
    ```

    The history table has one row per sync, each with an `ID`, a date and the Git revision. You should see several rows: the syncs from the guestbook lab, your manual sync, the prune sync and the restore sync. The self-heal sync isn't listed, because it synced only the drifted resource and Argo CD doesn't record a partial sync in history.

    Note: `argocd app rollback guestbook <ID>` is rejected now, because automated sync is on.

## Check your work

You are done when:

- A manual `kubectl scale` was reverted to 2 replicas within a minute or two.
- `kubectl get service guestbook-ui -n guestbook` shows the Service again after the restore.
- `argocd app history guestbook` lists several revisions.
- `argocd app get guestbook` shows `Sync Status: Synced` and `Health Status: Healthy`.

If a change isn't picked up, run `argocd app get guestbook --refresh` again and check that `git push` went to your fork.

## Clean up

Keep the guestbook app and leave automated sync on, with prune and self-heal: the next lab uses it. Keep your updated `guestbook-app.yaml`. Stop the port-forward with **Ctrl+C** when you are done for now.
