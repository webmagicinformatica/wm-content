# StorageClasses in depth: provisioners, the default class, volumeBindingMode and expansion

A developer creates a PersistentVolumeClaim, and it sits in `Pending` for ten minutes. Nobody created a volume by hand, and nobody should have to. Dynamic provisioning is meant to make the disk appear on its own. When it doesn't, the answer is almost always in the StorageClass. This page covers what a StorageClass holds, how the default class works, when volumes are created, and how to grow them.

## What a StorageClass is

A StorageClass (`storage.k8s.io/v1`) is a recipe for volumes. It is cluster-wide, not in a namespace, so every team chooses from the same list. A claim that names the class gets a new PersistentVolume (PV) made to that recipe. The main fields:

| Field | Meaning |
|---|---|
| `provisioner` | Which driver creates the volumes, usually a CSI driver |
| `parameters` | Driver-specific settings, such as a disk type |
| `reclaimPolicy` | What happens to the volume when the claim is deleted: `Delete` (the default) or `Retain` |
| `volumeBindingMode` | `Immediate` (the default) or `WaitForFirstConsumer` |
| `allowVolumeExpansion` | Whether claims of this class may grow |

Examples of provisioners: `ebs.csi.aws.com` for Amazon EBS disks, or `rancher.io/local-path`, the local-path provisioner often used in labs, which creates folders on the node's own disk.

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast
provisioner: ebs.csi.aws.com
parameters:
  type: gp3
reclaimPolicy: Delete
volumeBindingMode: WaitForFirstConsumer
allowVolumeExpansion: true
```

A provisioner name in a class does nothing on its own: the driver must be installed in the cluster. `kubectl get csidrivers` lists the CSI drivers that are. Provisioners that aren't CSI drivers, such as `rancher.io/local-path`, don't appear there; check their Pods instead (for local-path, `kubectl -n local-path-storage get pods`).

## The default class

One class can be marked as the default with an annotation:

```bash
kubectl patch storageclass local-path \
  -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'
kubectl get storageclass        # the default shows "(default)" after its name
```

Then:

- A claim with **no** `storageClassName` gets the default class.
- A claim with `storageClassName: ""` asks for **no** class: it only binds to a PV you created by hand with no class.
- A claim naming a class uses that class.

Keep only one default. To change it, set the annotation to `"false"` on the old class and `"true"` on the new one.

## When the volume is created: volumeBindingMode

- **Immediate**: the volume is created as soon as the claim exists. The provisioner doesn't know where the Pod will run, so a disk can land in a zone or on a node the Pod can't use.
- **WaitForFirstConsumer**: provisioning waits until a Pod that uses the claim is scheduled. The volume is then created where that Pod runs. Until then, the claim stays `Pending`, and its events say it is waiting for the first consumer. That is normal.

Use `WaitForFirstConsumer` for anything tied to a zone or a node, including local storage.

## Reclaim policy

For dynamically provisioned volumes, the class's `reclaimPolicy` is copied to each PV. With `Delete`, deleting the claim deletes the PV and the backing disk, and the data is gone. Use a class with `Retain` for data you must keep after a claim is removed.

## Expanding a claim

If the class has `allowVolumeExpansion: true`, you grow a claim by raising its request:

```bash
kubectl patch pvc data -p '{"spec":{"resources":{"requests":{"storage":"20Gi"}}}}'
```

The driver must support expansion, and claims can only grow, never shrink. Watch progress with `kubectl describe pvc data`: its conditions and events show when the resize has finished, and most CSI drivers resize the file system while the Pod keeps running.

## Worked example: a stuck Pending claim

`kubectl describe pvc data` shows `Pending`. Read the events and match them:

1. **"no persistent volumes available for this claim and no storage class is set"**: there is no default class and the claim names none. Set a default, or name a class.
2. **Waiting for a volume to be created by the external provisioner**, for a long time: the provisioner named in the class isn't installed or isn't running. Check `kubectl get csidrivers` (CSI drivers only) and the provisioner's Pods.
3. **"waiting for first consumer to be created before binding"**: the class uses `WaitForFirstConsumer`. Create the Pod; the claim binds when it is scheduled.

## Try it

1. Run `kubectl get storageclass` and note the default and its binding mode.
2. Create a 1Gi claim named `data` with no `storageClassName`, and run `kubectl get pvc data`.
3. If it is `Pending` with "waiting for first consumer", create a Pod that mounts it and watch the claim turn `Bound`.
4. Clean up: delete the Pod, then `kubectl delete pvc data`. With `Delete` reclaim, the PV goes too.

## Exam tips

- `kubectl get sc` shows the provisioner, reclaim policy, binding mode and expansion for every class in one table.
- A `Pending` claim with `WaitForFirstConsumer` is not broken until a Pod using it exists.
- `storageClassName: ""` and leaving the field out mean different things.
- To expand, the class needs `allowVolumeExpansion: true`; edit the claim, not the PV.

## Key terms

- **StorageClass**: a recipe for dynamically provisioned volumes.
- **Provisioner**: the driver that creates volumes for a class.
- **Default class**: the class used by claims that name none.
- **WaitForFirstConsumer**: provisioning that waits for the Pod to be scheduled.
- **Volume expansion**: growing a claim by raising its storage request.
