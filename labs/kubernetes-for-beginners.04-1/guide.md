# Lab: Roll out, roll back and self-heal a Deployment

**Goal:** run the web front end and the API as Deployments, watch Kubernetes replace Pods you delete and Pods on a drained node, roll out a new API version while a client keeps calling it, see a broken rollout stall safely, undo it, and tune the rollout pace.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue from the previous lab: the API Deployment (with probes, behind the `api` Service) and Redis run in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. Deploy the web front end

1. Create `k8s/web/web.yaml`, a Deployment and a Service for the nginx front end. nginx looks up the `api` Service when it starts, so the API Service must exist first (it does):

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
     labels:
       app.kubernetes.io/name: web
       app.kubernetes.io/part-of: tasklist
   spec:
     replicas: 3
     selector:
       matchLabels:
         app.kubernetes.io/name: web
     template:
       metadata:
         labels:
           app.kubernetes.io/name: web
           app.kubernetes.io/part-of: tasklist
           tier: frontend
       spec:
         containers:
         - name: web
           image: tasklist-web:v1
           ports:
           - name: http
             containerPort: 8080
           readinessProbe:
             httpGet:
               path: /healthz
               port: http
             periodSeconds: 5
           resources:
             requests:
               cpu: 50m
               memory: 32Mi
             limits:
               memory: 64Mi
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: web
     labels:
       app.kubernetes.io/name: web
   spec:
     selector:
       app.kubernetes.io/name: web
     ports:
     - name: http
       port: 80
       targetPort: http
   ```

   ```bash
   kubectl apply -f k8s/web/
   kubectl rollout status deployment/web
   kubectl get deployments
   ```

   `web` and `api` both show `3/3` ready.

2. Start a client that calls the API through its Service twice a second and prints the version that answered. Leave it running for the whole lab:

   ```bash
   kubectl run client --image=busybox:1.37 -- sh -c 'while true; do wget -qO- -T 2 http://api:8080/api/info || echo FAIL; echo; sleep 0.5; done'
   ```

   Open a second terminal (**Terminal > New Terminal**) and follow its output there:

   ```bash
   kubectl logs -f client
   ```

   Each line is JSON such as `{"pod":"api-...","storage":"RedisStore","version":"v1"}`, with the `pod` changing as the Service spreads requests. Keep this terminal visible and use the first one for the steps below.

## 2. Self-healing

3. Delete one API Pod and watch the ReplicaSet replace it:

   ```bash
   kubectl delete pod $(kubectl get pods -l app.kubernetes.io/name=api -o jsonpath='{.items[0].metadata.name}') --interactive=false
   kubectl get pods -l app.kubernetes.io/name=api
   ```

   A new Pod with a new name is already `ContainerCreating` or `Running`; the Deployment still shows `3/3` a few seconds later.

4. Drain a worker node, as you would before maintenance. `drain` marks it unschedulable and evicts its Pods:

   ```bash
   kubectl get pods -o wide
   kubectl drain lab-worker --ignore-daemonsets --delete-emptydir-data
   kubectl get pods -o wide
   kubectl get nodes
   ```

   Pods that were on `lab-worker` are evicted and recreated on `lab-worker2` (the control plane node doesn't run ordinary Pods: it has a taint). `lab-worker` shows `Ready,SchedulingDisabled`. The `client` Pod is a bare Pod: if it was on `lab-worker`, the drain refuses to delete it and asks for `--force`. In that case run the drain again with `--force` and start the client again with the same `kubectl run` command. Watch the client log: a few requests may fail while Redis moves, then answers continue.

## 3. Roll out v2

5. Build and load version 2 of both images:

   ```bash
   ./scripts/build.sh v2
   ```

6. In `k8s/api/deployment.yaml`, change the image to `tasklist-api:v2`, the two `app.kubernetes.io/version` labels to `v2`, and add a change cause to the Deployment's `metadata.annotations`:

   ```yaml
     annotations:
       tasklist.example.com/owner: "team-tasklist"
       kubernetes.io/change-cause: "API v2: new build"
   ```

7. Apply it and watch the two ReplicaSets trade Pods:

   ```bash
   kubectl apply -f k8s/api/deployment.yaml
   kubectl get rs -l app.kubernetes.io/name=api -w
   ```

   A new ReplicaSet grows to `3` while the old one shrinks to `0`, one step at a time. New Pods must pass their readiness probe before old ones are removed. Stop the watch with **Ctrl+C**, then confirm:

   ```bash
   kubectl rollout status deployment/api
   kubectl rollout history deployment/api
   ```

   In the client terminal the answers switch from `"version":"v1"` to `"version":"v2"`, with few or no `FAIL` lines. A stray `FAIL` can appear while a terminating Pod is still leaving the Service's endpoints; a `preStop` pause, which you add in a later lab, removes even that. The history's last revision shows `API v2: new build`.

## 4. A broken rollout, and undo

8. Roll out a version that doesn't exist. Change the image to `tasklist-api:v3`, the version labels to `v3` and the change cause to `"API v3: broken tag"`, then apply:

   ```bash
   kubectl apply -f k8s/api/deployment.yaml
   kubectl rollout status deployment/api --timeout=60s
   kubectl get pods -l app.kubernetes.io/name=api
   ```

   `rollout status` gives up after 60 seconds with `timed out waiting for the condition` (without `--timeout`, it would keep waiting). One new Pod is stuck in `ErrImagePull` or `ImagePullBackOff`, and the three v2 Pods are still `Running`: the rollout can't make progress, so it stops with the old version serving. The client log still shows only `v2` and no failures.

9. Roll back to the previous revision and check:

   ```bash
   kubectl rollout undo deployment/api
   kubectl rollout status deployment/api
   kubectl rollout history deployment/api
   ```

   The broken Pod is removed and the Deployment runs v2 again. `undo` changed the cluster, not your file, so put the file back to `tasklist-api:v2`, version labels `v2` and change cause `"API v2: new build"`, then apply it and confirm there is no drift:

   ```bash
   kubectl apply -f k8s/api/deployment.yaml
   kubectl diff -f k8s/api/deployment.yaml && echo "no drift"
   ```

   The apply matters: `undo` restored only the Pod template, so the Deployment's own `app.kubernetes.io/version` label still said `v3`, and kubectl also warned that `undo` doesn't update the record of your last apply. After the apply, the diff prints nothing and you see `no drift`.

## 5. Tune the pace

10. Make the rollout add one extra Pod at a time and never go below three ready Pods. Add a `strategy` under the Deployment's `spec`, next to `replicas`:

    ```yaml
    spec:
      replicas: 3
      strategy:
        type: RollingUpdate
        rollingUpdate:
          maxSurge: 1
          maxUnavailable: 0
    ```

11. Apply it, then trigger a new rollout without changing the image and watch the Pods:

    ```bash
    kubectl apply -f k8s/api/deployment.yaml
    kubectl rollout restart deployment/api
    kubectl get pods -l app.kubernetes.io/name=api -w
    ```

    With the defaults (25% surge and 25% unavailable, which round to one extra Pod and zero unavailable for three replicas) the pace was similar; now the rule is explicit: at most four Pods exist, and a new one must be Ready before an old one goes. Stop the watch with **Ctrl+C** when three new Pods are `Running`.

12. Bring the drained worker back and commit:

    ```bash
    kubectl uncordon lab-worker
    kubectl get nodes
    git add k8s && git commit -m "Web front end, API v2 and rollout strategy" && git push
    ```

## Check your work

- `kubectl get deployment api -o jsonpath='{.spec.template.spec.containers[0].image}'` prints `tasklist-api:v2`, and `kubectl diff -f k8s/api/` shows no changes.
- `kubectl rollout history deployment/api` lists revisions with the change causes you set.
- The client log shows answers from v1, then v2, with at most a stray `FAIL` during the rollouts and none during the stalled v3 rollout.

## Clean up

Stop the client and uncordon the node if you haven't. Keep the Deployments and Services:

```bash
kubectl delete pod client --interactive=false
```

Stop the log terminal with **Ctrl+C**. Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or recreate it from `kind/cluster.yaml` and run `./scripts/build.sh v1` and `./scripts/build.sh v2`.
