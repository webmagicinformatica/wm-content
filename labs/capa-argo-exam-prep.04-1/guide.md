# Lab: Deploy a Helm chart and a Kustomize overlay with Argo CD

**Goal:** deploy the `helm-guestbook` chart with a Helm parameter and the `kustomize-guestbook` folder with a name prefix, both from your fork, and see that Argo CD renders them without creating a Helm release.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop, Docker Engine or a GitHub Codespace). About 15 minutes. Free.

## Before you start

Continue with the `argo-lab` cluster, Argo CD and your fork of `argoproj/argocd-example-apps` from the earlier labs.

1. Start the port-forward again if it isn't running, in its own terminal:
   ```bash
   kubectl port-forward svc/argocd-server -n argocd 8080:443
   ```
2. Log in with the CLI if your session has expired:
   ```bash
   argocd login localhost:8080 --insecure --username admin
   ```
3. Save your fork's address in a variable (replace `YOUR-USER` with your GitHub user name):
   ```bash
   export FORK=https://github.com/YOUR-USER/argocd-example-apps.git
   ```

## Deploy the Helm chart with a parameter

4. Open https://localhost:8080 and log in. Go to **Applications** and click **+ New App**.
5. Fill in the form:
   - **General**: Application Name `helm-guestbook`; Project Name `default`; Sync Policy `Manual`; under Sync Options tick **Auto-Create Namespace**.
   - **Source**: Repository URL your fork's address; Revision `HEAD`; Path `helm-guestbook`.
   - **Destination**: Cluster URL `https://kubernetes.default.svc`; Namespace `helm-gb`.
6. Because the path contains a `Chart.yaml`, the form now shows a **Helm** section. Under **Parameters**, find `replicaCount` and change it to `2`. Click **Create**.

   CLI or YAML fallback: save this as `helm-guestbook-app.yaml`, put your fork in `repoURL`, and run `kubectl apply -f helm-guestbook-app.yaml`.
   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Application
   metadata:
     name: helm-guestbook
     namespace: argocd
     finalizers:
       - resources-finalizer.argocd.argoproj.io
   spec:
     project: default
     source:
       repoURL: https://github.com/YOUR-USER/argocd-example-apps.git
       targetRevision: HEAD
       path: helm-guestbook
       helm:
         parameters:
           - name: replicaCount
             value: "2"
     destination:
       server: https://kubernetes.default.svc
       namespace: helm-gb
     syncPolicy:
       syncOptions:
         - CreateNamespace=true
   ```
7. Open the `helm-guestbook` tile and click **Sync**, then **Synchronize**. Or run:
   ```bash
   argocd app sync helm-guestbook
   ```
   After a few seconds the app shows **Synced** and **Healthy**.
8. Check the replicas:
   ```bash
   kubectl get deploy -n helm-gb
   ```
   The `helm-guestbook` Deployment shows `2/2` ready. The chart's default is 1, so your parameter won.
9. Look for a Helm release:
   ```bash
   helm list -A
   ```
   You see only the header line. Argo CD ran `helm template` in the repo server and applied the output itself, so no release exists. If you don't have the Helm CLI, run `kubectl get secrets -n helm-gb -l owner=helm` instead; Helm keeps its releases in Secrets with that label, and the answer is `No resources found`.

## Deploy the Kustomize folder with a name prefix

10. In the UI, click **+ New App** again:
    - **General**: Application Name `kustomize-guestbook`; Project Name `default`; Sync Policy `Manual`; tick **Auto-Create Namespace**.
    - **Source**: Repository URL your fork; Revision `HEAD`; Path `kustomize-guestbook`.
    - **Destination**: Cluster URL `https://kubernetes.default.svc`; Namespace `kust-gb`.
11. The form now shows a **Kustomize** section, because the path has a `kustomization.yaml`. Set **Name Prefix** to `lab-` and click **Create**.

    CLI fallback (one command):
    ```bash
    argocd app create kustomize-guestbook \
      --repo "$FORK" \
      --path kustomize-guestbook \
      --revision HEAD \
      --dest-server https://kubernetes.default.svc \
      --dest-namespace kust-gb \
      --sync-option CreateNamespace=true \
      --nameprefix lab-
    ```
    In YAML, the same setting is `spec.source.kustomize.namePrefix: lab-`.
12. Sync it:
    ```bash
    argocd app sync kustomize-guestbook
    ```
13. Check the names:
    ```bash
    kubectl get deploy,svc -n kust-gb
    ```
    Both the Deployment and the Service are called `lab-guestbook-ui`. The folder's own `kustomization.yaml` sets the prefix `kustomize-`; the Application's `namePrefix` overrides it.

## Compare the rendered manifests

14. Print what Argo CD rendered for each app:
    ```bash
    argocd app manifests helm-guestbook
    argocd app manifests kustomize-guestbook
    ```
    Both are plain Kubernetes YAML. The Helm output has `replicas: 2` and labels such as `release: helm-guestbook` and `heritage: Helm`, even though no Helm release exists. The Kustomize output has `name: lab-guestbook-ui`. Nothing in either output tells the cluster which tool made it.

## Check your work

- `argocd app list` shows `helm-guestbook` and `kustomize-guestbook`, both **Synced** and **Healthy**.
- `kubectl get deploy -n helm-gb` shows `helm-guestbook` with `2/2` ready.
- `helm list -A` is empty (or there are no `owner=helm` Secrets).
- `kubectl get deploy,svc -n kust-gb` shows resources named `lab-guestbook-ui`.

## Clean up

The next labs don't need these two apps.

1. Delete both applications. `argocd app delete` is cascading by default, so it also removes their Deployments and Services:
   ```bash
   argocd app delete helm-guestbook --yes
   argocd app delete kustomize-guestbook --yes
   ```
2. Delete the namespaces, which Argo CD created but doesn't delete:
   ```bash
   kubectl delete namespace helm-gb kust-gb
   ```
3. Keep the cluster, Argo CD and your fork for the next lab. Stop the port-forward with Ctrl+C if you are done for now.
