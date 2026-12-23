# Lab: Keep data across Pod restarts with a PersistentVolumeClaim

**Goal:** claim storage with a PersistentVolumeClaim, watch kind's provisioner create a PersistentVolume for it, and show that the data outlives the Pod that wrote it.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. kind ships a default StorageClass that keeps volumes in a folder on the node. No cost beyond Codespace time. About 15 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes.

## 1. Read the StorageClass

1. List the StorageClasses and look at the default one:

   ```bash
   kubectl get storageclass
   ```

   You see `standard (default)` with PROVISIONER `rancher.io/local-path`, RECLAIMPOLICY `Delete` and VOLUMEBINDINGMODE `WaitForFirstConsumer`. The provisioner creates volumes on demand. `Delete` means a volume is removed when its claim is deleted. `WaitForFirstConsumer` means nothing is created until a Pod using the claim is scheduled, so the volume is made on the node where that Pod runs.

## 2. Claim storage

2. Create a 1Gi claim:

   ```bash
   cat > data-pvc.yaml <<'YAML'
   apiVersion: v1
   kind: PersistentVolumeClaim
   metadata:
     name: data
   spec:
     accessModes:
       - ReadWriteOnce
     resources:
       requests:
         storage: 1Gi
   YAML
   kubectl apply -f data-pvc.yaml
   kubectl get pvc data
   kubectl describe pvc data | tail -3
   ```

   STATUS is `Pending`, and the events say `waiting for first consumer to be created before binding`. No StorageClass is named, so the default one is used.

## 3. Write from one Pod

3. Run a Pod that mounts the claim and writes a file:

   ```bash
   cat > writer.yaml <<'YAML'
   apiVersion: v1
   kind: Pod
   metadata:
     name: writer
   spec:
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "date > /data/hello.txt; echo written; sleep 3600"]
         volumeMounts:
           - name: data
             mountPath: /data
     volumes:
       - name: data
         persistentVolumeClaim:
           claimName: data
   YAML
   kubectl apply -f writer.yaml
   kubectl wait --for=condition=Ready pod/writer --timeout=90s
   kubectl get pvc data
   kubectl get pv
   kubectl exec writer -- cat /data/hello.txt
   ```

   The claim is now `Bound` to a PersistentVolume named `pvc-<id>`, which the provisioner created with a capacity of 1Gi and the `Delete` reclaim policy. The file holds the date the Pod wrote. The claim lives in the namespace; the PersistentVolume belongs to the whole cluster.

## 4. Read from a new Pod

4. Delete the writer and start a reader with the same claim:

   ```bash
   kubectl delete pod writer
   cat > reader.yaml <<'YAML'
   apiVersion: v1
   kind: Pod
   metadata:
     name: reader
   spec:
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "cat /data/hello.txt; sleep 3600"]
         volumeMounts:
           - name: data
             mountPath: /data
     volumes:
       - name: data
         persistentVolumeClaim:
           claimName: data
   YAML
   kubectl apply -f reader.yaml
   kubectl wait --for=condition=Ready pod/reader --timeout=90s
   kubectl logs reader
   ```

   `kubectl delete pod writer` takes about 30 seconds: the shell in a busybox container ignores the stop signal, so Kubernetes waits out the grace period before stopping it. The log prints the same date: the data stayed with the claim, not with the Pod. Because this volume lives on one node, the scheduler places `reader` on the node that holds it.
5. Compare with an emptyDir volume. An emptyDir is created empty when a Pod starts and deleted with the Pod. If `writer` had used `emptyDir: {}` instead of the claim, `reader` would have found no file. Use emptyDir for scratch space and for sharing files between containers of one Pod; use a claim for data that must survive.

## Check your work

- The claim `data` is `Bound` to a dynamically created PersistentVolume.
- `kubectl logs reader` prints the file written by `writer`.

## Clean up

Delete the Pod and the claim, then check the volume went with them:

```bash
kubectl delete pod reader
kubectl delete pvc data
kubectl get pv
```

After a few seconds `kubectl get pv` prints `No resources found`: the `Delete` reclaim policy removed the PersistentVolume and its data. Keep `web` and the cluster for the next lab. Stop the Codespace when you take a break; the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`.
