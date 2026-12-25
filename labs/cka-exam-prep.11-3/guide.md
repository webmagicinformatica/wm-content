# Lab: Administer StorageClasses: binding mode, reclaim policy, the default class, expansion and access modes

**Goal**

Work with StorageClasses the way an administrator does: add a class with the `Retain` policy and compare it with the default, see why an `Immediate` class fails with a node-local provisioner, switch which class is the default, see a claim expansion refused, and use the `ReadWriteOncePod` access mode.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 25 minutes.
- **Cost:** free.

**Before you start**

- You did the lab "Static and dynamic persistent volumes": the local-path provisioner is installed and `local-path` is the default StorageClass (`kubectl get storageclass` shows `local-path (default)`).
- Open a terminal on `cp1` with `multipass shell cp1`.
- Watch the lessons "StorageClasses in depth" and "Persistent volumes for administrators" first.

## Two more classes

1. Look at the existing class, then add two with the same provisioner but different settings:

   ```bash
   kubectl get storageclass local-path -o yaml | grep -E 'provisioner|reclaimPolicy|volumeBindingMode|allowVolumeExpansion|is-default'
   cat <<'EOF' | kubectl apply -f -
   apiVersion: storage.k8s.io/v1
   kind: StorageClass
   metadata:
     name: local-retain
   provisioner: rancher.io/local-path
   reclaimPolicy: Retain
   volumeBindingMode: WaitForFirstConsumer
   ---
   apiVersion: storage.k8s.io/v1
   kind: StorageClass
   metadata:
     name: local-immediate
   provisioner: rancher.io/local-path
   reclaimPolicy: Delete
   volumeBindingMode: Immediate
   EOF
   kubectl get storageclass
   ```

   `local-path` has `reclaimPolicy: Delete` and `volumeBindingMode: WaitForFirstConsumer`, and is marked default by the annotation `storageclass.kubernetes.io/is-default-class: "true"`. The new classes show their own policy and mode. Most class fields can't be changed after creation; you make a new class instead.

## Binding mode

2. Create one claim in each class, with no Pod:

   ```bash
   kubectl create namespace stor
   for sc in local-path local-retain local-immediate; do
   cat <<EOF | kubectl apply -f -
   apiVersion: v1
   kind: PersistentVolumeClaim
   metadata:
     name: claim-$sc
     namespace: stor
   spec:
     storageClassName: $sc
     accessModes: ["ReadWriteOnce"]
     resources:
       requests:
         storage: 100Mi
   EOF
   done
   sleep 15
   kubectl -n stor get pvc
   kubectl -n stor describe pvc claim-local-path | tail -2
   kubectl -n stor describe pvc claim-local-immediate | tail -3
   ```

   All three are `Pending`, for different reasons. `claim-local-path` and `claim-local-retain` say `waiting for first consumer to be created before binding`: the volume is made when a Pod using the claim is scheduled, on that Pod's node. `claim-local-immediate` asks for a volume at once, and its events show `ProvisioningFailed` with `configuration error, no node was specified`: a node-local provisioner can't create a volume before it knows the node. That's why node-local and zonal storage use `WaitForFirstConsumer`.
3. Remove the `Immediate` experiment, then use the other two claims in one Pod:

   ```bash
   kubectl -n stor delete pvc claim-local-immediate
   kubectl delete storageclass local-immediate
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: user
     namespace: stor
   spec:
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "echo keep-me > /retain/file; sleep 3600"]
         volumeMounts:
           - { name: a, mountPath: /delete }
           - { name: b, mountPath: /retain }
     volumes:
       - name: a
         persistentVolumeClaim: { claimName: claim-local-path }
       - name: b
         persistentVolumeClaim: { claimName: claim-local-retain }
   EOF
   kubectl -n stor wait --for=condition=Ready pod/user --timeout=120s
   kubectl -n stor get pvc
   kubectl get pv
   ```

   Both claims are `Bound`. `kubectl get pv` shows two volumes with RECLAIM POLICY `Delete` and `Retain`.

## Reclaim policy

4. Delete the Pod and both claims:

   ```bash
   kubectl -n stor delete pod user
   kubectl -n stor delete pvc claim-local-path claim-local-retain
   sleep 10
   kubectl get pv
   ```

   The `Delete` volume is gone, with its data. The `Retain` volume stays, with STATUS `Released`: its data is kept and it won't bind to a new claim until an administrator cleans it up (as in the static volume lab: clear `claimRef`, or delete it and the data by hand).
5. Remove the retained volume and note its folder:

   ```bash
   RPV=$(kubectl get pv -o jsonpath='{.items[?(@.spec.storageClassName=="local-retain")].metadata.name}')
   kubectl get pv "$RPV" -o jsonpath='{.spec.local.path}{.spec.hostPath.path}{" on "}{.spec.nodeAffinity.required.nodeSelectorTerms[0].matchExpressions[0].values[0]}{"\n"}'
   kubectl delete pv "$RPV"
   ```

   The second command prints the folder and the node it lives on. Deleting the PV object doesn't delete that folder: open a new terminal on your computer (not inside `cp1`), run `multipass shell <node>`, and remove it with `sudo rm -rf <folder>`.

## The default class

6. Make `local-retain` the default instead of `local-path`:

   ```bash
   kubectl patch storageclass local-path -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"false"}}}'
   kubectl patch storageclass local-retain -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'
   kubectl get storageclass
   ```

   `(default)` moves to `local-retain`. A claim with no `storageClassName` now gets `local-retain`. Remove the default mark from the old class first: with two defaults, Kubernetes uses the newest one, which is confusing. Switch back:

   ```bash
   kubectl patch storageclass local-retain -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"false"}}}'
   kubectl patch storageclass local-path -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'
   ```

## Access modes and expansion

7. Create a claim with the `ReadWriteOncePod` access mode (only one Pod in the whole cluster may use it, stricter than `ReadWriteOnce`, which means one node), and run two Pods on it:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: PersistentVolumeClaim
   metadata:
     name: grow-me
     namespace: stor
   spec:
     accessModes: ["ReadWriteOncePod"]
     resources:
       requests:
         storage: 100Mi
   EOF
   for n in one two; do kubectl -n stor run pod-$n --image=busybox:1.37 --restart=Never --overrides='{"spec":{"containers":[{"name":"c","image":"busybox:1.37","command":["sleep","3600"],"volumeMounts":[{"name":"v","mountPath":"/v"}]}],"volumes":[{"name":"v","persistentVolumeClaim":{"claimName":"grow-me"}}]}}'; sleep 20; done
   kubectl -n stor get pods,pvc
   kubectl -n stor describe pod pod-two | tail -3
   ```

   `pod-one` runs and the claim is `Bound`; `pod-two` stays `Pending`, and its event says the claim with the `ReadWriteOncePod` access mode is already in use by another Pod.
8. Now try to grow the bound claim. Its class, `local-path`, doesn't set `allowVolumeExpansion: true`:

   ```bash
   kubectl -n stor patch pvc grow-me -p '{"spec":{"resources":{"requests":{"storage":"200Mi"}}}}'
   ```

   The patch is refused with `only dynamically provisioned pvc can be resized and the storageclass that provisions the pvc must support resize`. Claims can grow only if their class allows it (and the CSI driver supports it), and never shrink.

**Check your work**

- `claim-local-immediate` failed with `no node was specified`, while the `WaitForFirstConsumer` claims bound when a Pod used them.
- After deleting the claims, only the `Retain` volume remained, as `Released`.
- `pod-two` couldn't use the `ReadWriteOncePod` claim, and the expansion patch was refused.
- `kubectl get storageclass` shows `local-path (default)` again.

**Clean up**

```bash
kubectl delete namespace stor
kubectl delete storageclass local-retain
kubectl get pv
```

If a `Released` volume of class `local-retain` is still listed, delete it and its folder as in step 5. Keep `local-path` as the default class. Keep the cluster for the next lab; stop the VMs with `multipass stop --all` between sessions.

**Troubleshooting**

- **`claim-local-retain` stays `Pending` after step 3.** The Pod isn't scheduled yet. Run `kubectl -n stor describe pod user | tail -5` and `kubectl -n local-path-storage logs deploy/local-path-provisioner --tail 20`.
- **Both classes show `(default)`.** One patch didn't apply. Set the annotation to `"false"` on the class that shouldn't be default.
- **The expansion error is different.** Check `kubectl -n stor get pvc grow-me` shows `Bound` (step 7 binds it). Any refusal is the expected result: the class doesn't allow expansion.
