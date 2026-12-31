# Lab: Fix four broken workloads and an old manifest

**Goal:** diagnose four broken Deployments from their symptoms, fix each with one fast command, debug a Pod that has no shell with an ephemeral container, and bring two manifests written for removed API versions up to date with `kubectl convert`.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 25 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Then:

```bash
mkdir -p ~/ckad/lab09 && cd ~/ckad/lab09
k create namespace debug-lab
k config set-context --current --namespace=debug-lab
```

## Step 1: Apply the four broken Deployments and find each cause

Save as `broken.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: bad-image}
spec:
  selector: {matchLabels: {app: bad-image}}
  template:
    metadata: {labels: {app: bad-image}}
    spec:
      containers:
      - name: web
        image: nginx:1.27-typo
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: bad-command}
spec:
  selector: {matchLabels: {app: bad-command}}
  template:
    metadata: {labels: {app: bad-command}}
    spec:
      containers:
      - name: worker
        image: busybox:1.37
        command: ["sh", "-c", "echo starting; exit 1"]
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: bad-memory}
spec:
  selector: {matchLabels: {app: bad-memory}}
  template:
    metadata: {labels: {app: bad-memory}}
    spec:
      containers:
      - name: web
        image: nginx:1.27
        resources:
          requests:
            memory: 1Ti
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: bad-config}
spec:
  selector: {matchLabels: {app: bad-config}}
  template:
    metadata: {labels: {app: bad-config}}
    spec:
      containers:
      - name: web
        image: nginx:1.27
        envFrom:
        - configMapRef:
            name: app-settings
```

```bash
k apply -f broken.yaml
sleep 30
k get deploy
k get pods
```

Every Deployment shows `0/1` ready. Work through the Pods' STATUS column, then confirm each cause:

1. `bad-image` shows `ErrImagePull` or `ImagePullBackOff`.

   ```bash
   k describe pod -l app=bad-image | tail -5
   ```

   The events say the image `nginx:1.27-typo` could not be pulled because it was not found.

2. `bad-command` shows `CrashLoopBackOff` (or `Error`) and RESTARTS climbing.

   ```bash
   k logs deploy/bad-command --previous
   ```

   (If it says `unable to retrieve container logs`, the container is just being restarted; wait a few seconds and run it again.) It printed `starting` and exited; `k describe` shows the last state `Terminated` with exit code `1`.

3. `bad-memory` is `Pending`.

   ```bash
   k get events --sort-by=.lastTimestamp | grep FailedScheduling
   ```

   The message says no node is available and gives `Insufficient memory`: no node has 1 TiB to offer.

4. `bad-config` shows `CreateContainerConfigError`.

   ```bash
   k describe pod -l app=bad-config | grep -i error
   ```

   The error is `configmap "app-settings" not found`.

## Step 2: Fix each one with the fastest command

```bash
k set image deployment/bad-image web=nginx:1.27
k patch deployment bad-command --type=json \
  -p '[{"op":"replace","path":"/spec/template/spec/containers/0/command","value":["sh","-c","echo started; sleep 3600"]}]'
k set resources deployment/bad-memory -c web --requests=memory=64Mi
k create configmap app-settings --from-literal=MODE=dev
```

The first three change the Pod template, so each Deployment rolls out a new Pod. The fourth changes nothing in the Deployment: the kubelet keeps retrying, finds the ConfigMap and starts the container. Check:

```bash
k get deploy
```

After 30 seconds or so, all four show `1/1` ready and `1` available.

## Step 3: Debug a Pod that has no shell

1. Run a Pod from the `pause` image. Like a distroless image, it holds a single binary and no shell or tools:

   ```bash
   k run quiet --image=registry.k8s.io/pause:3.10
   k exec quiet -- sh
   ```

   The exec fails with an error that `sh` is not found in the container.

2. Attach an ephemeral busybox container that shares the app container's process namespace:

   ```bash
   k debug -it quiet --image=busybox:1.37 --target=quiet -c debugger -- sh
   ```

   At the busybox prompt, run:

   ```bash
   ps
   ```

   PID 1 is `/pause`, the app container's process, and you can see your own `sh` and `ps`. With `--target` you can also read the app's files through `/proc/1/root/`. Type `exit`.

3. Confirm it was recorded:

   ```bash
   k describe pod quiet | grep -A3 "Ephemeral Containers"
   ```

   You see the `debugger` container with the `busybox:1.37` image. Ephemeral containers can't be removed from a Pod; they stay listed until the Pod is deleted.

## Step 4: Convert old manifests with kubectl convert

1. Install the plugin as the Kubernetes documentation describes. On Linux (x86-64):

   ```bash
   curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl-convert"
   chmod +x kubectl-convert
   sudo mv kubectl-convert /usr/local/bin/
   kubectl convert --help | head -3
   ```

   On a Mac with Apple silicon, replace `linux/amd64` with `darwin/arm64`. Other systems are on https://kubernetes.io/docs/tasks/tools/. The help text confirms kubectl finds the plugin.

2. Write two old manifests:

   ```bash
   cat > old-ingress.yaml <<'EOF'
   apiVersion: networking.k8s.io/v1beta1
   kind: Ingress
   metadata:
     name: old-web
   spec:
     rules:
     - host: old.example.com
       http:
         paths:
         - path: /
           backend:
             serviceName: old-web
             servicePort: 80
   EOF
   cat > old-deploy.yaml <<'EOF'
   apiVersion: apps/v1beta1
   kind: Deployment
   metadata:
     name: old-web
   spec:
     replicas: 1
     selector:
       matchLabels: {app: old-web}
     template:
       metadata:
         labels: {app: old-web}
       spec:
         containers:
         - name: web
           image: nginx:1.27
   EOF
   k apply -f old-deploy.yaml
   ```

   The apply fails with `no matches for kind "Deployment" in version "apps/v1beta1"`: the cluster no longer serves that version.

3. Convert both and apply them:

   ```bash
   kubectl convert -f old-deploy.yaml --output-version apps/v1 > new-deploy.yaml
   kubectl convert -f old-ingress.yaml --output-version networking.k8s.io/v1 > new-ingress.yaml
   grep -n -A4 backend new-ingress.yaml
   grep -n pathType new-ingress.yaml
   k apply -f new-deploy.yaml -f new-ingress.yaml
   ```

   In the new Ingress, the backend is now `service:` with `name: old-web` and `port: number: 80`. `pathType` is required in `networking.k8s.io/v1`: if the grep prints nothing, add `pathType: Prefix` under `- path: /` before applying. Both objects are created. The Ingress has no controller to serve it yet; that comes in the Ingress lab.

## Check your work

```bash
k get deploy
k describe pod quiet | grep -A2 "Ephemeral Containers"
k get ingress old-web
```

- All five Deployments (the four fixed ones and `old-web`) show full availability.
- `describe` lists the ephemeral `debugger` container.
- The converted Ingress and Deployment were applied without errors.

## Clean up

```bash
k delete namespace debug-lab
k config set-context --current --namespace=default
```

This removes the Deployments, the Pod, the ConfigMap and the Ingress. Keep the `kubectl-convert` plugin and the `ckad` cluster.
