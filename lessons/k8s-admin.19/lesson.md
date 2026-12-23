# Persistent volumes for administrators: access modes, reclaim policies, binding and static provisioning

A team deletes a claim during a clean-up, and their database files go with it. Another team's claim stays `Pending` even though you can see free volumes in the cluster. Both problems come down to how PersistentVolumes (PVs) and PersistentVolumeClaims (PVCs) are matched and what happens when a claim goes away. This page covers access modes, static provisioning, the binding rules and reclaim policies.

## PV and PVC

- A **PersistentVolume** is a piece of storage in the cluster, created by an administrator or by a provisioner. It is cluster-wide.
- A **PersistentVolumeClaim** is a request for storage by a user, in a namespace. A Pod mounts the claim, never the PV directly.

When a claim and a volume match, Kubernetes **binds** them one to one.

## Access modes

| Mode | Short | Meaning |
|---|---|---|
| ReadWriteOnce | RWO | Read-write by Pods on **one node** |
| ReadOnlyMany | ROX | Read-only by many nodes |
| ReadWriteMany | RWX | Read-write by many nodes |
| ReadWriteOncePod | RWOP | Read-write by **one Pod** only (stable) |

The volume type decides what is possible. `hostPath` and `local` volumes are RWO only. NFS supports RWX. Most cloud block disks are RWO, and `ReadWriteOncePod` works with CSI volumes. Note that RWO allows several Pods on the same node; use RWOP when exactly one Pod may write.

## Static provisioning

Without a StorageClass that provisions, you create PVs by hand. A `hostPath` PV is fine for a lab; real clusters use NFS, a CSI volume handle or another network volume, because `hostPath` data stays on one node.

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: pv-small
  labels:
    tier: fast
spec:
  capacity:
    storage: 1Gi
  accessModes: ["ReadWriteOnce"]
  persistentVolumeReclaimPolicy: Retain
  storageClassName: manual
  hostPath:
    path: /mnt/data/pv-small
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-data
spec:
  accessModes: ["ReadWriteOnce"]
  storageClassName: manual
  resources:
    requests:
      storage: 1Gi
```

The claim must match the PV's `storageClassName`, request an access mode the PV offers and ask for no more than its capacity. Naming a class such as `manual` also stops the default StorageClass from being applied to the claim.

## How a claim picks a volume

Among the PVs with the same class, at least the requested size and the requested access mode, Kubernetes picks the **smallest** that fits. You can steer it:

- **Labels and a selector**: the claim adds `selector.matchLabels` (for example `tier: fast`) and only matching PVs are considered.
- **claimRef**: set `spec.claimRef` (name and namespace) on the PV to reserve it for one claim.
- **volumeName**: set `spec.volumeName` on the claim to ask for one PV by name.

A bound claim gets the whole PV, even if the PV is bigger than the request.

## Reclaim policies

`persistentVolumeReclaimPolicy` decides what happens when the claim is deleted:

- **Retain**: the PV and its data stay. The PV becomes `Released` and is **not** offered to new claims until an administrator acts.
- **Delete**: the PV and the backing storage are deleted. This is the usual default for dynamically provisioned volumes.
- **Recycle**: deprecated; don't use it.

For dynamic volumes the policy is copied from the StorageClass, but you can change it on a PV later, for example to `Retain` before a risky clean-up:

```bash
kubectl patch pv <pv-name> -p '{"spec":{"persistentVolumeReclaimPolicy":"Retain"}}'
```

## Reusing a Released PV

A Released PV still holds a `claimRef` to the old claim. After you have checked, kept or wiped the data, remove that reference:

```bash
kubectl patch pv pv-small --type json -p '[{"op":"remove","path":"/spec/claimRef"}]'
```

The PV becomes `Available` and can bind again.

## Local PVs and phases

A `local` PV is a disk or folder on one node, so it needs `nodeAffinity` to tell the scheduler where Pods using it must run:

```yaml
  local:
    path: /mnt/disks/ssd1
  nodeAffinity:
    required:
      nodeSelectorTerms:
      - matchExpressions:
        - key: kubernetes.io/hostname
          operator: In
          values: ["w1"]
```

Phases to know:

- **PVC**: `Pending` (no match yet), `Bound`, `Lost` (its PV disappeared).
- **PV**: `Available`, `Bound`, `Released` (claim deleted, not yet reclaimed), `Failed` (automatic reclamation failed).

## Worked example: three PVs, one claim

PVs of class `manual`, all RWO: `pv-2g` (2Gi), `pv-6g` (6Gi) and `pv-10g` (10Gi). A claim asks for 5Gi RWO in class `manual`. `pv-2g` is too small; of the other two, `pv-6g` is the smallest that fits, so the claim binds to it and gets all 6Gi. Delete the claim, and with `Retain`, `pv-6g` shows `Released` and keeps its files.

## Try it

1. Create the `pv-small` PV and the `app-data` claim above. Check both show `Bound`.
2. Delete the claim and run `kubectl get pv pv-small`: it shows `Released`.
3. Remove its `claimRef` with the patch command and check it is `Available`.
4. Clean up: `kubectl delete pv pv-small`, and remove `/mnt/data/pv-small` on the node if it was created.

## Exam tips

- Match three things between claim and PV: `storageClassName`, access mode and size.
- If a claim with no class won't bind to your static PV, a default StorageClass is probably being applied; set the class explicitly.
- `Retain` keeps data but leaves the PV `Released`; clear `claimRef` to reuse it.
- Read the columns of `kubectl get pv`: capacity, access modes, reclaim policy, status and claim.

## Key terms

- **PersistentVolume (PV)**: a cluster-wide piece of storage.
- **PersistentVolumeClaim (PVC)**: a namespaced request for storage.
- **Access mode**: how many nodes or Pods may mount a volume, and how.
- **Reclaim policy**: what happens to a PV after its claim is deleted.
- **claimRef**: the PV field that records, or reserves, its claim.
