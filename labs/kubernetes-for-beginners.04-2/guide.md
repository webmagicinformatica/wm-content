# Lab: Jobs, a CronJob, a DaemonSet and a StatefulSet

**Goal:** run batch work with an indexed Job, schedule clean-up with a CronJob, run a node agent on every node with a DaemonSet, and move Redis to a StatefulSet with its own persistent volume and a stable DNS name.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. kind's default StorageClass creates volumes in a folder on the node, so storage costs nothing. About 30 minutes.

## Before you start

Continue from the previous lab: `api` (v2) and `web` Deployments and Redis (a Deployment) run in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. An indexed Job that seeds tasks

1. Create `k8s/batch/seed-job.yaml`. Each of its six completions adds one task through the API; three run at a time, and each Pod gets its index in `JOB_COMPLETION_INDEX`:

   ```yaml
   apiVersion: batch/v1
   kind: Job
   metadata:
     name: seed-tasks
   spec:
     completions: 6
     parallelism: 3
     completionMode: Indexed
     backoffLimit: 2
     ttlSecondsAfterFinished: 300
     template:
       spec:
         restartPolicy: Never
         containers:
         - name: seed
           image: tasklist-api:v2
           command:
           - python
           - -c
           - |
             import json, os, urllib.request as u
             title = "Sample task " + os.environ["JOB_COMPLETION_INDEX"]
             req = u.Request("http://api:8080/api/tasks", data=json.dumps({"title": title}).encode(),
                             headers={"Content-Type": "application/json"}, method="POST")
             print(u.urlopen(req, timeout=10).read().decode())
   ```

2. Run it and watch:

   ```bash
   kubectl apply -f k8s/batch/seed-job.yaml
   kubectl get pods -l job-name=seed-tasks -w
   ```

   Three Pods run at once, each ends as `Completed`, and three more follow. Stop the watch with **Ctrl+C**, then:

   ```bash
   kubectl get job seed-tasks
   kubectl logs -l job-name=seed-tasks --prefix
   ```

   The Job shows `Complete` and `6/6`. The logs show six created tasks, `Sample task 0` to `Sample task 5`. Because of `ttlSecondsAfterFinished: 300`, Kubernetes deletes the Job and its Pods five minutes after it finishes.

## 2. A CronJob that clears finished tasks

3. Mark two tasks as done, from an API Pod:

   ```bash
   POD=$(kubectl get pods -l app.kubernetes.io/name=api -o jsonpath='{.items[0].metadata.name}')
   scripts/call.sh $POD GET /api/tasks
   scripts/call.sh $POD POST /api/tasks/1/done
   scripts/call.sh $POD POST /api/tasks/2/done
   ```

   Use two `id` values from the list if 1 and 2 aren't there.

4. Create `k8s/batch/clear-done-cronjob.yaml`, which removes finished tasks every two minutes and never runs two copies at once:

   ```yaml
   apiVersion: batch/v1
   kind: CronJob
   metadata:
     name: clear-done
   spec:
     schedule: "*/2 * * * *"
     timeZone: "Etc/UTC"
     concurrencyPolicy: Forbid
     startingDeadlineSeconds: 60
     successfulJobsHistoryLimit: 3
     failedJobsHistoryLimit: 1
     jobTemplate:
       spec:
         backoffLimit: 1
         template:
           spec:
             restartPolicy: OnFailure
             containers:
             - name: clear
               image: tasklist-api:v2
               command:
               - python
               - -c
               - |
                 import urllib.request as u
                 req = u.Request("http://api:8080/api/tasks/clear-done", method="POST")
                 print(u.urlopen(req, timeout=10).read().decode())
   ```

5. Apply it, then run it now instead of waiting for the schedule:

   ```bash
   kubectl apply -f k8s/batch/clear-done-cronjob.yaml
   kubectl get cronjob clear-done
   kubectl create job clear-now --from=cronjob/clear-done
   kubectl wait --for=condition=complete job/clear-now --timeout=60s
   kubectl logs job/clear-now
   ```

   The CronJob shows its schedule and `SUSPEND False`. The manual Job prints `{"removed":2}`. Within two minutes the CronJob creates its own Job (`kubectl get jobs` shows `clear-done-<number>`), which prints `{"removed":0}`.

## 3. A DaemonSet: one agent per node

6. Create `k8s/agent/node-agent.yaml`, a tiny agent that logs which node it runs on. The node name comes from the Downward API:

   ```yaml
   apiVersion: apps/v1
   kind: DaemonSet
   metadata:
     name: node-agent
     labels:
       app.kubernetes.io/name: node-agent
   spec:
     selector:
       matchLabels:
         app.kubernetes.io/name: node-agent
     template:
       metadata:
         labels:
           app.kubernetes.io/name: node-agent
       spec:
         containers:
         - name: agent
           image: busybox:1.37
           command: ["sh", "-c", "while true; do echo \"agent on $NODE_NAME: $(date -u +%H:%M:%S)\"; sleep 30; done"]
           env:
           - name: NODE_NAME
             valueFrom:
               fieldRef:
                 fieldPath: spec.nodeName
           resources:
             requests:
               cpu: 10m
               memory: 16Mi
             limits:
               memory: 32Mi
   ```

   ```bash
   kubectl apply -f k8s/agent/node-agent.yaml
   kubectl get daemonset node-agent
   kubectl get pods -l app.kubernetes.io/name=node-agent -o wide
   ```

   `DESIRED` is `2`: one Pod on each worker. The control plane node has the taint `node-role.kubernetes.io/control-plane:NoSchedule`, so it gets none. Check it:

   ```bash
   kubectl describe node lab-control-plane | grep Taints
   ```

7. Add a toleration so the agent also runs on the control plane. In the Pod template's `spec`, above `containers`, add:

   ```yaml
         tolerations:
         - key: node-role.kubernetes.io/control-plane
           operator: Exists
           effect: NoSchedule
   ```

   ```bash
   kubectl apply -f k8s/agent/node-agent.yaml
   kubectl rollout status daemonset/node-agent
   kubectl get pods -l app.kubernetes.io/name=node-agent -o wide
   kubectl logs -l app.kubernetes.io/name=node-agent --prefix
   ```

   After the DaemonSet's rolling update there are three Pods, one per node, and each log line names its node, such as `agent on lab-control-plane: 10:15:30`.

## 4. Redis as a StatefulSet with storage

8. Look at the StorageClass the cluster provides:

   ```bash
   kubectl get storageclass
   ```

   kind has one, `standard (default)`, using the `rancher.io/local-path` provisioner.

9. Replace Redis. Delete the old Deployment (its data is lost, which is the point), then replace `k8s/redis/redis.yaml` with a headless Service for stable Pod names, the existing `redis` Service the API uses, and a StatefulSet with a volume claim template:

   ```bash
   kubectl delete deployment redis --interactive=false
   ```

   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: redis-headless
     labels:
       app.kubernetes.io/name: redis
   spec:
     clusterIP: None
     selector:
       app.kubernetes.io/name: redis
     ports:
     - name: redis
       port: 6379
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
   ---
   apiVersion: apps/v1
   kind: StatefulSet
   metadata:
     name: redis
     labels:
       app.kubernetes.io/name: redis
       app.kubernetes.io/part-of: tasklist
   spec:
     serviceName: redis-headless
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
           args: ["--appendonly", "yes"]
           ports:
           - name: redis
             containerPort: 6379
           volumeMounts:
           - name: data
             mountPath: /data
           resources:
             requests:
               cpu: 50m
               memory: 64Mi
             limits:
               memory: 256Mi
     volumeClaimTemplates:
     - metadata:
         name: data
       spec:
         accessModes: ["ReadWriteOnce"]
         resources:
           requests:
             storage: 1Gi
   ```

   `--appendonly yes` makes Redis write every change to a file in `/data`, which is on the persistent volume.

   ```bash
   kubectl apply -f k8s/redis/
   kubectl rollout status statefulset/redis
   kubectl get pods,pvc -l app.kubernetes.io/name=redis
   ```

   The Pod is called `redis-0`. A PersistentVolumeClaim called `data-redis-0` is `Bound` to a dynamically created volume.

10. Write a key, delete the Pod and read the key back:

    ```bash
    kubectl exec redis-0 -- redis-cli SET lab:hello "still here"
    kubectl delete pod redis-0 --interactive=false
    kubectl get pods -l app.kubernetes.io/name=redis -w
    ```

    A new Pod with the same name, `redis-0`, starts. Stop the watch with **Ctrl+C** when it is `Running`, then:

    ```bash
    kubectl exec redis-0 -- redis-cli GET lab:hello
    ```

    It prints `still here`: the new Pod mounted the same claim.

11. Resolve the Pod's stable DNS name from another Pod:

    ```bash
    kubectl run dns-test --rm -it --restart=Never --image=busybox:1.37 -- nslookup redis-0.redis-headless.tasklist.svc.cluster.local
    ```

    The answer is the IP of `redis-0`. The web page and the API keep working because the API still uses the `redis` Service. Run the seed Job again if you want tasks in the new Redis: `kubectl delete job seed-tasks --interactive=false` (if it still exists) and `kubectl apply -f k8s/batch/seed-job.yaml`.

## Check your work

- The seed Job completed `6/6`; the CronJob runs every two minutes and `clear-now` printed the number of tasks it removed.
- `kubectl get daemonset node-agent` shows three Pods, one on every node.
- `redis-0` kept the key `lab:hello` across a Pod deletion, and `data-redis-0` is `Bound`.

## Clean up

Delete the Jobs you created by hand and the DaemonSet. Keep the CronJob, the Redis StatefulSet and its claim:

```bash
kubectl delete job clear-now --interactive=false
kubectl delete job seed-tasks --ignore-not-found --interactive=false
kubectl delete -f k8s/agent/node-agent.yaml --interactive=false
rm -r k8s/agent
git add k8s && git commit -m "Jobs, CronJob and Redis StatefulSet" && git push
```

Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or recreate it from `kind/cluster.yaml`.
