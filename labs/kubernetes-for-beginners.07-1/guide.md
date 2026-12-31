# Lab: Steer Pods with labels, affinity, taints and spread

**Goal:** label the two worker nodes as pretend zones, place Pods with `nodeSelector` and node affinity, spread the API across zones, keep Pods apart with anti-affinity, reserve a node with a taint, and watch a high-priority Pod preempt a low-priority one.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue from the previous lab: the Tasklist app runs in `tasklist` with the API on Postgres. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`. All files go in a new folder, `k8s/scheduling/`.

## 1. Label the nodes and use nodeSelector

1. Give each worker a pretend zone and a disk type, and look at the result:

   ```bash
   kubectl label node lab-worker topology.kubernetes.io/zone=zone-a disktype=ssd
   kubectl label node lab-worker2 topology.kubernetes.io/zone=zone-b disktype=hdd
   kubectl get nodes -L topology.kubernetes.io/zone,disktype
   ```

   `topology.kubernetes.io/zone` is the well-known label that cloud providers set on real nodes; here you set it by hand. The control-plane node has no zone, and it carries the taint `node-role.kubernetes.io/control-plane:NoSchedule`, so your Pods never land on it.

2. Create `k8s/scheduling/placement-test.yaml`, a Pod that must run on an `ssd` node:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: placement-test
   spec:
     nodeSelector:
       disktype: ssd
     containers:
     - name: main
       image: busybox:1.37
       command: ["sleep", "3600"]
       resources:
         requests:
           cpu: 10m
           memory: 16Mi
         limits:
           memory: 32Mi
   ```

   ```bash
   kubectl apply -f k8s/scheduling/placement-test.yaml
   kubectl get pod placement-test -o wide
   ```

   The `NODE` column shows `lab-worker`, the only `ssd` node.

3. Ask for a disk type no node has:

   ```bash
   kubectl delete -f k8s/scheduling/placement-test.yaml --interactive=false
   sed -i 's/disktype: ssd/disktype: nvme/' k8s/scheduling/placement-test.yaml
   kubectl apply -f k8s/scheduling/placement-test.yaml
   kubectl get pod placement-test
   kubectl describe pod placement-test | tail -3
   ```

   The Pod stays `Pending`. The `FailedScheduling` event counts every node and gives its reason: one node has the control-plane taint, two "didn't match Pod's node affinity/selector". Reading this line is the fastest way to explain any `Pending` Pod. Delete it:

   ```bash
   kubectl delete -f k8s/scheduling/placement-test.yaml --interactive=false
   ```

## 2. Required and preferred node affinity

4. Create `k8s/scheduling/affinity-test.yaml`. The required rule allows both zones; the preferred rule adds score to `hdd` nodes:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: affinity-test
   spec:
     affinity:
       nodeAffinity:
         requiredDuringSchedulingIgnoredDuringExecution:
           nodeSelectorTerms:
           - matchExpressions:
             - key: topology.kubernetes.io/zone
               operator: In
               values: ["zone-a", "zone-b"]
         preferredDuringSchedulingIgnoredDuringExecution:
         - weight: 80
           preference:
             matchExpressions:
             - key: disktype
               operator: In
               values: ["hdd"]
     containers:
     - name: main
       image: busybox:1.37
       command: ["sleep", "3600"]
       resources:
         requests:
           cpu: 10m
           memory: 16Mi
         limits:
           memory: 32Mi
   ```

   ```bash
   kubectl apply -f k8s/scheduling/affinity-test.yaml
   kubectl get pod affinity-test -o wide
   ```

   It normally lands on `lab-worker2`, the `hdd` node. A preference is only a score: if that node were full, the Pod would still run on `lab-worker`. A required rule that no node meets leaves the Pod `Pending`, like the `nvme` test. Delete the Pod:

   ```bash
   kubectl delete -f k8s/scheduling/affinity-test.yaml --interactive=false
   ```

## 3. Spread the API across zones

5. In `k8s/api/deployment.yaml`, set `replicas: 4` and add `topologySpreadConstraints` to the Pod spec, just above `containers:`:

   ```yaml
       spec:
         topologySpreadConstraints:
         - maxSkew: 1
           topologyKey: topology.kubernetes.io/zone
           whenUnsatisfiable: DoNotSchedule
           nodeTaintsPolicy: Honor
           labelSelector:
             matchLabels:
               app.kubernetes.io/name: api
           matchLabelKeys:
           - pod-template-hash
         containers:
   ```

   `maxSkew: 1` means the zone counts may differ by at most one. `nodeTaintsPolicy: Honor` leaves out nodes whose taints the Pod doesn't tolerate, including a cordoned node; you rely on that when you drain a node in the next lab. `matchLabelKeys: [pod-template-hash]` makes each rollout count only its own Pods, so Pods of the old version that are about to go don't skew the placement of the new ones.

   ```bash
   kubectl apply -f k8s/api/deployment.yaml
   kubectl rollout status deployment/api
   kubectl get pods -l app.kubernetes.io/name=api -o wide
   ```

   Two API Pods run on `lab-worker` (`zone-a`) and two on `lab-worker2` (`zone-b`).

## 4. Keep Pods apart with anti-affinity

6. Create `k8s/scheduling/anti-affinity-test.yaml`, a Deployment that allows at most one of its Pods per node, with three replicas:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: one-per-node
   spec:
     replicas: 3
     selector:
       matchLabels:
         app.kubernetes.io/name: one-per-node
     template:
       metadata:
         labels:
           app.kubernetes.io/name: one-per-node
       spec:
         affinity:
           podAntiAffinity:
             requiredDuringSchedulingIgnoredDuringExecution:
             - topologyKey: kubernetes.io/hostname
               labelSelector:
                 matchLabels:
                   app.kubernetes.io/name: one-per-node
         containers:
         - name: main
           image: busybox:1.37
           command: ["sleep", "3600"]
           resources:
             requests:
               cpu: 10m
               memory: 16Mi
             limits:
               memory: 32Mi
   ```

   ```bash
   kubectl apply -f k8s/scheduling/anti-affinity-test.yaml
   sleep 10
   kubectl get pods -l app.kubernetes.io/name=one-per-node -o wide
   kubectl describe $(kubectl get pods -l app.kubernetes.io/name=one-per-node --field-selector=status.phase=Pending -o name) | tail -3
   ```

   Two Pods run, one per worker; the third stays `Pending`, and its event says two nodes "didn't match pod anti-affinity rules". There are only two worker nodes, so the rule can't be met. Delete the test:

   ```bash
   kubectl delete -f k8s/scheduling/anti-affinity-test.yaml --interactive=false
   ```

## 5. Reserve a node with a taint

7. Taint `lab-worker2` for batch work and label it, so batch Pods can also be told to go there:

   ```bash
   kubectl taint node lab-worker2 dedicated=batch:NoSchedule
   kubectl label node lab-worker2 dedicated=batch
   kubectl rollout restart deployment/web
   kubectl rollout status deployment/web
   kubectl get pods -l app.kubernetes.io/name=web -o wide
   ```

   All three new `web` Pods run on `lab-worker`. Pods that were already on `lab-worker2`, such as two API Pods, stay there: `NoSchedule` affects only new Pods, while `NoExecute` would also evict running Pods.

8. Create `k8s/scheduling/batch-worker.yaml`. The toleration lets its Pods onto the tainted node, and the node affinity makes them go there:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: batch-worker
   spec:
     replicas: 2
     selector:
       matchLabels:
         app.kubernetes.io/name: batch-worker
     template:
       metadata:
         labels:
           app.kubernetes.io/name: batch-worker
       spec:
         tolerations:
         - key: dedicated
           operator: Equal
           value: batch
           effect: NoSchedule
         affinity:
           nodeAffinity:
             requiredDuringSchedulingIgnoredDuringExecution:
               nodeSelectorTerms:
               - matchExpressions:
                 - key: dedicated
                   operator: In
                   values: ["batch"]
         containers:
         - name: main
           image: busybox:1.37
           command: ["sleep", "3600"]
           resources:
             requests:
               cpu: 10m
               memory: 16Mi
             limits:
               memory: 32Mi
   ```

   ```bash
   kubectl apply -f k8s/scheduling/batch-worker.yaml
   kubectl get pods -l app.kubernetes.io/name=batch-worker -o wide
   ```

   Both Pods run on `lab-worker2`. A toleration alone only allows the node; you need the affinity too, or the Pods could land anywhere.

## 6. Priority and preemption

9. To fill a node in a predictable way, advertise a made-up extended resource, `example.com/slot`, with two units on `lab-worker`:

   ```bash
   kubectl patch node lab-worker --subresource=status --type=json \
     -p '[{"op":"add","path":"/status/capacity/example.com~1slot","value":"2"}]'
   until kubectl get node lab-worker -o jsonpath='{.status.allocatable}' | grep -q example.com/slot; do sleep 2; done
   kubectl get node lab-worker -o jsonpath='{.status.allocatable}'; echo
   ```

   The output includes `"example.com/slot":"2"`. Extended resources are counted like CPU, and only `lab-worker` has any.

10. Create `k8s/scheduling/priority.yaml` with two PriorityClasses and a low-priority Deployment whose two Pods take both slots:

    ```yaml
    apiVersion: scheduling.k8s.io/v1
    kind: PriorityClass
    metadata:
      name: lab-low
    value: 1000
    globalDefault: false
    description: "Lab: work that may be preempted."
    ---
    apiVersion: scheduling.k8s.io/v1
    kind: PriorityClass
    metadata:
      name: lab-high
    value: 100000
    globalDefault: false
    description: "Lab: work that may preempt lab-low Pods."
    ---
    apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: filler
    spec:
      replicas: 2
      selector:
        matchLabels:
          app.kubernetes.io/name: filler
      template:
        metadata:
          labels:
            app.kubernetes.io/name: filler
        spec:
          priorityClassName: lab-low
          terminationGracePeriodSeconds: 2
          containers:
          - name: main
            image: busybox:1.37
            command: ["sleep", "3600"]
            resources:
              requests:
                cpu: 10m
                memory: 16Mi
                example.com/slot: "1"
              limits:
                memory: 32Mi
                example.com/slot: "1"
    ```

    And `k8s/scheduling/urgent.yaml`, a high-priority Pod that needs one slot:

    ```yaml
    apiVersion: v1
    kind: Pod
    metadata:
      name: urgent
    spec:
      priorityClassName: lab-high
      containers:
      - name: main
        image: busybox:1.37
        command: ["sleep", "3600"]
        resources:
          requests:
            cpu: 10m
            memory: 16Mi
            example.com/slot: "1"
          limits:
            memory: 32Mi
            example.com/slot: "1"
    ```

    ```bash
    kubectl apply -f k8s/scheduling/priority.yaml
    kubectl rollout status deployment/filler
    kubectl apply -f k8s/scheduling/urgent.yaml
    sleep 10
    kubectl get pods -l app.kubernetes.io/name=filler -o wide
    kubectl get pod urgent -o wide
    kubectl get events --field-selector reason=Preempted
    ```

    The node was full, so the scheduler evicted one `filler` Pod to make room (its short `terminationGracePeriodSeconds` frees the slot quickly): the `Preempted` event names the node. `urgent` runs on `lab-worker`, and the Deployment's replacement `filler` Pod stays `Pending` because no slot is free. Higher priority wins the slot; it does not get extra capacity.

11. Commit the files:

    ```bash
    git add k8s/scheduling k8s/api/deployment.yaml && git commit -m "Scheduling: spread, taints and priority" && git push
    ```

## Check your work

- `kubectl get pods -l app.kubernetes.io/name=api -o wide` shows two API Pods in each pretend zone.
- The only new Pods on the tainted `lab-worker2` are the `batch-worker` Pods.
- You have read a `FailedScheduling` event and a `Preempted` event.

## Clean up

Remove the taint, the test workloads, the PriorityClasses and the extended resource. Keep the zone and disk labels and the API's spread constraint, which the next lab uses:

```bash
kubectl delete -f k8s/scheduling/urgent.yaml -f k8s/scheduling/priority.yaml -f k8s/scheduling/batch-worker.yaml --interactive=false
kubectl taint node lab-worker2 dedicated=batch:NoSchedule-
kubectl label node lab-worker2 dedicated-
kubectl patch node lab-worker --subresource=status --type=json \
  -p '[{"op":"remove","path":"/status/capacity/example.com~1slot"}]'
```

The trailing `-` removes a taint or a label. Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or you can recreate it from `kind/cluster.yaml`.
