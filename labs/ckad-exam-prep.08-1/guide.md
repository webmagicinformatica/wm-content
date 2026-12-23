# Lab: Add probes and find a broken app with kubectl

**Goal:** give an app startup, readiness and liveness probes, then break readiness and liveness one at a time and use only built-in kubectl tools (events, logs, `top`, EndpointSlices) to see what each failure does and prove what went wrong.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 20 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Then:

```bash
mkdir -p ~/ckad/lab08 && cd ~/ckad/lab08
k create namespace probes-lab
k config set-context --current --namespace=probes-lab
```

Keep a file `notes.txt` open in another window; you will write down each failure as you find it.

## Step 1: Install metrics-server

kind has no metrics-server, so `kubectl top` fails until you add it. The kind nodes' kubelets use self-signed certificates, so add `--kubelet-insecure-tls`, the usual workaround for local clusters (never for production):

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl -n kube-system patch deployment metrics-server --type=json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
kubectl -n kube-system rollout status deployment/metrics-server
kubectl top nodes
```

The rollout finishes in under a minute. If `top nodes` says metrics are not available yet, wait 30 seconds and run it again; then it lists the three nodes with CPU and memory use.

## Step 2: Deploy an app with three probes

The container writes two small files, `/ready` and `/healthz`, before starting nginx, so each probe has its own endpoint. Save as `shop.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop
spec:
  replicas: 2
  selector:
    matchLabels: {app: shop}
  template:
    metadata:
      labels: {app: shop}
    spec:
      containers:
      - name: web
        image: nginx:1.27
        command: ["sh", "-c", "echo ok > /usr/share/nginx/html/ready && echo ok > /usr/share/nginx/html/healthz && exec nginx -g 'daemon off;'"]
        ports:
        - containerPort: 80
        startupProbe:
          httpGet: {path: /healthz, port: 80}
          periodSeconds: 2
          failureThreshold: 30
        readinessProbe:
          httpGet: {path: /ready, port: 80}
          periodSeconds: 5
          failureThreshold: 2
        livenessProbe:
          httpGet: {path: /healthz, port: 80}
          periodSeconds: 10
          failureThreshold: 3
---
apiVersion: v1
kind: Service
metadata:
  name: shop
spec:
  selector: {app: shop}
  ports:
  - port: 80
    targetPort: 80
```

The startup probe gives the app up to 60 seconds (30 x 2) to start; readiness and liveness only begin once it passes. Readiness reacts after about 10 seconds of failure, liveness after about 30.

```bash
k apply -f shop.yaml
k rollout status deployment/shop
k get pods -l app=shop
```

Both Pods show `1/1` ready and `0` restarts.

## Step 3: Break readiness, then liveness

1. Break the readiness endpoint inside one Pod and watch:

   ```bash
   POD=$(k get pod -l app=shop -o jsonpath='{.items[0].metadata.name}')
   k exec $POD -- rm /usr/share/nginx/html/ready
   k get pods -l app=shop -w
   ```

   Within about 10 seconds that Pod changes to `0/1` ready, but RESTARTS stays `0`. Press Ctrl+C. Now look at the Service's EndpointSlice:

   ```bash
   k get endpointslices -l kubernetes.io/service-name=shop \
     -o jsonpath='{range .items[*].endpoints[*]}{.addresses[0]}{" ready="}{.conditions.ready}{"\n"}{end}'
   ```

   One address shows `ready=false`: the Service stopped sending it traffic, but the container was left running. Restore the file and the Pod becomes ready again:

   ```bash
   k exec $POD -- sh -c 'echo ok > /usr/share/nginx/html/ready'
   ```

2. Break liveness by pointing the probe at a path that does not exist:

   ```bash
   k patch deployment shop --type=json \
     -p '[{"op":"replace","path":"/spec/template/spec/containers/0/livenessProbe/httpGet/path","value":"/healthy"}]'
   k get pods -l app=shop -w
   ```

   New Pods start and become ready, then RESTARTS climbs by one about every 30 to 40 seconds. Wait for 2 restarts, then press Ctrl+C.

## Step 4: Find the evidence, then fix both

1. Events, oldest first:

   ```bash
   k get events --sort-by=.lastTimestamp | grep -iE 'probe|kill'
   ```

   You see `Readiness probe failed: HTTP probe failed with statuscode: 404` from Step 3.1, then `Liveness probe failed: HTTP probe failed with statuscode: 404` and `Container web failed liveness probe, will be restarted`.

2. The log of the container that was killed:

   ```bash
   POD=$(k get pod -l app=shop --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1:].metadata.name}')
   k logs $POD --previous | grep healthy
   ```

   nginx logged `"GET /healthy HTTP/1.1" 404` from the `kube-probe` user agent: proof the probe path is wrong, not the app.

3. Resource use per container:

   ```bash
   k top pods --containers
   ```

   Each `web` container uses a few millicores and a few MiB: the restarts are not caused by memory or CPU.

4. Write in `notes.txt`: readiness failed (event "Readiness probe failed ... 404"), Pod removed from endpoints, no restart; liveness failed (event "failed liveness probe, will be restarted"), container restarted.

5. Fix the liveness path; the readiness file was restored already, and new Pods recreate it anyway:

   ```bash
   k patch deployment shop --type=json \
     -p '[{"op":"replace","path":"/spec/template/spec/containers/0/livenessProbe/httpGet/path","value":"/healthz"}]'
   k rollout status deployment/shop
   ```

## Check your work

```bash
k top pods
k get deployment shop
k get pods -l app=shop
```

- `k top pods` shows CPU and memory for each Pod.
- The Deployment shows `2/2` ready, and the new Pods show `0` restarts after a few minutes.
- `notes.txt` names the event that showed each failure.

## Clean up

```bash
k delete deployment shop
k delete namespace probes-lab
k config set-context --current --namespace=default
```

Keep metrics-server: later labs use `kubectl top`. Keep the `ckad` cluster too.
