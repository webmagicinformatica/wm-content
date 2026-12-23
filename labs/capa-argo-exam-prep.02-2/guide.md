# Lab: Deploy the guestbook with an Application manifest

**Goal:** deploy the guestbook sample from your fork with a declarative Application, sync it, then move it into a project that allows only your fork and the `guestbook` namespace.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 15 minutes. Free.

**Before you start:** continue from the previous lab: Argo CD running in `argo-lab`, the port-forward to `localhost:8080` running in a second terminal, and the CLI logged in (`argocd app list` works). You also need your GitHub user name; in the steps it is `my-user`. Your fork of `argoproj/argocd-example-apps` must be public.

## Write the Application

1. In a working folder, create `guestbook-app.yaml`. Replace `my-user` with your GitHub user name:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Application
   metadata:
     name: guestbook
     namespace: argocd
     finalizers:
       - resources-finalizer.argocd.argoproj.io
   spec:
     project: default
     source:
       repoURL: https://github.com/my-user/argocd-example-apps.git
       targetRevision: HEAD
       path: guestbook
     destination:
       server: https://kubernetes.default.svc
       namespace: guestbook
   ```

   `HEAD` follows the latest commit on your fork's default branch. The `guestbook` folder holds two files: `guestbook-ui-deployment.yaml` and `guestbook-ui-svc.yaml`. The finalizer means that deleting the Application later also deletes the Deployment and Service.

## Create it and look at it

2. Create the target namespace and apply the Application:

   ```bash
   kubectl create namespace guestbook
   kubectl apply -f guestbook-app.yaml
   ```

   Expected output: `namespace/guestbook created` and `application.argoproj.io/guestbook created`.

3. In the UI at `https://localhost:8080`, open **Applications**. A **guestbook** tile appears with **OutOfSync** (yellow) and **Missing** health. Select the tile to open the resource tree: the `guestbook-ui` Service and Deployment are shown as missing from the cluster.

4. Check the same thing with the CLI:

   ```bash
   argocd app get guestbook
   ```

   Look for `Project: default`, `Sync Status: OutOfSync from HEAD` and `Health Status: Missing`. The table at the bottom lists the Service and the Deployment with status `OutOfSync`.

## Sync it

5. Sync from the CLI:

   ```bash
   argocd app sync guestbook
   ```

   The command waits for the operation and prints each resource with `Synced` and a message such as `service/guestbook-ui created`.

   UI fallback: on the app page select **Sync**, leave the defaults, then **Synchronize**.

6. Watch the resource tree in the UI. The Deployment, its ReplicaSet and the pod appear. Health shows **Progressing** while the image is pulled, then **Healthy**. You can also wait from the CLI:

   ```bash
   argocd app wait guestbook --health --timeout 300
   ```

## Put it in its own project

7. Create `lab-project.yaml`, again with your user name:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: AppProject
   metadata:
     name: lab
     namespace: argocd
   spec:
     description: Lab project for the guestbook
     sourceRepos:
       - https://github.com/my-user/argocd-example-apps.git
     destinations:
       - server: https://kubernetes.default.svc
         namespace: guestbook
   ```

   There is no `clusterResourceWhitelist`, so the project allows no cluster-scoped resources. The guestbook needs none, because you created the namespace yourself.

8. Apply it and check it:

   ```bash
   kubectl apply -f lab-project.yaml
   argocd proj get lab
   ```

   The output lists your fork under `Repositories:` and `https://kubernetes.default.svc,guestbook` under `Destinations:`. In the UI, the project is under **Settings > Projects > lab**.

9. Move the app: in `guestbook-app.yaml`, change `project: default` to `project: lab`, then apply it again:

   ```bash
   kubectl apply -f guestbook-app.yaml
   ```

   CLI fallback: `argocd app set guestbook --project lab`. Prefer the file, so that the YAML stays the source of truth.

10. Confirm the app still syncs inside the project:

    ```bash
    argocd app sync guestbook
    ```

    The sync succeeds. Optional: to see the fence, change `destination.namespace` in your file to `default`, apply it, and run `argocd app get guestbook`. An `InvalidSpecError` condition says that the destination server and namespace `default` do not match any of the allowed destinations in project `lab`. Change it back to `guestbook` and apply again.

## Check your work

Run:

```bash
argocd app get guestbook
kubectl get deployment guestbook-ui -n guestbook
```

You are done when:

- `argocd app get guestbook` shows `Project: lab`, `Sync Status: Synced` and `Health Status: Healthy`.
- `kubectl get deployment guestbook-ui -n guestbook` shows `READY 1/1`.

If health stays Progressing, run `kubectl get pods -n guestbook` and check that the image pull has finished.

## Clean up

Keep the guestbook application, the `guestbook` namespace and the `lab` project: the next section's labs build on them. Keep `guestbook-app.yaml` too, because you will edit it. Stop the port-forward with **Ctrl+C** when you are done for now.
