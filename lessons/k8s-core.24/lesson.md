# PersistentVolumes, PersistentVolumeClaims and StorageClasses

Your database Pod is rescheduled to another node, and every row is gone, because its data lived in the Pod. You need storage that outlives Pods and follows the app around. But the person writing the app's manifest shouldn't need to know which cloud disk type, which zone or which storage system sits underneath. Kubernetes splits the problem in two: the app **asks** for storage, and the cluster **provides** it.

Think of it as a request to the storage department: a **PersistentVolumeClaim** says "20 GB, fast"; the **StorageClass** is the catalogue; the **PersistentVolume** is the actual locker you're given.

## The split

- A **PersistentVolume (PV)** is a piece of storage in the cluster: a cloud disk, a file share, a local disk. It is a cluster-wide object with a size, access modes and a reclaim policy.
- A **PersistentVolumeClaim (PVC)** is a request for storage by an app, in the app's namespace: a size, access modes and optionally a StorageClass.
- A **Pod** mounts the **PVC**, never the PV directly.

Kubernetes **binds** each claim to one matching volume. The binding is one-to-one: while the claim exists, no other claim gets that volume.

## Dynamic provisioning

Creating PVs by hand doesn't scale. Instead, a **StorageClass** describes a kind of storage and who creates it:

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast
provisioner: ebs.csi.aws.com
parameters:
  type: gp3
reclaimPolicy: Retain
volumeBindingMode: WaitForFirstConsumer
allowVolumeExpansion: true
```

- **provisioner**: the driver that creates volumes. Today this is almost always a **CSI driver** (Container Storage Interface, the standard plugin model for storage), such as the AWS EBS, Azure Disk or GCE Persistent Disk drivers. A local kind cluster uses the local-path provisioner.
- **parameters**: options for that driver, such as a disk type. They differ per driver; check its documentation.

When a PVC names a class, or names none and the cluster has a **default StorageClass**, the provisioner creates a new disk and a PV for it, and binds it to the claim. `kubectl get storageclass` marks the default with `(default)`.

### volumeBindingMode

- **Immediate**: create the volume as soon as the claim exists.
- **WaitForFirstConsumer**: wait until a Pod using the claim is scheduled, then create the disk **in the zone where the Pod landed**. Cloud disks are zonal, so this avoids a disk in one zone and a Pod that can only run in another. Prefer it.

## Access modes

| Mode | Short | Meaning |
|---|---|---|
| ReadWriteOnce | RWO | Read-write, mounted by **one node** at a time (Pods on that node can share it) |
| ReadOnlyMany | ROX | Read-only, by many nodes |
| ReadWriteMany | RWX | Read-write, by many nodes; needs **shared file storage** such as NFS or a cloud file service |
| ReadWriteOncePod | RWOP | Read-write, by **one Pod** only, in the whole cluster |

Block disks are usually RWO. If you ask for a mode the driver can't provide, the claim never binds.

## Reclaim policies

What happens to the volume when its claim is deleted?

- **Delete** (the default for dynamically provisioned volumes): the PV and the disk behind it are deleted. The data is gone.
- **Retain**: the PV stays, marked `Released`, with the data on the disk. An admin decides what to do with it. Use Retain for data you can't afford to lose by a mistaken `kubectl delete`.

## Growing and copying volumes

- **Expansion**: if the class has `allowVolumeExpansion: true`, raise `spec.resources.requests.storage` on the claim and the driver grows the volume. Volumes can grow, not shrink.
- **Snapshots**: with the CSI snapshot controller and a driver that supports it, a **VolumeSnapshot** object takes a point-in-time copy of a claim, and a new PVC can be created from it.
- **VolumeAttributesClass** lets you change attributes such as performance tiers of an existing volume, where the driver supports it.

## Worked example

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data
spec:
  accessModes: ["ReadWriteOnce"]
  storageClassName: standard
  resources:
    requests:
      storage: 1Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: pvc-demo
spec:
  containers:
  - name: app
    image: busybox:1.37
    command: ["sh", "-c", "date >> /data/visits.txt; cat /data/visits.txt; sleep 3600"]
    volumeMounts:
    - name: data
      mountPath: /data
  volumes:
  - name: data
    persistentVolumeClaim:
      claimName: data
```

Each time the Pod starts, it adds a line to `/data/visits.txt` and prints the file. Delete the Pod and create it again, and the earlier lines are still there.

## A PVC stuck in Pending

`kubectl get pvc` shows `Pending`, and `kubectl describe pvc data` shows events. The usual causes:

1. **No StorageClass**: the claim names none and the cluster has no default, or it names one that doesn't exist.
2. **No matching PV**: with static volumes, none has enough space or the right access mode.
3. **Waiting for the first consumer**: with WaitForFirstConsumer, the claim stays Pending until a Pod uses it. That's normal, not an error.

## Also worth knowing

On a kind cluster, the `standard` class keeps data in a folder on the node: fine for practice, not for production. Many cloud classes already use `WaitForFirstConsumer`; check yours with `kubectl get storageclass`.

## Try it

You need a cluster with a default StorageClass (kind has one, `standard`) and kubectl.

1. Run `kubectl get storageclass` and note the default and its binding mode.
2. Apply only the PVC from the example. Run `kubectl get pvc data`: it is Pending, waiting for a consumer.
3. Apply the Pod. Run `kubectl get pvc data` again: it is Bound. `kubectl get pv` shows the new volume and its reclaim policy.
4. Run `kubectl logs pvc-demo`, then `kubectl delete pod pvc-demo`, apply the Pod again, and read the logs: two lines now.
5. Clean up: `kubectl delete pod pvc-demo` and `kubectl delete pvc data`. With the Delete policy, the PV disappears too.

## Common mistakes

- Asking for ReadWriteMany from a block-disk class.
- Deleting a claim with the Delete policy and losing the data.
- Using Immediate binding with zonal disks, so Pods can't be scheduled next to their volume.
- Reading Pending as an error while the class is waiting for the first consumer.

## Key terms

- **PersistentVolume (PV)**: a piece of storage in the cluster.
- **PersistentVolumeClaim (PVC)**: an app's request for storage.
- **StorageClass**: a kind of storage and the provisioner that creates it.
- **CSI driver**: a storage plugin that follows the Container Storage Interface.
- **Access mode**: how many nodes or Pods may mount a volume, and how.
- **Reclaim policy**: what happens to a volume when its claim is deleted.
