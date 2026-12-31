# Lab: Bootstrap with app of apps

**Goal:** create one root Application that deploys three child Applications from your fork, then see what happens to a child you remove from Git, first without and then with prune on the root.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop, Docker Engine or a GitHub Codespace). About 15 minutes. Free.

## Before you start

Continue with the `argo-lab` cluster, Argo CD, the port-forward to `localhost:8080` and the clone of your fork from the earlier labs. Make sure you are logged in (`argocd login localhost:8080 --insecure --username admin`) and that your clone is up to date (`git pull`).

The `guestbook` Application from the sync labs may still run in the `guestbook` namespace. To keep the two apart, the children in this lab deploy to namespaces that start with `aoa-`.

## Read the apps chart and point it at your fork

1. In your clone, open the `apps` folder. It is a Helm chart:
   - `apps/Chart.yaml`: the chart's name and version.
   - `apps/templates/applications.yaml`: a template that loops over `.Values.applications` and writes one `Application` per entry. Each one is named `example.<name>`, lives in the `argocd` namespace, has the `resources-finalizer.argocd.argoproj.io` finalizer, the `CreateNamespace=true` sync option and automated sync with `prune` and `selfHeal`. Its destination namespace is `destination.namespace` from the entry, or else the entry's name.
   - `apps/values.yaml`: `config.spec.source.repoURL`, `targetRevision`, the destination server and the `applications` list.
2. Replace the whole of `apps/values.yaml` with this, putting your GitHub user name in `repoURL`:
   ```yaml
   config:
     spec:
       destination:
         server: https://kubernetes.default.svc
       source:
         repoURL: https://github.com/YOUR-USER/argocd-example-apps
         targetRevision: master

   applications:
     - name: guestbook
       destination:
         namespace: aoa-guestbook
     - name: helm-guestbook
       destination:
         namespace: aoa-helm-guestbook
       tool:
         helm:
           releaseName: helm-guestbook
     - name: kustomize-guestbook
       destination:
         namespace: aoa-kustomize-guestbook
   ```
   You keep only three of the upstream entries. The others need plugins or extra projects that your lab doesn't have.
3. Check the rendering locally if you have Helm installed: `helm template apps` prints three `Application` manifests.
4. Commit and push:
   ```bash
   git add apps/values.yaml
   git commit -m "app of apps: three children from my fork"
   git push
   ```
   You can also make this edit in the GitHub web editor: open `apps/values.yaml` in your fork, click the pencil icon, paste, and click **Commit changes**.

## Create the root Application

5. In the UI at https://localhost:8080, go to **Applications** and click **+ New App**:
   - **General**: Application Name `root`; Project Name `default`; Sync Policy `Automatic`. Leave **Prune Resources** and **Self Heal** unticked.
   - **Source**: Repository URL your fork's address; Revision `HEAD`; Path `apps`.
   - **Destination**: Cluster URL `https://kubernetes.default.svc`; Namespace `argocd`.
6. Click **Create**.

   YAML fallback: save this as `root-app.yaml` with your fork in `repoURL`, and run `kubectl apply -f root-app.yaml`.
   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Application
   metadata:
     name: root
     namespace: argocd
   spec:
     project: default
     source:
       repoURL: https://github.com/YOUR-USER/argocd-example-apps.git
       targetRevision: HEAD
       path: apps
     destination:
       server: https://kubernetes.default.svc
       namespace: argocd
     syncPolicy:
       automated: {}
   ```

## Watch the children appear

7. Open the `root` tile. Its resource tree shows three Application resources: `example.guestbook`, `example.helm-guestbook` and `example.kustomize-guestbook`.
8. Go back to **Applications**. Three new tiles appear. Each child has its own automated sync, so they sync themselves within a minute or two. To hurry one, open it and click **Sync**, then **Synchronize**.
9. List them:
   ```bash
   argocd app list
   ```
   You see `root` and the three `example.*` apps, all **Synced** and, after a moment, **Healthy**. Check one workload with `kubectl get deploy -n aoa-guestbook`.

## Remove a child, without and with prune

10. In your clone, delete the `kustomize-guestbook` entry (its three lines) from the `applications` list in `apps/values.yaml`. Commit and push:
    ```bash
    git commit -am "remove kustomize-guestbook child"
    git push
    ```
11. Open `root` and click **Refresh** (otherwise Argo CD notices the commit within about three minutes). The root turns **OutOfSync**, and `example.kustomize-guestbook` is marked as needing pruning. It is not deleted: automated sync skips a sync whose only change is a deletion when prune is off. The child app and its Deployment keep running:
    ```bash
    argocd app get root
    kubectl get deploy -n aoa-kustomize-guestbook
    ```
12. Turn on prune for the root. In the UI: open `root`, click **Details**, and under **Sync Policy** click **Enable** for **Prune Resources**. Or run:
    ```bash
    argocd app set root --auto-prune
    ```
13. Within about three minutes the root syncs again (run `argocd app sync root --prune` if you don't want to wait) and deletes the `example.kustomize-guestbook` Application. Because the child has the resources finalizer, its Deployment and Service go too:
    ```bash
    argocd app list
    kubectl get all -n aoa-kustomize-guestbook
    ```
    `argocd app list` no longer shows the child, and the namespace holds no resources (Argo CD doesn't delete namespaces it created with `CreateNamespace=true`).

## Check your work

- `argocd app list` showed `root` with its three `example.*` children, all Synced.
- With prune off, the removed child kept running and the root showed OutOfSync.
- With prune on, the removed child's Application and workload were deleted.

## Clean up

The next lab doesn't need these apps.

1. Delete the root with a cascading delete (the default):
   ```bash
   argocd app delete root --yes
   ```
   This deletes the child Applications, and their finalizers delete their workloads.
2. Confirm the children are gone: `argocd app list` shows neither `root` nor any `example.*` app (deletion can take a few seconds).
3. Delete the namespaces the children created, and confirm they are gone:
   ```bash
   kubectl delete namespace aoa-guestbook aoa-helm-guestbook aoa-kustomize-guestbook
   kubectl get namespaces
   ```
4. Keep your fork as it is, with the edited `apps/values.yaml`; it doesn't affect the next labs.
