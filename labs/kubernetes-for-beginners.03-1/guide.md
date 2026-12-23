# Lab: Pods, init containers and a sidecar

**Goal:** write a Pod manifest by hand, make it wait for a dependency with an init container, ship its log file with a native sidecar container, and practise reading two common failures: `ImagePullBackOff` and `CrashLoopBackOff`.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. The nodes pull two small public images (`redis` and `busybox`) from Docker Hub. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in your `k8s-lab` Codespace from the previous lab (the API Deployment is running in `tasklist`). If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. A Pod that waits for Redis

1. Create `k8s/pods/api-pod.yaml`. It is a bare Pod, written only to practise Pod fields; real workloads use a Deployment:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: api-pod
     labels:
       app.kubernetes.io/name: api-pod
       app.kubernetes.io/part-of: tasklist
   spec:
     initContainers:
     - name: wait-for-redis
       image: busybox:1.37
       command: ["sh", "-c", "until nslookup redis.tasklist.svc.cluster.local; do echo waiting for redis; sleep 2; done"]
     - name: log-shipper
       image: busybox:1.37
       restartPolicy: Always
       command: ["sh", "-c", "touch /var/log/app/app.log; tail -F /var/log/app/app.log"]
       volumeMounts:
       - name: logs
         mountPath: /var/log/app
     containers:
     - name: api
       image: tasklist-api:v1
       ports:
       - name: http
         containerPort: 8080
       env:
       - name: REDIS_HOST
         value: redis
       - name: LOG_FILE
         value: /var/log/app/app.log
       - name: APP_VERSION
         value: pod-v1
       volumeMounts:
       - name: logs
         mountPath: /var/log/app
     volumes:
     - name: logs
       emptyDir: {}
   ```

   Read it from the top. `initContainers` holds two entries. `wait-for-redis` is an ordinary init container: it must finish before anything after it starts, and it loops until the name `redis.tasklist.svc.cluster.local` resolves. `log-shipper` has `restartPolicy: Always`, which makes it a **sidecar container**: it starts after the init containers before it, keeps running next to the app, and is stopped after it. The `api` container and the sidecar share an `emptyDir` volume mounted at `/var/log/app`, and `LOG_FILE` tells the API to append one line per `/api` request to a file there.

2. Apply it before Redis exists, and watch it wait:

   ```bash
   kubectl apply -f k8s/pods/api-pod.yaml
   kubectl get pod api-pod
   kubectl logs api-pod -c wait-for-redis --tail=3
   ```

   `STATUS` shows `Init:0/2`: zero of two init containers are done. The init container's log repeats `waiting for redis` (after the lookup errors).

3. Now create Redis as a Deployment with a Service in front of it. Create `k8s/redis/redis.yaml`:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: redis
     labels:
       app.kubernetes.io/name: redis
       app.kubernetes.io/part-of: tasklist
   spec:
     replicas: 1
     selector:
       matchLabels:
         app.kubernetes.io/name: redis
     template:
       metadata:
         labels:
           app.kubernetes.io/name: redis
           app.kubernetes.io/part-of: tasklist
       spec:
         containers:
         - name: redis
           image: redis:8.12
           ports:
           - name: redis
             containerPort: 6379
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: redis
     labels:
       app.kubernetes.io/name: redis
   spec:
     selector:
       app.kubernetes.io/name: redis
     ports:
     - name: redis
       port: 6379
       targetPort: redis
   ```

   ```bash
   kubectl apply -f k8s/redis/
   kubectl get pods -w
   ```

   Within a few seconds of the `redis` Service appearing, the lookup succeeds, `api-pod` moves through `Init:1/2` and `PodInitializing` to `Running` with `READY 2/2` (the sidecar and the app). Stop the watch with **Ctrl+C**.

4. Check the Pod's conditions and the order things started in:

   ```bash
   kubectl get pod api-pod -o jsonpath='{range .status.conditions[*]}{.type}={.status}{"\n"}{end}'
   kubectl describe pod api-pod | sed -n '/Events/,$p'
   ```

   Every condition (`PodReadyToStartContainers`, `Initialized`, `ContainersReady`, `Ready`, `PodScheduled`) is `True`. The events show `wait-for-redis` started first, then `log-shipper`, then `api`.

## 2. Read the sidecar's logs

5. Send a few requests to the API in the Pod, then read the sidecar's output:

   ```bash
   kubectl exec api-pod -c api -- python -c "import urllib.request as u;[u.urlopen('http://localhost:8080/api/tasks').read() for _ in range(3)];print(u.urlopen('http://localhost:8080/api/info').read().decode())"
   kubectl logs api-pod -c log-shipper
   ```

   The `info` JSON shows `"storage":"RedisStore"` and `"version":"pod-v1"`. The sidecar's log lists one line per request, such as `21:04:10 GET /api/tasks 200`: the app wrote them to the shared file and the sidecar read them.

## 3. A bad image: ImagePullBackOff

6. Run a Pod with an image tag that exists nowhere:

   ```bash
   kubectl run bad-image --image=tasklist-api:v9
   kubectl get pod bad-image -w
   ```

   The status goes from `ContainerCreating` to `ErrImagePull`, then `ImagePullBackOff`. Stop the watch with **Ctrl+C**. The node didn't have `tasklist-api:v9`, so it tried Docker Hub and failed.

7. Find the reason in the events, then fix it by deleting the Pod and running it with a tag that exists:

   ```bash
   kubectl describe pod bad-image | grep -A2 -E "Failed|BackOff" | head -8
   kubectl delete pod bad-image --interactive=false
   kubectl run bad-image --image=tasklist-api:v1
   kubectl get pod bad-image
   ```

   The events say `Failed to pull image "tasklist-api:v9"` with a `not found` or `access denied` error from the registry, and then `Back-off pulling image`. With `v1` the Pod runs. (A Pod's image can be changed in place, but a new Pod is simpler. `--interactive=false` skips the kuberc confirmation you set up.)

## 4. A container that keeps crashing: CrashLoopBackOff

8. Run a Pod whose command exits with an error straight away:

   ```bash
   kubectl run crasher --image=tasklist-api:v1 --command -- python -c "import sys; print('connecting to the database...'); sys.exit(3)"
   kubectl get pod crasher -w
   ```

   The status cycles between `Error` and `CrashLoopBackOff`, and `RESTARTS` grows. The kubelet waits longer between restarts each time (10 s, 20 s, 40 s and so on, up to five minutes). Stop the watch with **Ctrl+C** after two or three restarts.

9. Investigate it the way you would in production:

   ```bash
   kubectl logs crasher --previous
   kubectl get pod crasher -o jsonpath='{.status.containerStatuses[0].lastState.terminated.exitCode}{" "}{.status.containerStatuses[0].lastState.terminated.reason}{"\n"}'
   ```

   `--previous` shows the output of the crashed run, `connecting to the database...`, and the last state shows exit code `3`, reason `Error`. Here the cause is the command, so the fix is to delete the Pod; in a real app you would fix the code or its configuration.

## Check your work

- `kubectl get pod api-pod` shows `2/2 Running`, its init container completed, and `kubectl logs api-pod -c log-shipper` shows the API's request lines.
- You saw `ErrImagePull` and `ImagePullBackOff` and fixed them with a real tag.
- You saw `CrashLoopBackOff` and read the crashed run's logs and exit code.

## Clean up

Delete the bare Pods. Keep Redis, the API Deployment and the `tasklist` namespace for the next lab:

```bash
kubectl delete pod api-pod bad-image crasher --interactive=false
git add k8s && git commit -m "Pod practice and Redis" && git push
```

Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or recreate it from `kind/cluster.yaml`.
