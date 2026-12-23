# Lab: Generate one app per environment with an ApplicationSet

**Goal:** write one ApplicationSet with a List generator that creates a guestbook Application for dev, staging and prod, then remove an environment and see its Application go.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop, Docker Engine or a GitHub Codespace). About 15 minutes. Free.

## Before you start

Continue with the `argo-lab` cluster, Argo CD and the port-forward to `localhost:8080` from the app of apps lab. Log in again if needed with `argocd login localhost:8080 --insecure --username admin`. You need your fork's address, `https://github.com/YOUR-USER/argocd-example-apps.git`.

The ApplicationSet controller is part of the standard Argo CD install. Check that it runs:

```bash
kubectl get deploy argocd-applicationset-controller -n argocd
```

It should show `1/1` ready.

## Write the ApplicationSet

1. Create a file called `guestbook-envs.yaml` with this content, and put your GitHub user name in `repoURL`:
   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: ApplicationSet
   metadata:
     name: guestbook-envs
     namespace: argocd
   spec:
     goTemplate: true
     goTemplateOptions: ["missingkey=error"]
     generators:
       - list:
           elements:
             - env: dev
               namespace: guestbook-dev
             - env: staging
               namespace: guestbook-staging
             - env: prod
               namespace: guestbook-prod
     template:
       metadata:
         name: 'guestbook-{{.env}}'
       spec:
         project: default
         source:
           repoURL: https://github.com/YOUR-USER/argocd-example-apps.git
           targetRevision: HEAD
           path: guestbook
         destination:
           server: https://kubernetes.default.svc
           namespace: '{{.namespace}}'
         syncPolicy:
           automated:
             prune: true
             selfHeal: true
           syncOptions:
             - CreateNamespace=true
   ```
2. Read what each part does:
   - The **List generator** gives three parameter sets. Each element has an `env` and a `namespace`.
   - `goTemplate: true` means placeholders are written `{{.env}}`. Without it, you would write `{{env}}`. `missingkey=error` turns a misspelt parameter into an error.
   - The **template** is an Application spec. The controller fills it once per element, so you get `guestbook-dev`, `guestbook-staging` and `guestbook-prod`, each deploying the `guestbook` folder to its own namespace.

## Apply it and watch the Applications appear

3. Apply the file:
   ```bash
   kubectl apply -f guestbook-envs.yaml
   ```
   The output is `applicationset.argoproj.io/guestbook-envs created`.
4. In the UI at https://localhost:8080, open **Applications**. Three tiles appear: `guestbook-dev`, `guestbook-staging` and `guestbook-prod`. They sync on their own because the template turns on automated sync. Within a minute or two each shows **Synced** and **Healthy**.
5. Check from the CLI:
   ```bash
   argocd app list
   argocd appset get guestbook-envs
   kubectl get deploy -A | grep guestbook
   ```
   `argocd app list` shows the three apps. `argocd appset get` shows the ApplicationSet with its generated applications. A `guestbook-ui` Deployment runs in each of the three new namespaces, next to the one in `guestbook` from the earlier labs.
6. See who owns the Applications:
   ```bash
   kubectl get application guestbook-dev -n argocd -o jsonpath='{.metadata.ownerReferences[0].kind}{"\n"}{.metadata.finalizers}{"\n"}'
   ```
   The first line is `ApplicationSet`. The second shows `resources-finalizer.argocd.argoproj.io`, which the controller adds because `preserveResourcesOnDeletion` is not set.

## Remove an environment

7. In `guestbook-envs.yaml`, delete the two lines of the `staging` element. Apply again:
   ```bash
   kubectl apply -f guestbook-envs.yaml
   ```
8. Watch the UI. The `guestbook-staging` tile disappears within a few seconds. The ApplicationSet's default policy, `sync`, lets the controller create, update and delete the Applications it owns. Because of the finalizer, the staging Deployment and Service are deleted too:
   ```bash
   argocd app list
   kubectl get all -n guestbook-staging
   ```
   Only `guestbook-dev` and `guestbook-prod` remain, and the `guestbook-staging` namespace holds no resources. The namespace itself stays, because Argo CD doesn't delete namespaces it created with `CreateNamespace=true`.
9. Read the ApplicationSet's status conditions:
   ```bash
   kubectl get applicationset guestbook-envs -n argocd -o jsonpath='{range .status.conditions[*]}{.type}={.status} {.reason}{"\n"}{end}'
   ```
   You see lines such as `ErrorOccurred=False`, `ParametersGenerated=True` and `ResourcesUpToDate=True`. If you break the template, for example by changing `{{.env}}` to `{{.envv}}`, `ErrorOccurred` turns `True` and its message names the missing key. Undo any such change and apply again.

If you wanted the controller to keep Applications when elements disappear, you would set `syncPolicy.applicationsSync: create-update` on the ApplicationSet. You don't need it here.

## Check your work

- Three `guestbook-*` Applications appeared and synced after the first apply.
- After you removed `staging`, `argocd app list` shows only `guestbook-dev` and `guestbook-prod`.
- The conditions show `ResourcesUpToDate=True` and `ErrorOccurred=False`.

## Clean up

1. Delete the ApplicationSet. Its Applications are deleted with it, because they are owned by it, and their finalizers remove the workloads:
   ```bash
   kubectl delete applicationset guestbook-envs -n argocd
   ```
2. Check that `argocd app list` no longer shows `guestbook-dev` or `guestbook-prod`.
3. Delete the three namespaces:
   ```bash
   kubectl delete namespace guestbook-dev guestbook-staging guestbook-prod
   ```
4. Keep the cluster and Argo CD. When you are done with all the labs, delete the cluster with `kind delete cluster --name argo-lab`.
