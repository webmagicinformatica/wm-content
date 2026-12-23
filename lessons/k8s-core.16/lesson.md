# StatefulSets: stable names and storage for stateful apps

Run a database as a Deployment with three replicas and trouble starts quickly. The Pods get random names, so the replicas can't find each other by name. When one is replaced, its data stays behind on a disk it can no longer reach, or all three share one disk and overwrite each other. Stateful software needs each copy to keep **who it is** and **what it stores**. That is what a **StatefulSet** gives you.

Deployment Pods are like hotel guests: any free room will do. StatefulSet Pods are residents with their own flat number and their own storage room.

## Stable, ordered identities

A StatefulSet named `db` with three replicas creates Pods called **`db-0`, `db-1` and `db-2`**. The number is the Pod's **ordinal**. If `db-1` is deleted, or its node fails, the replacement is again called `db-1`, gets the same DNS name and is attached to the same storage, even on another node. (A disk that belongs to one zone can only be attached to a node in that zone.)

## A headless Service for stable DNS names

A StatefulSet needs a **headless Service**: a Service with `clusterIP: None`. It has no virtual IP; instead, DNS returns the Pods' own addresses, and every Pod gets its own name:

```
db-0.db.default.svc.cluster.local
db-1.db.default.svc.cluster.local
```

The pattern is `<pod>.<service>.<namespace>.svc.cluster.local`, and the StatefulSet names its Service in `serviceName`. A replica can now find the others, for example to join a cluster or to follow `db-0` as its primary.

## One volume per Pod

`volumeClaimTemplates` work like a Pod template for storage. For each Pod, the StatefulSet creates a **PersistentVolumeClaim** named `<template>-<pod>`, such as `data-db-0`, and a StorageClass provides the disk. The claim belongs to the ordinal, not to the Pod object, so it follows `db-0` wherever it runs.

By default the claims are **kept** when a Pod is deleted, when you scale down, and even when you delete the StatefulSet. Losing a database's data by accident is worse than paying for a disk you forgot. `persistentVolumeClaimRetentionPolicy` changes this with two settings, `whenDeleted` and `whenScaled`, each `Retain` (the default) or `Delete`.

## Ordering

| `podManagementPolicy` | Behaviour |
|---|---|
| **OrderedReady** (default) | Start `db-0`, wait until it is Ready, then `db-1`, and so on. Scale down and stop in reverse: highest ordinal first |
| **Parallel** | Start and stop all Pods at once, for apps that don't need an order |

Ordered start-up suits software where the first member creates the cluster and the others join it.

## Updates

With the default **RollingUpdate** strategy, a template change replaces Pods **one at a time from the highest ordinal down**: `db-2`, then `db-1`, then `db-0`, each waiting for the previous one to be Ready.

- **partition**: only Pods with an ordinal greater than or equal to the partition are updated. Set `partition: 2` and only `db-2` gets the new version, a staged rollout or canary. Lower the partition to continue.
- **maxUnavailable**: lets the controller update more than one Pod at a time, for faster rollouts. It is beta and on by default in current versions.
- **OnDelete** is also available: Pods update only when you delete them.

## Worked example

```yaml
apiVersion: v1
kind: Service
metadata:
  name: db
spec:
  clusterIP: None
  selector:
    app: db
  ports:
  - name: redis
    port: 6379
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
      - name: redis
        image: redis:8.12
        args: ["--appendonly", "yes"]
        ports:
        - name: redis
          containerPort: 6379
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
          storage: 1Gi
```

This gives three Redis Pods, `db-0` to `db-2`, each with its own 1 GiB claim and its own DNS name. Note what it doesn't do: the three are **independent**. Nothing makes `db-1` a replica of `db-0`. A StatefulSet gives identity and storage; **replication, failover and backups are still the application's job**.

## When to use one, and when not to build one yourself

StatefulSets suit databases, message queues and clustered systems that need a stable identity per member. Running a production database well also means replication, failover, backups, restores and careful upgrades. For that, prefer a mature **operator** for that database (a controller that encodes how to run it) or a **managed database service** from your cloud provider, rather than a hand-made StatefulSet.

## Try it

You need a cluster with a default StorageClass (kind has one) and kubectl.

1. Save the worked example as `db.yaml` and apply it. Watch the Pods start in order: `kubectl get pods -l app=db -w`. Press Ctrl+C when all three are Running.
2. List the claims: `kubectl get pvc`. You see `data-db-0`, `data-db-1` and `data-db-2`.
3. Write a key to `db-1`: `kubectl exec db-1 -- redis-cli set greeting hello`.
4. Delete the Pod: `kubectl delete pod db-1`. A new `db-1` appears. Read the key back: `kubectl exec db-1 -- redis-cli get greeting` prints `hello`.
5. Resolve a Pod's name: `kubectl run dns-test --rm -it --restart=Never --image=busybox:1.37 -- nslookup db-0.db.default.svc.cluster.local`.
6. Clean up: `kubectl delete statefulset db`, `kubectl delete service db`, then `kubectl delete pvc data-db-0 data-db-1 data-db-2`. The claims are not deleted with the StatefulSet.

## Common mistakes

- Forgetting the headless Service, so the per-Pod DNS names don't resolve.
- Expecting a StatefulSet to replicate data between Pods.
- Deleting the StatefulSet and being surprised by the claims left behind, or the reverse, deleting claims that held the only copy of the data.
- Running a production database as a hand-made StatefulSet when an operator or a managed service would handle failover and backups.

## Key terms

- **StatefulSet**: a controller for Pods with stable names, stable DNS and their own storage.
- **Ordinal**: the number in a StatefulSet Pod's name.
- **Headless Service**: a Service with `clusterIP: None`; DNS returns Pod addresses.
- **volumeClaimTemplates**: a template that creates one PersistentVolumeClaim per Pod.
- **Partition**: an ordinal below which Pods are not updated.
- **Operator**: a controller that runs a specific piece of software for you.
