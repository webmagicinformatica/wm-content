# Lab: Static and dynamic persistent volumes

**Goal**

Create a PersistentVolume by hand, bind a claim to it, and prove that with the `Retain` policy the data outlives the claim. Then install a provisioner that creates volumes on demand, make it the default StorageClass, and give each Pod of a StatefulSet its own volume.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 30 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready` (`kubectl get nodes` on `cp1`).
- Open two terminals: `multipass shell cp1` and `multipass shell w1`.
- Check there is no default StorageClass yet: `kubectl get storageclass` prints `No resources found`, or no class marked `(default)`.

## Create a static PersistentVolume

1. A `hostPath` volume is a folder on one node, so its data lives only on that node. The `nodeAffinity` block tells the scheduler: any Pod using this volume must run on `w1`. On `cp1`:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: PersistentVolume
   metadata:
     name: pv-manual
   spec:
     capacity:
       storage: 1Gi
     accessModes:
     - ReadWriteOnce
     persistentVolumeReclaimPolicy: Retain
     storageClassName: manual
     hostPath:
       path: /mnt/pv-manual
       type: DirectoryOrCreate
     nodeAffinity:
       required:
         nodeSelectorTerms:
         - matchExpressions:
           - key: kubernetes.io/hostname
             operator: In
             values:
             - w1
   EOF
   kubectl get pv pv-manual
   ```

   STATUS is `Available`, CAPACITY `1Gi`, ACCESS MODES `RWO`, RECLAIM POLICY `Retain`, STORAGECLASS `manual`.

2. Create a claim that asks for the same class and size:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: PersistentVolumeClaim
   metadata:
     name: claim-manual
   spec:
     storageClassName: manual
     accessModes:
     - ReadWriteOnce
     resources:
       requests:
         storage: 1Gi
   EOF
   kubectl get pvc claim-manual
   ```

   STATUS is `Bound` and VOLUME is `pv-manual`. No StorageClass object called `manual` exists; for static binding the name only has to match.

## Write data through the claim

1. Run a Pod that mounts the claim and writes a file:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: writer
   spec:
     containers:
     - name: app
       image: busybox:1.36
       command: ["sh", "-c", "echo hello from pv-manual > /data/hello.txt; sleep 3600"]
       volumeMounts:
       - name: data
         mountPath: /data
     volumes:
     - name: data
       persistentVolumeClaim:
         claimName: claim-manual
   EOF
   kubectl get pod writer -o wide
   ```

   The Pod is `Running` on `w1`, because of the PV's node affinity.

2. On `w1`, look at the folder:

   ```bash
   cat /mnt/pv-manual/hello.txt
   ```

   It prints `hello from pv-manual`.

## Release the volume and reuse it

1. On `cp1`, delete the Pod and the claim:

   ```bash
   kubectl delete pod writer
   kubectl delete pvc claim-manual
   kubectl get pv pv-manual
   ```

   STATUS is `Released` and CLAIM still reads `default/claim-manual`. `Retain` kept the volume and its data, but the old `claimRef` stops any new claim from binding.

2. Remove the `claimRef`:

   ```bash
   kubectl patch pv pv-manual --type json -p '[{"op":"remove","path":"/spec/claimRef"}]'
   kubectl get pv pv-manual
   ```

   STATUS goes back to `Available` and CLAIM is empty.

3. Bind a new claim to it. `volumeName` asks for this PV by name:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: PersistentVolumeClaim
   metadata:
     name: claim-manual-2
   spec:
     storageClassName: manual
     volumeName: pv-manual
     accessModes:
     - ReadWriteOnce
     resources:
       requests:
         storage: 1Gi
   ---
   apiVersion: v1
   kind: Pod
   metadata:
     name: reader
   spec:
     containers:
     - name: app
       image: busybox:1.36
       command: ["sleep", "3600"]
       volumeMounts:
       - name: data
         mountPath: /data
     volumes:
     - name: data
       persistentVolumeClaim:
         claimName: claim-manual-2
   EOF
   kubectl get pv pv-manual
   ```

   STATUS is `Bound` and CLAIM is `default/claim-manual-2`.

4. Check the file survived:

   ```bash
   kubectl wait --for=condition=Ready pod/reader --timeout=120s
   kubectl exec reader -- cat /data/hello.txt
   ```

   It prints `hello from pv-manual`.

## Install the local-path provisioner

1. Open the releases page of rancher/local-path-provisioner on GitHub, note the latest version, and set it below:

   ```bash
   LPP_VERSION=v0.0.32   # example: use the latest release
   kubectl apply -f "https://raw.githubusercontent.com/rancher/local-path-provisioner/${LPP_VERSION}/deploy/local-path-storage.yaml"
   kubectl -n local-path-storage get pods
   ```

   One `local-path-provisioner-...` Pod is `Running`.

2. Make its StorageClass the default and read its settings:

   ```bash
   kubectl annotate storageclass local-path storageclass.kubernetes.io/is-default-class=true
   kubectl get storageclass
   ```

   The NAME column shows `local-path (default)`, PROVISIONER `rancher.io/local-path`, RECLAIMPOLICY `Delete` and VOLUMEBINDINGMODE `WaitForFirstConsumer`. That mode waits for a Pod, so the volume is created on the node where the Pod is scheduled.

## Watch dynamic provisioning

1. Create a claim with no `storageClassName`:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: PersistentVolumeClaim
   metadata:
     name: data-dyn
   spec:
     accessModes:
     - ReadWriteOnce
     resources:
       requests:
         storage: 100Mi
   EOF
   kubectl get pvc data-dyn
   kubectl describe pvc data-dyn | tail -3
   ```

   STATUS is `Pending` and STORAGECLASS is `local-path`: the default was filled in. The event says it is waiting for the first consumer to be created before binding.

2. Give it a consumer:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: dyn-user
   spec:
     containers:
     - name: app
       image: busybox:1.36
       command: ["sleep", "3600"]
       volumeMounts:
       - name: data
         mountPath: /data
     volumes:
     - name: data
       persistentVolumeClaim:
         claimName: data-dyn
   EOF
   kubectl wait --for=condition=Ready pod/dyn-user --timeout=120s
   kubectl get pvc data-dyn
   ```

   After a few seconds STATUS is `Bound`, and VOLUME is a generated name starting `pvc-`.

3. Look at the PV it created:

   ```bash
   PV=$(kubectl get pvc data-dyn -o jsonpath='{.spec.volumeName}')
   kubectl get pv $PV
   kubectl get pv $PV -o jsonpath='{.metadata.annotations.pv\.kubernetes\.io/provisioned-by}{"\n"}'
   ```

   The PV is `Bound` to `default/data-dyn` with reclaim policy `Delete`, and the second command prints `rancher.io/local-path`.

## Give each StatefulSet Pod its own volume

1. A `volumeClaimTemplate` creates one claim per Pod:

   ```bash
   cat <<'EOF' | kubectl apply -f -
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
     replicas: 2
     selector:
       matchLabels:
         app: db
     template:
       metadata:
         labels:
           app: db
       spec:
         containers:
         - name: app
           image: busybox:1.36
           command: ["sh", "-c", "hostname > /data/owner.txt; sleep 3600"]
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
   EOF
   kubectl rollout status statefulset db
   kubectl get pvc
   ```

   `db-0` starts first, then `db-1`. The list shows `data-db-0` and `data-db-1`, both `Bound` with class `local-path`: the name is the template name plus the Pod name.

2. Check each Pod sees only its own data:

   ```bash
   kubectl exec db-0 -- cat /data/owner.txt
   kubectl exec db-1 -- cat /data/owner.txt
   ```

   They print `db-0` and `db-1`.

**Check your work**

- `kubectl get pv` shows `pv-manual` `Bound` to `default/claim-manual-2`, and `reader` prints `hello from pv-manual`.
- `data-dyn` is `Bound` to a PV provisioned by `rancher.io/local-path`.
- `kubectl get pvc` shows `data-db-0` and `data-db-1`, both `Bound`.

**Clean up**

1. On `cp1`, delete the Pods, the StatefulSet and its Service. Deleting a StatefulSet keeps its claims, so delete those too:

   ```bash
   kubectl delete pod reader dyn-user
   kubectl delete statefulset db
   kubectl delete service db
   kubectl delete pvc claim-manual-2 data-dyn data-db-0 data-db-1
   kubectl get pv
   ```

   The dynamic PVs disappear on their own (policy `Delete`). `pv-manual` stays as `Released`.

2. Delete the Retain PV by hand:

   ```bash
   kubectl delete pv pv-manual
   ```

3. On `w1`, remove its folder:

   ```bash
   sudo rm -rf /mnt/pv-manual
   ```

You can keep the local-path provisioner as your default StorageClass for later labs.
