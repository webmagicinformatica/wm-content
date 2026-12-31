# Lab: Add probes and resource settings to the app

**Goal:** give the API Deployment startup, readiness and liveness probes and CPU and memory requests and limits, then watch what each probe does when it fails, cause an out-of-memory kill, resize a running container in place and set namespace defaults with a LimitRange.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue from the previous lab: the API Deployment (three replicas) and Redis run in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

The API has endpoints made for this lab: `/healthz` (liveness), `/readyz` (readiness: also checks it can reach Redis), `POST /admin/ready/off|on`, `POST /admin/live/off|on` and `POST /admin/hog?mb=100` (holds 100 MB more memory each time). `scripts/call.sh <pod> <METHOD> <path>` sends one request from inside a Pod.

## 1. Probes, resources and a Service

1. Replace `k8s/api/deployment.yaml` with this version. It points the API at Redis and adds the probes and resources:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: api
     labels:
       app.kubernetes.io/name: api
       app.kubernetes.io/part-of: tasklist
       app.kubernetes.io/version: v1
       app.kubernetes.io/managed-by: kubectl
     annotations:
       tasklist.example.com/owner: "team-tasklist"
   spec:
     replicas: 3
     selector:
       matchLabels:
         app.kubernetes.io/name: api
     template:
       metadata:
         labels:
           app.kubernetes.io/name: api
           app.kubernetes.io/part-of: tasklist
           app.kubernetes.io/version: v1
           tier: backend
       spec:
         containers:
         - name: api
           image: tasklist-api:v1
           ports:
           - name: http
             containerPort: 8080
           env:
           - name: REDIS_HOST
             value: redis
           startupProbe:
             httpGet:
               path: /healthz
               port: http
             periodSeconds: 2
             failureThreshold: 30
           readinessProbe:
             httpGet:
               path: /readyz
               port: http
             periodSeconds: 5
             failureThreshold: 2
           livenessProbe:
             httpGet:
               path: /healthz
               port: http
             periodSeconds: 10
             failureThreshold: 3
           resources:
             requests:
               cpu: 100m
               memory: 128Mi
             limits:
               cpu: 500m
               memory: 256Mi
   ```

   The startup probe gives the app up to 60 seconds (30 failures, every 2 seconds) to start before the other probes begin. Readiness uses `/readyz`; liveness uses the cheap `/healthz`, which never checks Redis, so a Redis outage can't restart every API Pod.

2. Create `k8s/api/service.yaml`, a Service in front of the API Pods, so you can see Pods join and leave its endpoints:

   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: api
     labels:
       app.kubernetes.io/name: api
   spec:
     selector:
       app.kubernetes.io/name: api
     ports:
     - name: http
       port: 8080
       targetPort: http
   ```

3. Apply both and wait for the rollout:

   ```bash
   kubectl apply -f k8s/api/
   kubectl rollout status deployment/api
   kubectl get pods -l app.kubernetes.io/name=api -o wide
   kubectl get endpointslices -l kubernetes.io/service-name=api -o wide
   ```

   `rollout status` ends with `successfully rolled out`. The EndpointSlice lists the three Pod IPs.

4. Check the QoS class Kubernetes gave the Pods:

   ```bash
   kubectl get pods -l app.kubernetes.io/name=api -o custom-columns=NAME:.metadata.name,QOS:.status.qosClass
   ```

   They are `Burstable`: requests are set, and lower than the limits.

## 2. Readiness: out of the endpoints, not restarted

5. Pick one Pod and turn its readiness off. First check with `kubectl get pods` that no old Pod is still `Terminating` from the rollout, so you don't pick one that is about to go:

   ```bash
   POD=$(kubectl get pods -l app.kubernetes.io/name=api -o jsonpath='{.items[0].metadata.name}')
   echo $POD
   scripts/call.sh $POD POST /admin/ready/off
   kubectl get pods -l app.kubernetes.io/name=api -w
   ```

   Within about 10 seconds (two failures, 5 seconds apart) that Pod shows `READY 0/1`, but its `RESTARTS` stays `0`. Stop the watch with **Ctrl+C**.

6. Check the endpoints, then turn readiness back on:

   ```bash
   kubectl get endpointslices -l kubernetes.io/service-name=api -o wide
   kubectl describe pod $POD | grep -i "readiness probe failed" | tail -1
   scripts/call.sh $POD POST /admin/ready/on
   ```

   The EndpointSlice lists only two IPs while the Pod is unready, and the events show `Readiness probe failed: HTTP probe failed with statuscode: 503`. A few seconds after you turn it back on, the Pod is `1/1` and back in the endpoints.

## 3. Liveness: restarted

7. Turn liveness off on the same Pod and watch:

   ```bash
   scripts/call.sh $POD POST /admin/live/off
   kubectl get pod $POD -w
   ```

   After about 30 seconds (three failures, 10 seconds apart) `RESTARTS` becomes `1`. Stop the watch. The restarted container starts fresh, with liveness on again, so it stays healthy.

8. Read why it was restarted:

   ```bash
   kubectl describe pod $POD | grep -E "Liveness probe failed|will be restarted" | tail -2
   ```

   You see `Liveness probe failed: HTTP probe failed with statuscode: 500` and `Container api failed liveness probe, will be restarted`.

## 4. A memory limit: OOMKilled

9. The limit is 256Mi. Ask the app to hold 100 MB more memory three times:

   ```bash
   scripts/call.sh $POD POST "/admin/hog?mb=100"
   scripts/call.sh $POD POST "/admin/hog?mb=100"
   scripts/call.sh $POD POST "/admin/hog?mb=100"
   ```

   The first calls answer with `held_mb`. The second or third pushes the container past its limit: the kernel kills it, so that call fails with an error such as `command terminated with exit code 137`.

10. Confirm the reason:

    ```bash
    kubectl get pod $POD -o jsonpath='{.status.containerStatuses[0].lastState.terminated.reason}{" "}{.status.containerStatuses[0].lastState.terminated.exitCode}{"\n"}'
    ```

    It prints `OOMKilled 137`, and the restart count went up again. A CPU limit never kills a container; it only slows it down (throttling).

## 5. Resize a running container in place

11. Raise the CPU request of the running Pod from `100m` to `200m` through the `resize` subresource:

    ```bash
    kubectl patch pod $POD --subresource resize --patch '{"spec":{"containers":[{"name":"api","resources":{"requests":{"cpu":"200m"}}}]}}'
    kubectl get pod $POD -o jsonpath='{.spec.containers[0].resources.requests}{"\n"}{.status.containerStatuses[0].resources}{"\n"}'
    kubectl get pod $POD
    ```

    The patch prints `pod/<name> patched`. Both the spec and the container status show `cpu: 200m`, and the Pod has the same name and no new restart: it was resized without being recreated. A resize can't change the QoS class, so the request stays below the limit. The Deployment's template still says `100m`, so the next rollout brings this Pod back in line with the file.

## 6. Namespace defaults with a LimitRange

12. Create `k8s/limitrange.yaml`, which gives containers in the namespace default requests and limits when they set none:

    ```yaml
    apiVersion: v1
    kind: LimitRange
    metadata:
      name: container-defaults
    spec:
      limits:
      - type: Container
        defaultRequest:
          cpu: 50m
          memory: 64Mi
        default:
          cpu: 250m
          memory: 128Mi
        max:
          memory: 1Gi
    ```

    ```bash
    kubectl apply -f k8s/limitrange.yaml
    kubectl run lr-test --image=tasklist-api:v1
    kubectl get pod lr-test -o jsonpath='{.spec.containers[0].resources}{"\n"}'
    ```

    The Pod you created without resources now has `requests` `cpu: 50m, memory: 64Mi` and `limits` `cpu: 250m, memory: 128Mi`, filled in by the LimitRange when the Pod was admitted.

13. Commit the manifests:

    ```bash
    git add k8s && git commit -m "Probes, resources and the API Service" && git push
    ```

## Check your work

- A Pod with readiness off left the Service's EndpointSlice without restarting; with liveness off it was restarted.
- The API Pods' QoS class is `Burstable`, and one container shows `OOMKilled` with exit code `137` in its last state.
- The in-place resize changed the CPU request without creating a new Pod.
- `lr-test` received the LimitRange defaults.

## Clean up

Remove the test Pod and the LimitRange; keep the Deployment, the Service and Redis:

```bash
kubectl delete pod lr-test --interactive=false
kubectl delete -f k8s/limitrange.yaml --interactive=false
git rm -q k8s/limitrange.yaml && git commit -m "Remove LimitRange" && git push
```

Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or recreate it from `kind/cluster.yaml`.
