# Lab: Pod priority and preemption

**Goal**

Fill the workers with low-priority Pods, then schedule a high-priority Pod that doesn't fit and watch the scheduler preempt (evict) a low-priority Pod to make room. Then see a priority class that never preempts, and the built-in classes that protect system Pods.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 20 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`, and `w2` has no taint left from the scheduling lab: `kubectl describe node w2 | grep Taints` shows `<none>`. If it shows `dedicated=batch:NoSchedule`, remove it with `kubectl taint node w2 dedicated=batch:NoSchedule-`.
- Open a terminal on `cp1` with `multipass shell cp1`.
- Watch the lesson "Taints, tolerations, topology spread constraints and Pod priority" first.

## Priority classes

1. Look at the built-in classes, then create two of your own:

   ```bash
   kubectl get priorityclass
   cat <<'EOF' | kubectl apply -f -
   apiVersion: scheduling.k8s.io/v1
   kind: PriorityClass
   metadata:
     name: low
   value: 1000
   description: "Batch work that may be preempted."
   ---
   apiVersion: scheduling.k8s.io/v1
   kind: PriorityClass
   metadata:
     name: high
   value: 100000
   description: "Customer-facing work."
   EOF
   kubectl get priorityclass
   ```

   The built-in `system-cluster-critical` and `system-node-critical` have values of about two billion; CoreDNS and other control plane add-ons use them so your workloads can never preempt them. Pods without a class get priority `0` (unless a class has `globalDefault: true`).

## Fill the workers

2. Run a low-priority Deployment whose Pods each request 1.5 CPUs. A worker has 2 CPUs, so only one fits per worker:

   ```bash
   kubectl create namespace prio
   cat <<'EOF' | kubectl apply -f -
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: batch
     namespace: prio
   spec:
     replicas: 2
     selector:
       matchLabels:
         app: batch
     template:
       metadata:
         labels:
           app: batch
       spec:
         priorityClassName: low
         containers:
           - name: work
             image: busybox:1.37
             command: ["sleep", "infinity"]
             resources:
               requests:
                 cpu: 1500m
   EOF
   kubectl -n prio get pods -o wide
   kubectl describe node w1 | grep -A 6 'Allocated resources'
   ```

   One `batch` Pod runs on each worker, and `w1`'s allocated CPU requests are now over 75%. `kubectl -n prio get pod -l app=batch -o jsonpath='{.items[0].spec.priority}'` prints `1000`: admission copied the class's value into the Pod.

## Preemption

3. In a second terminal (`multipass shell cp1`), watch the namespace:

   ```bash
   kubectl -n prio get pods -o wide -w
   ```

4. In the first terminal, run a high-priority Pod that requests 1 CPU, which no worker has free:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: checkout
     namespace: prio
   spec:
     priorityClassName: high
     containers:
       - name: app
         image: nginx:1.28
         resources:
           requests:
             cpu: "1"
   EOF
   ```

   In the watch, one `batch` Pod goes `Terminating`, and `checkout` goes from `Pending` to `Running` on that worker. The Deployment creates a replacement `batch` Pod, which stays `Pending`: there is no room left for it, and it can't preempt `checkout`, whose priority is higher.
5. Read what happened:

   ```bash
   kubectl -n prio get pod checkout -o wide
   kubectl -n prio get events --sort-by=.lastTimestamp | grep -iE 'preempt|FailedScheduling' | tail -4
   ```

   The events show `Preempted by pod ...` on the evicted `batch` Pod and `FailedScheduling ... Insufficient cpu` for the new `batch` Pod. Preemption respects graceful termination, and it tries to respect PodDisruptionBudgets but can still break them if there is no other choice.

## A class that never preempts

6. Delete `checkout`, then try again with a class that has `preemptionPolicy: Never`:

   ```bash
   kubectl -n prio delete pod checkout
   kubectl -n prio rollout status deployment/batch
   cat <<'EOF' | kubectl apply -f -
   apiVersion: scheduling.k8s.io/v1
   kind: PriorityClass
   metadata:
     name: high-no-preempt
   value: 100000
   preemptionPolicy: Never
   ---
   apiVersion: v1
   kind: Pod
   metadata:
     name: report
     namespace: prio
   spec:
     priorityClassName: high-no-preempt
     containers:
       - name: app
         image: nginx:1.28
         resources:
           requests:
             cpu: "1"
   EOF
   sleep 10
   kubectl -n prio get pods
   ```

   Both `batch` Pods are `Running` again and `report` stays `Pending`: it waits at the front of the scheduling queue, ahead of lower-priority Pods, but evicts nobody. Scale `batch` to 1 (`kubectl -n prio scale deployment batch --replicas=1`) and `report` starts.

**Check your work**

- `checkout` preempted a `batch` Pod and ran, and the replacement `batch` Pod stayed `Pending`.
- The events show `Preempted`.
- `report`, with `preemptionPolicy: Never`, waited until you freed room.

**Clean up**

```bash
kubectl delete namespace prio
kubectl delete priorityclass low high high-no-preempt
```

Keep the cluster for the next lab; stop the VMs with `multipass stop --all` between sessions.

**Troubleshooting**

- **Both `batch` Pods land on one worker, or one stays `Pending` at once.** Pods from earlier labs request CPU on a worker. Check `kubectl describe node w1 | grep -A 6 'Allocated resources'` and delete leftovers, or lower the request to `1200m`.
- **`checkout` runs without preempting anything.** A worker had a free CPU. Raise the `batch` request so less than 1 CPU is left on each worker.
- **`checkout` stays `Pending` with no preemption.** Check its `priorityClassName` is `high` and that `kubectl get priorityclass high` exists; a missing class makes admission reject the Pod instead.
