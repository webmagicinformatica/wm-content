# Lab: Install an app with Helm and change it per environment with Kustomize

**Goal:** install, upgrade and roll back a packaged app with Helm, then build one set of manifests with Kustomize and render it two ways for two environments. This is the last lab, so it ends by deleting the cluster.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. The Helm chart is podinfo, a small open source demo app, pulled from its public OCI registry. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes.

## 1. Install Helm

1. Install Helm v4.3.3 and check it:

   ```bash
   curl -fsSL "https://get.helm.sh/helm-v4.3.3-linux-amd64.tar.gz" | tar -xz -C /tmp linux-amd64/helm
   sudo install -m 0755 /tmp/linux-amd64/helm /usr/local/bin/
   helm version --short
   ```

   It prints `v4.3.3` followed by a commit hash. Helm uses your kubectl context, so it talks to the `kcna` cluster and namespace.

## 2. Install, upgrade and roll back a release

2. Look at the chart's settings, then install it as release `demo` with one value changed:

   ```bash
   helm show values oci://ghcr.io/stefanprodan/charts/podinfo --version 7.1.0 | grep -E '^replicaCount|^  message'
   helm install demo oci://ghcr.io/stefanprodan/charts/podinfo --version 7.1.0 --set replicaCount=2
   helm list
   kubectl rollout status deployment/demo-podinfo
   kubectl get deploy demo-podinfo
   ```

   The defaults include `replicaCount: 1` and a UI `message`. The install prints `STATUS: deployed` and `REVISION: 1`; `helm list` shows the release, and the Deployment `demo-podinfo` shows `2/2`. A chart is the package; a release is one installed copy of it.
3. Upgrade with a values file:

   ```bash
   cat > demo-values.yaml <<'YAML'
   replicaCount: 3
   ui:
     message: "Upgraded with a values file"
   YAML
   helm upgrade demo oci://ghcr.io/stefanprodan/charts/podinfo --version 7.1.0 -f demo-values.yaml
   kubectl rollout status deployment/demo-podinfo
   kubectl get deploy demo-podinfo
   ```

   REVISION becomes `2` and the Deployment shows `3/3`. Values given at upgrade replace the earlier `--set`, so only the file's values and the chart's defaults apply.
4. Read the history and roll back:

   ```bash
   helm history demo
   helm rollback demo 1
   helm history demo
   kubectl rollout status deployment/demo-podinfo
   kubectl get deploy demo-podinfo
   ```

   The history shows revision 1 (`Install complete`), 2 (`Upgrade complete`) and, after the rollback, 3 (`Rollback to 1`). The Deployment is back to `2/2`. A rollback is a new revision with the old settings; the history is kept.

## 3. One base, two overlays with Kustomize

5. Write a base with a Deployment and a Service:

   ```bash
   mkdir -p kustomize/base kustomize/overlays/dev kustomize/overlays/prod
   cat > kustomize/base/deployment.yaml <<'YAML'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: hello
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: hello
     template:
       metadata:
         labels:
           app: hello
       spec:
         containers:
           - name: nginx
             image: nginx:1.28
             ports:
               - containerPort: 80
   YAML
   cat > kustomize/base/service.yaml <<'YAML'
   apiVersion: v1
   kind: Service
   metadata:
     name: hello
   spec:
     selector:
       app: hello
     ports:
       - port: 80
   YAML
   cat > kustomize/base/kustomization.yaml <<'YAML'
   resources:
     - deployment.yaml
     - service.yaml
   YAML
   ```

6. Write the two overlays. Each points at the base and changes only what differs:

   ```bash
   cat > kustomize/overlays/dev/kustomization.yaml <<'YAML'
   resources:
     - ../../base
   replicas:
     - name: hello
       count: 1
   YAML
   cat > kustomize/overlays/prod/kustomization.yaml <<'YAML'
   resources:
     - ../../base
   replicas:
     - name: hello
       count: 3
   labels:
     - pairs:
         env: prod
   YAML
   ```

7. Render both without applying, then apply production:

   ```bash
   kubectl kustomize kustomize/overlays/dev | grep -E 'kind:|replicas:'
   kubectl kustomize kustomize/overlays/prod | grep -E 'kind:|replicas:|env:'
   kubectl apply -k kustomize/overlays/prod
   kubectl rollout status deployment/hello
   kubectl get deploy hello --show-labels
   ```

   The dev rendering shows `replicas: 1`; the prod rendering shows `replicas: 3` and the label `env: prod` on both objects. After `apply -k`, `hello` shows `3/3` with `env=prod`. Helm templates a package with values; Kustomize patches plain YAML without templates. Both are common, and Argo CD and Flux can deploy either.

## Check your work

- `helm history demo` shows the install, the upgrade and the rollback.
- `kubectl kustomize` renders 1 replica for `dev` and 3 for `prod`.
- After the clean-up below, `kind get clusters` lists nothing.

## Clean up

This is the last lab, so remove everything:

```bash
helm uninstall demo
kubectl delete -k kustomize/overlays/prod
kind delete cluster --name kcna
kind get clusters
```

`kind get clusters` prints `No kind clusters found.` Then stop or delete the Codespace: on github.com/codespaces, select **...** next to it and choose **Stop codespace**, or **Delete** if you don't need the files. A stopped Codespace still uses storage from your free allowance until you delete it.
