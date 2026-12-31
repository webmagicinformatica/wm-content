# Lab: Install a chart with Helm and build dev and prod overlays with Kustomize

**Goal:** deploy an existing chart with Helm, upgrade and roll it back, then package your own manifests with Kustomize: one base, a dev overlay and a prod overlay that changes the name, replica count, image tag and adds a generated ConfigMap.

**Where and cost:** your own computer, on the kind cluster from lab 01-1, with Helm installed. Free. About 25 minutes. The chart is pulled from a public OCI registry, so you need internet access.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Install Helm if you don't have it (`brew install helm`, or `winget install Helm.Helm` on Windows; other ways are on https://helm.sh/docs/intro/install/). Check with `helm version`. Helm 4 and Helm 3 use the same commands for everything here.

```bash
mkdir -p ~/ckad/lab07 && cd ~/ckad/lab07
```

## Step 1: Install podinfo from its OCI registry

1. Write a values file:

   ```bash
   cat > values.yaml <<'EOF'
   replicaCount: 2
   EOF
   ```

2. Look at what the chart offers, then install it as release `web`:

   ```bash
   helm show values oci://ghcr.io/stefanprodan/charts/podinfo | grep -A2 -E '^replicaCount|^ui:'
   helm install web oci://ghcr.io/stefanprodan/charts/podinfo -n helm-lab --create-namespace -f values.yaml
   k get deploy,svc -n helm-lab
   ```

   `helm show values` prints the chart's defaults, including `replicaCount` and a `ui` block with `message`. The install prints `STATUS: deployed` and `REVISION: 1`. The Deployment `web-podinfo` shows `2/2` ready, and a Service of the same name listens on port 9898.

## Step 2: Upgrade, check history and roll back

1. Upgrade the release to set the UI message, keeping your values file:

   ```bash
   helm upgrade web oci://ghcr.io/stefanprodan/charts/podinfo -n helm-lab -f values.yaml --set ui.message="Hello from the upgrade"
   helm get values web -n helm-lab
   k -n helm-lab rollout status deployment/web-podinfo
   ```

   `REVISION: 2`. The user-supplied values now show `replicaCount: 2` and `ui.message`.

2. See the message in the app:

   ```bash
   k -n helm-lab port-forward svc/web-podinfo 9898:9898 &
   sleep 2
   curl -s localhost:9898 | grep message
   kill %1
   ```

   The JSON answer contains `"message": "Hello from the upgrade"`.

3. Roll back and read the history:

   ```bash
   helm rollback web 1 -n helm-lab
   helm history web -n helm-lab
   ```

   The history lists revision 1 (`Install complete`), 2 (`Upgrade complete`) and 3 (`Rollback to 1`). A rollback is a new revision with the old configuration; `helm get values web -n helm-lab` no longer shows the message.

## Step 3: A Kustomize base and two overlays

1. Create the folders and the base:

   ```bash
   mkdir -p kz/base kz/overlays/dev kz/overlays/prod && cd kz
   k create deployment web --image=nginx:1.26 --port=80 $do > base/deployment.yaml
   k create service clusterip web --tcp=80:80 $do > base/service.yaml
   cat > base/kustomization.yaml <<'EOF'
   apiVersion: kustomize.config.k8s.io/v1beta1
   kind: Kustomization
   resources:
   - deployment.yaml
   - service.yaml
   EOF
   ```

2. The dev overlay only sets a namespace:

   ```bash
   cat > overlays/dev/kustomization.yaml <<'EOF'
   apiVersion: kustomize.config.k8s.io/v1beta1
   kind: Kustomization
   resources:
   - ../../base
   namespace: kustomize-dev
   EOF
   ```

3. The prod overlay adds the prefix, a newer tag, a generated ConfigMap and a patch for replicas and the ConfigMap reference:

   ```bash
   cat > overlays/prod/kustomization.yaml <<'EOF'
   apiVersion: kustomize.config.k8s.io/v1beta1
   kind: Kustomization
   resources:
   - ../../base
   namespace: kustomize-prod
   namePrefix: prod-
   images:
   - name: nginx
     newTag: "1.27"
   configMapGenerator:
   - name: web-config
     literals:
     - MODE=prod
   patches:
   - path: patch.yaml
   EOF
   cat > overlays/prod/patch.yaml <<'EOF'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
   spec:
     replicas: 3
     template:
       spec:
         containers:
         - name: nginx
           envFrom:
           - configMapRef:
               name: web-config
   EOF
   ```

   The patch uses the base names (`web`, `web-config`). Kustomize adds the prefix and the ConfigMap's hash suffix afterwards and rewrites the reference to match.

## Step 4: Render, compare and apply

1. Render both overlays and compare them:

   ```bash
   k kustomize overlays/prod
   diff <(k kustomize overlays/dev) <(k kustomize overlays/prod)
   ```

   The prod output starts with a ConfigMap named like `prod-web-config-<hash>`, and the Deployment's `envFrom` points at that exact name. The diff shows the namespace, the `prod-` names, `replicas: 3`, `nginx:1.27` and the ConfigMap.

2. Kustomize's `namespace` field does not create the namespace, so create both, then apply:

   ```bash
   k create namespace kustomize-dev
   k create namespace kustomize-prod
   k apply -k overlays/dev
   k apply -k overlays/prod
   ```

   Each apply prints the objects it created.

## Check your work

```bash
helm history web -n helm-lab
k get deploy -n kustomize-dev
k get deploy,cm -n kustomize-prod -o wide
```

- `helm history` shows a revision described as `Rollback to 1`.
- `kustomize-dev` has the Deployment `web` with 1 replica of `nginx:1.26`.
- `kustomize-prod` has `prod-web` with `3/3` ready, image `nginx:1.27`, and a ConfigMap `prod-web-config-<hash>`.

## Clean up

```bash
helm uninstall web -n helm-lab
k delete -k overlays/dev
k delete -k overlays/prod
k delete namespace helm-lab kustomize-dev kustomize-prod
```

Keep the `~/ckad/lab07` files if you want to practise again, and keep the `ckad` cluster for the next lab.
