# Lab: Autoscale the API and drain a node without downtime

**Goal:** install metrics-server, let a HorizontalPodAutoscaler scale the API up under load and back down, protect the API with a PodDisruptionBudget and a `preStop` hook, and drain a worker node while a request loop shows that no request failed.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. No cost beyond Codespace time. About 30 minutes.

## Before you start

Continue from the previous lab: the API runs four replicas spread across the pretend zones `zone-a` (`lab-worker`) and `zone-b` (`lab-worker2`), and the taint from that lab is removed. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`. Keep two terminals open; most commands go in the first.

## 1. Install metrics-server

1. Install metrics-server, pinned to a release. kind's kubelets use self-signed serving certificates, so on kind (and only on a lab cluster like this) metrics-server needs `--kubelet-insecure-tls`:

   ```bash
   kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/download/v0.9.2/components.yaml
   kubectl -n kube-system patch deployment metrics-server --type=json \
     -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
   kubectl -n kube-system rollout status deployment/metrics-server
   kubectl get apiservices | grep metrics.k8s.io
   ```

   The APIService line shows `True` under `AVAILABLE`. After about a minute, check the numbers:

   ```bash
   kubectl top nodes
   kubectl top pods
   ```

   You see CPU in millicores (`m`) and memory for each node and each Pod. If `kubectl top` says metrics are not available yet, wait another 30 seconds.

## 2. Autoscale the API

2. A HorizontalPodAutoscaler and a `replicas` value in your Deployment file would fight: every `kubectl apply` would reset the count. Remove the `replicas: 4` line from `k8s/api/deployment.yaml`. Because you used client-side `kubectl apply`, also remove it from the last-applied record first; otherwise the next apply would scale the API down to one replica:

   ```bash
   sed -i '/^  replicas: 4$/d' k8s/api/deployment.yaml
   KUBE_EDITOR="sed -i '/^  replicas:/d'" kubectl apply edit-last-applied deployment/api
   ```

3. Create `k8s/autoscaling/api-hpa.yaml`. It keeps 3 to 8 replicas and targets 60% of the CPU request (100m), and it waits 60 seconds of steady low load before it scales down (the default is 300 seconds):

   ```yaml
   apiVersion: autoscaling/v2
   kind: HorizontalPodAutoscaler
   metadata:
     name: api
   spec:
     scaleTargetRef:
       apiVersion: apps/v1
       kind: Deployment
       name: api
     minReplicas: 3
     maxReplicas: 8
     metrics:
     - type: Resource
       resource:
         name: cpu
         target:
           type: Utilization
           averageUtilization: 60
     behavior:
       scaleDown:
         stabilizationWindowSeconds: 60
   ```

   ```bash
   kubectl apply -f k8s/autoscaling/api-hpa.yaml
   kubectl get hpa api
   ```

   After a minute, `TARGETS` shows something like `cpu: 2%/60%`, and the HPA has scaled the API from four to three replicas, its minimum.

4. Create `k8s/autoscaling/load.yaml`, a load Pod that keeps six requests to the API's `/api/work` endpoint running at all times. Each request burns 300 ms of CPU. The `api-client` label lets it through the API's NetworkPolicy:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: load
     labels:
       tasklist.example.com/api-client: "true"
   spec:
     containers:
     - name: load
       image: busybox:1.37
       command:
       - /bin/sh
       - -c
       - |
         for i in 1 2 3 4 5 6; do
           while true; do wget -q -O /dev/null "http://api:8080/api/work?ms=300"; done &
         done
         wait
       resources:
         requests:
           cpu: 50m
           memory: 16Mi
         limits:
           memory: 64Mi
   ```

   ```bash
   kubectl apply -f k8s/autoscaling/load.yaml
   kubectl get hpa api --watch
   ```

   Within one to two minutes, `TARGETS` climbs far above 60% and `REPLICAS` rises, up to the maximum of 8. Press `Ctrl+C`, then look at the reasons the HPA gives:

   ```bash
   kubectl describe hpa api | tail -5
   kubectl get pods -l app.kubernetes.io/name=api -o wide
   ```

   The events say `New size: ...; reason: cpu resource utilization (percentage of request) above target`, and the new Pods are spread across both zones.

5. Stop the load and watch the API shrink:

   ```bash
   kubectl delete -f k8s/autoscaling/load.yaml --interactive=false
   kubectl get hpa api --watch
   ```

   CPU falls at once, but `REPLICAS` drops back to 3 only after the 60-second window, and usually about another minute for fresh metrics. Press `Ctrl+C` when it reaches 3.

## 3. Protect the API during disruptions

6. Create `k8s/api/pdb.yaml`. During voluntary disruptions, such as a drain, at least two API Pods must stay available:

   ```yaml
   apiVersion: policy/v1
   kind: PodDisruptionBudget
   metadata:
     name: api
   spec:
     minAvailable: 2
     selector:
       matchLabels:
         app.kubernetes.io/name: api
   ```

7. In `k8s/api/deployment.yaml`, add a `preStop` hook to the `api` container, just below `image:`. When a Pod is deleted, it is removed from the Service's endpoints while the hook runs, so the 5-second pause lets traffic move away before gunicorn receives `SIGTERM`:

   ```yaml
           lifecycle:
             preStop:
               sleep:
                 seconds: 5
   ```

   ```bash
   kubectl apply -f k8s/api/pdb.yaml -f k8s/api/deployment.yaml
   kubectl rollout status deployment/api
   kubectl get pdb api
   kubectl get deployment api
   ```

   The Deployment still has 3 replicas (the HPA's choice, not 1), and the PDB shows `MIN AVAILABLE 2` and `ALLOWED DISRUPTIONS 1`.

## 4. Drain a node under traffic

8. Postgres keeps its data on one node's disk, so it can't move. Drain the other worker:

   ```bash
   PG_NODE=$(kubectl get pod postgres-0 -o jsonpath='{.spec.nodeName}')
   if [ "$PG_NODE" = "lab-worker" ]; then DRAIN=lab-worker2; else DRAIN=lab-worker; fi
   echo "Postgres runs on $PG_NODE; you will drain $DRAIN"
   ```

9. Start a request loop on the node you keep. It calls the API five times a second and prints `ok` or `FAIL` for each call:

   ```bash
   kubectl run probe --image=busybox:1.37 --labels=tasklist.example.com/api-client=true \
     --overrides="{\"spec\":{\"nodeSelector\":{\"kubernetes.io/hostname\":\"$PG_NODE\"}}}" \
     -- /bin/sh -c 'while true; do if wget -q -T 2 -O /dev/null http://api:8080/api/tasks; then echo ok; else echo FAIL; fi; sleep 0.2; done'
   kubectl wait --for=condition=Ready pod/probe
   ```

10. In the second terminal, watch the budget:

    ```bash
    kubectl get pdb api --watch
    ```

11. In the first terminal, drain the node:

    ```bash
    kubectl drain $DRAIN --ignore-daemonsets --delete-emptydir-data --timeout=300s
    ```

    The node is cordoned first (`SchedulingDisabled`), then each Pod is evicted through the Eviction API. In the second terminal, `ALLOWED DISRUPTIONS` drops to 0 after the first API Pod is evicted and goes back to 1 only when its replacement is ready on the other node. If two API Pods were on the drained node, the drain output also shows `Cannot evict pod as it would violate the pod's disruption budget` and retries until the budget allows the second eviction. The drain ends with `node/<name> drained`.

12. Count the results of the request loop:

    ```bash
    kubectl logs probe | sort | uniq -c
    kubectl get pods -o wide
    ```

    Every line is `ok`, with no `FAIL`. All API Pods now run on the kept node. Two other things you may notice: if Redis ran on the drained node, `redis-0` is `Pending`, because its volume lives on that node's disk; and if the Envoy proxy moved, restart the `kubectl port-forward` to the Gateway from the Gateway API lab.

13. Bring the node back:

    ```bash
    kubectl uncordon $DRAIN
    kubectl get nodes
    ```

    Pods don't move back by themselves; new Pods, such as the next rollout or scale-up, use the node again. `redis-0` starts as soon as its node is schedulable.

14. Commit:

    ```bash
    git add k8s/autoscaling k8s/api && git commit -m "Autoscaling, PDB and preStop hook" && git push
    ```

## Check your work

- `kubectl describe hpa api` shows a scale-up for CPU above target and a later scale-down to 3.
- During the drain the PDB never allowed fewer than two available API Pods, and the drain finished.
- `kubectl logs probe | sort | uniq -c` shows only `ok` lines.

## Clean up

Make sure the node is uncordoned and stop the request loop. Keep the HPA, the PDB and metrics-server:

```bash
kubectl uncordon $DRAIN
kubectl delete pod probe --interactive=false
```

Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or you can recreate it from `kind/cluster.yaml`.
