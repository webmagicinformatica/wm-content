# Lab: Run a StatefulSet with stable names and storage, and a Pod with init and sidecar containers

**Goal:** run a three-replica StatefulSet behind a headless Service, see its ordered start, stable Pod names, per-Pod DNS names and per-Pod volumes that survive a restart, then build a Pod with an init container and a native sidecar container.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lessons "Multi-container Pods: init containers and sidecar containers" and "StatefulSets: stable names and storage for stateful apps" first.

## 1. A StatefulSet and its headless Service

1. Write the headless Service and the StatefulSet. Each Pod writes its own name into a file on its own volume, then sleeps:

   ```bash
   cat > db.yaml <<'YAML'
   apiVersion: v1
   kind: Service
   metadata:
     name: db
   spec:
     clusterIP: None
     selector:
       app: db
     ports:
       - port: 80
   ---
   apiVersion: apps/v1
   kind: StatefulSet
   metadata:
     name: db
   spec:
     serviceName: db
     replicas: 3
     selector:
       matchLabels:
         app: db
     template:
       metadata:
         labels:
           app: db
       spec:
         containers:
           - name: db
             image: busybox:1.37
             command: ["sh", "-c", "[ -f /data/first-seen ] || hostname > /data/first-seen; sleep 3600"]
             volumeMounts:
               - name: data
                 mountPath: /data
     volumeClaimTemplates:
       - metadata:
           name: data
         spec:
           accessModes: ["ReadWriteOnce"]
           resources:
             requests:
               storage: 100Mi
   YAML
   kubectl apply -f db.yaml
   kubectl get pods -l app=db -w
   ```

   Watch the Pods start one at a time, in order: `db-0` is `Running` before `db-1` is created, then `db-2`. Press **Ctrl+C** when all three are `Running`.
2. Look at the claims the StatefulSet made from its template:

   ```bash
   kubectl get pvc
   ```

   You see `data-db-0`, `data-db-1` and `data-db-2`, all `Bound`: one volume per Pod, named `<template>-<pod>`.

## 2. Stable names and identity

3. Each Pod gets a DNS name through the headless Service. Look them up from a test Pod:

   ```bash
   kubectl run dns-test --image=busybox:1.37 --restart=Never -- sleep 600
   kubectl wait --for=condition=Ready pod/dns-test --timeout=60s
   kubectl exec dns-test -- nslookup db-0.db.kcna.svc.cluster.local
   kubectl exec dns-test -- nslookup db.kcna.svc.cluster.local
   ```

   `db-0.db.kcna.svc.cluster.local` resolves to one Pod IP. `db.kcna.svc.cluster.local` returns all three Pod IPs, because a headless Service has no virtual IP. Applications in the namespace can also use the short names `db-0.db` and `db`; busybox's `nslookup` doesn't apply the DNS search list reliably, so use full names with it.
4. Delete `db-1` and see what comes back:

   ```bash
   kubectl exec db-1 -- cat /data/first-seen
   kubectl delete pod db-1
   kubectl wait --for=condition=Ready pod/db-1 --timeout=90s
   kubectl get pods -l app=db
   kubectl exec db-1 -- cat /data/first-seen
   ```

   The replacement has the same name, `db-1`, mounts the same claim `data-db-1`, and the file still says `db-1`. A Deployment's replacement Pod would get a new random name and, with an emptyDir, an empty volume.
5. Scale down and see the volumes stay:

   ```bash
   kubectl scale statefulset db --replicas=1
   kubectl get pods -l app=db
   kubectl get pvc
   ```

   `db-2` goes first, then `db-1` (reverse order). All three claims are still there: by default a StatefulSet keeps its volumes when it scales down or is deleted, so the data is safe.

## 3. An init container and a native sidecar

6. Write a Pod with three containers. The init container runs first and must finish; the sidecar is declared under `initContainers` with `restartPolicy: Always`, so it starts before the app and keeps running next to it:

   ```bash
   cat > sidecar-pod.yaml <<'YAML'
   apiVersion: v1
   kind: Pod
   metadata:
     name: app-with-sidecar
   spec:
     initContainers:
       - name: setup
         image: busybox:1.37
         command: ["sh", "-c", "echo 'config ready' > /work/config.txt"]
         volumeMounts:
           - name: work
             mountPath: /work
       - name: log-shipper
         image: busybox:1.37
         restartPolicy: Always
         command: ["sh", "-c", "touch /work/app.log; tail -F /work/app.log"]
         volumeMounts:
           - name: work
             mountPath: /work
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "cat /work/config.txt; while true; do echo \"$(date) request served\" >> /work/app.log; sleep 5; done"]
         volumeMounts:
           - name: work
             mountPath: /work
     volumes:
       - name: work
         emptyDir: {}
   YAML
   kubectl apply -f sidecar-pod.yaml
   kubectl get pod app-with-sidecar -w
   ```

   The STATUS goes through `Init:0/2` and `Init:1/2` to `Running`, and READY ends at `2/2`: the app and the sidecar. The finished init container doesn't count. Press **Ctrl+C**.
7. Read each container's output:

   ```bash
   kubectl logs app-with-sidecar -c setup
   kubectl logs app-with-sidecar -c app
   sleep 10
   kubectl logs app-with-sidecar -c log-shipper
   ```

   `setup` printed nothing to the log (it wrote a file), `app` printed `config ready`, and the sidecar shows the `request served` lines the app wrote to the shared volume. That is the sidecar pattern: a helper (log shipper, proxy, agent) sharing the Pod's volumes and network. Native sidecars (stable since Kubernetes v1.33) start before the app and stop after it.

## Check your work

- `kubectl exec db-1 -- cat /data/first-seen` printed `db-1` after the Pod was replaced.
- `kubectl get pvc` still listed three claims after scaling to one replica.
- `app-with-sidecar` showed `2/2` and the sidecar's log shows the app's lines.

## Clean up

```bash
kubectl delete pod app-with-sidecar dns-test
kubectl delete -f db.yaml
kubectl delete pvc data-db-0 data-db-1 data-db-2
```

Deleting the claims deletes their volumes (the `standard` StorageClass's reclaim policy is `Delete`). Keep `web`. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **`db-0` stays `Pending`.** Run `kubectl describe pvc data-db-0`. kind's local-path provisioner creates the volume when the Pod is scheduled; wait a minute. If the claim reports no StorageClass, check `kubectl get storageclass` shows `standard (default)`.
- **`nslookup db-0.db.kcna.svc.cluster.local` fails.** The Pod isn't `Ready` yet, or `serviceName` in the StatefulSet doesn't match the Service name `db`.
- **`app-with-sidecar` is rejected with an unknown field `restartPolicy`.** Your cluster is older than v1.29. kind v0.33.0 runs v1.37, so recreate the cluster as in the first lab.
