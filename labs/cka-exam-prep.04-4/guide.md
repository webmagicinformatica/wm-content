# Lab: Drain a node safely with a PodDisruptionBudget and graceful termination

**Goal**

Take a worker out for maintenance without an outage: protect an app with a PodDisruptionBudget (PDB), watch `kubectl drain` respect it, see a too-strict PDB block the drain, give Pods time to finish with a `preStop` hook and `terminationGracePeriodSeconds`, and bring the node back.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 25 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready` (`kubectl get nodes` on `cp1`) and neither worker is cordoned.
- Open a terminal on `cp1` with `multipass shell cp1`.
- Watch the lesson "Disruptions and graceful shutdown: PodDisruptionBudgets, drains and termination" first.

## An app and its budget

1. Create a namespace and a four-replica Deployment. The `preStop` hook sleeps five seconds before nginx gets `SIGTERM`, giving the Service time to stop sending it traffic:

   ```bash
   kubectl create namespace maint
   cat <<'EOF' | kubectl apply -f -
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: shop
     namespace: maint
   spec:
     replicas: 4
     selector:
       matchLabels:
         app: shop
     template:
       metadata:
         labels:
           app: shop
       spec:
         terminationGracePeriodSeconds: 30
         containers:
           - name: nginx
             image: nginx:1.28
             lifecycle:
               preStop:
                 exec:
                   command: ["sh", "-c", "sleep 5"]
   EOF
   kubectl -n maint rollout status deployment/shop
   kubectl -n maint get pods -o wide
   ```

   Four Pods run, spread over `w1` and `w2`.
2. Allow at most one `shop` Pod to be down through voluntary disruptions:

   ```bash
   kubectl -n maint create poddisruptionbudget shop-pdb --selector=app=shop --max-unavailable=1
   kubectl -n maint get pdb shop-pdb
   ```

   `ALLOWED DISRUPTIONS` is `1`. A PDB limits evictions (drains, autoscaler scale-downs); it can't stop a node from crashing.

## Drain a worker

3. In a second terminal (`multipass shell cp1`), watch the Pods:

   ```bash
   kubectl -n maint get pods -o wide -w
   ```

4. In the first terminal, drain `w1`:

   ```bash
   kubectl drain w1 --ignore-daemonsets --delete-emptydir-data
   ```

   `drain` first cordons `w1` (no new Pods), then evicts its Pods through the Eviction API. In the watch, `w1`'s `shop` Pods go `Terminating` one at a time: the next eviction waits until a replacement is `Running` on `w2`, because the PDB allows only one unavailable. Each terminating Pod takes about five seconds (the `preStop` sleep). The command ends with `node/w1 drained`. `--ignore-daemonsets` is needed because DaemonSet Pods (Calico, kube-proxy) can't be moved; `--delete-emptydir-data` accepts that emptyDir data is lost.
5. Check:

   ```bash
   kubectl get nodes
   kubectl -n maint get pods -o wide
   ```

   `w1` is `Ready,SchedulingDisabled`, and all four `shop` Pods run on `w2`.

## A budget that blocks the drain

6. Bring `w1` back and make the budget impossible to meet:

   ```bash
   kubectl uncordon w1
   kubectl -n maint scale deployment shop --replicas=2
   kubectl -n maint patch pdb shop-pdb --type=json -p='[{"op":"remove","path":"/spec/maxUnavailable"},{"op":"add","path":"/spec/minAvailable","value":2}]'
   kubectl -n maint get pdb shop-pdb
   ```

   `MIN AVAILABLE` is `2` and `ALLOWED DISRUPTIONS` is `0`: with two replicas, no Pod may go.
7. Drain `w2`, which runs both Pods, with a timeout:

   ```bash
   kubectl drain w2 --ignore-daemonsets --delete-emptydir-data --timeout=60s
   ```

   It repeats `error when evicting pods/"shop-..." -n "maint" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.` and gives up after 60 seconds. The node stays cordoned. This is a common exam scenario: read the message, then fix the cause (scale up, or relax the PDB), never force-delete in production.
8. Fix it by scaling up so the budget allows a disruption, then drain again:

   ```bash
   kubectl -n maint scale deployment shop --replicas=3
   kubectl -n maint get pdb shop-pdb
   kubectl drain w2 --ignore-daemonsets --delete-emptydir-data --timeout=120s
   ```

   After a few seconds `ALLOWED DISRUPTIONS` is `1`. The new third Pod starts on `w1`, because `w2` is still cordoned from the failed drain. The drain then evicts `w2`'s Pods one at a time as replacements start on `w1`, and ends with `node/w2 drained`.
9. Bring the node back:

   ```bash
   kubectl uncordon w2
   kubectl get nodes
   ```

   Both workers are `Ready` without `SchedulingDisabled`. Uncordoning doesn't move Pods back; new Pods will use `w2` again.

**Check your work**

- The first drain evicted `w1`'s Pods one at a time and ended with `node/w1 drained`.
- With `minAvailable: 2` and two replicas, the drain of `w2` failed with the disruption budget message.
- After scaling to three, the drain worked, and both nodes are uncordoned.

**Clean up**

```bash
kubectl delete namespace maint
kubectl get nodes
```

Check neither node shows `SchedulingDisabled`. Keep the cluster for the next lab; stop the VMs with `multipass stop --all` between sessions.

**Troubleshooting**

- **`drain` says `cannot delete Pods not managed by ReplicationController, ReplicaSet, Job, DaemonSet or StatefulSet`.** A bare Pod from an earlier lab is on the node. Delete it, or add `--force` (it won't be recreated).
- **`drain` stops at Calico or kube-proxy Pods.** Add `--ignore-daemonsets`.
- **The PDB patch fails.** A PDB can't have both `minAvailable` and `maxUnavailable`; the JSON patch removes one and adds the other in one call. Check with `kubectl -n maint get pdb shop-pdb -o yaml`.
