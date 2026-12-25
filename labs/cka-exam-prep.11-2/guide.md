# Lab: Volumes inside a Pod: emptyDir, projected volumes and subPath

**Goal**

Use the volumes that live and die with a Pod: share an `emptyDir` between two containers, put it in memory with a size limit and see a write stop when it is full, combine a ConfigMap, a Secret and Pod metadata into one projected volume, and mount a single file with `subPath`.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 20 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready` (`kubectl get nodes` on `cp1`).
- Open a terminal on `cp1` with `multipass shell cp1`.
- Watch the lesson "Volumes: emptyDir, hostPath, configMap, Secret and image volumes" first.

## A shared emptyDir

1. Run a Pod with a writer and a reader sharing one `emptyDir`:

   ```bash
   kubectl create namespace vols
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: shared
     namespace: vols
   spec:
     containers:
       - name: writer
         image: busybox:1.37
         command: ["sh", "-c", "while true; do date >> /data/log.txt; sleep 5; done"]
         volumeMounts:
           - name: scratch
             mountPath: /data
       - name: reader
         image: busybox:1.37
         command: ["sh", "-c", "sleep 3600"]
         volumeMounts:
           - name: scratch
             mountPath: /input
             readOnly: true
     volumes:
       - name: scratch
         emptyDir: {}
   EOF
   kubectl -n vols wait --for=condition=Ready pod/shared
   sleep 10
   kubectl -n vols exec shared -c reader -- tail -2 /input/log.txt
   ```

   The reader sees the writer's lines under its own path. An `emptyDir` is created empty when the Pod starts on a node and deleted with the Pod; it survives container restarts.
2. Find it on the node. Get the Pod's UID and node, then look in the kubelet's folder on that node:

   ```bash
   kubectl -n vols get pod shared -o jsonpath='{.metadata.uid}{" "}{.spec.nodeName}{"\n"}'
   ```

   Open a new terminal on your computer (not inside `cp1`), run `multipass shell` with that node's name (`w1` or `w2`), and run `sudo ls /var/lib/kubelet/pods/<uid>/volumes/kubernetes.io~empty-dir/scratch/` with the UID: you see `log.txt`. Type `exit` and go back to your `cp1` terminal.

## A memory-backed emptyDir with a size limit

3. Run a Pod whose `emptyDir` is in RAM (`medium: Memory`, a tmpfs) with a 10 MiB limit, and write 20 MiB to it:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: ramdisk
     namespace: vols
   spec:
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "df -h /cache; sleep 15; dd if=/dev/zero of=/cache/blob bs=1M count=20; sleep 3600"]
         resources:
           limits:
             memory: 128Mi
         volumeMounts:
           - name: cache
             mountPath: /cache
     volumes:
       - name: cache
         emptyDir:
           medium: Memory
           sizeLimit: 10Mi
   EOF
   sleep 10
   kubectl -n vols logs ramdisk
   ```

   `df` shows `/cache` as `tmpfs` with a size of 10M. Files in a memory `emptyDir` count against the container's memory limit.
4. Wait about a minute and look again:

   ```bash
   kubectl -n vols get pod ramdisk
   kubectl -n vols logs ramdisk
   ```

   The Pod is still `Running`, and the log ends with the `dd` error `No space left on device`: the tmpfs is full at 10 MiB, so the write stopped there. For a disk-backed `emptyDir`, `sizeLimit` isn't a hard size: the kubelet checks usage from time to time and evicts the Pod when the folder has grown past it.

## A projected volume

5. Combine a ConfigMap, a Secret and the Pod's own labels into one folder:

   ```bash
   kubectl -n vols create configmap app-config --from-literal=mode=production
   kubectl -n vols create secret generic app-secret --from-literal=api-key=abc123
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: projected
     namespace: vols
     labels:
       app: shop
       tier: web
   spec:
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "sleep 3600"]
         volumeMounts:
           - name: all-in-one
             mountPath: /etc/app
             readOnly: true
     volumes:
       - name: all-in-one
         projected:
           sources:
             - configMap:
                 name: app-config
             - secret:
                 name: app-secret
             - downwardAPI:
                 items:
                   - path: labels
                     fieldRef:
                       fieldPath: metadata.labels
   EOF
   kubectl -n vols wait --for=condition=Ready pod/projected
   kubectl -n vols exec projected -- ls /etc/app
   kubectl -n vols exec projected -- sh -c 'cat /etc/app/mode; echo; cat /etc/app/api-key; echo; cat /etc/app/labels'
   ```

   `/etc/app` holds `mode`, `api-key` and `labels`, and prints `production`, `abc123` and `app="shop"` and `tier="web"`. A projected volume merges sources into one mount; the service account token every Pod gets is mounted the same way (`kube-api-access-...`).
6. Change the ConfigMap and read the file again after about a minute:

   ```bash
   kubectl -n vols create configmap app-config --from-literal=mode=maintenance --dry-run=client -o yaml | kubectl apply -f -
   sleep 70
   kubectl -n vols exec projected -- cat /etc/app/mode
   ```

   It prints `maintenance`: mounted ConfigMaps and Secrets are updated in place by the kubelet. Environment variables from a ConfigMap are not; they need a Pod restart.

## Mount one file with subPath

7. Put the ConfigMap's `mode` key at `/etc/nginx/mode.txt` without hiding the rest of `/etc/nginx`:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: subpath
     namespace: vols
   spec:
     containers:
       - name: web
         image: nginx:1.28
         volumeMounts:
           - name: cfg
             mountPath: /etc/nginx/mode.txt
             subPath: mode
     volumes:
       - name: cfg
         configMap:
           name: app-config
   EOF
   kubectl -n vols wait --for=condition=Ready pod/subpath
   kubectl -n vols exec subpath -- ls /etc/nginx
   ```

   You see nginx's own files (`nginx.conf`, `conf.d` and others) plus `mode.txt`. Mounting the volume at `/etc/nginx` would have replaced the whole folder. A `subPath` mount is not updated when the ConfigMap changes.

**Check your work**

- The reader container saw the writer's lines in the shared `emptyDir`.
- The `ramdisk` log ends with `No space left on device` at the 10 MiB `sizeLimit`.
- `/etc/app` in `projected` held `mode`, `api-key` and `labels`, and `mode` changed to `maintenance`.
- `/etc/nginx` in `subpath` kept nginx's files next to `mode.txt`.

**Clean up**

```bash
kubectl delete namespace vols
```

Keep the cluster for the next lab; stop the VMs with `multipass stop --all` between sessions.

**Troubleshooting**

- **`ls` on the node says no such file.** Check you are on the node the Pod runs on and used its full UID.
- **`ramdisk` is `OOMKilled` instead.** The tmpfs counts against the 128Mi memory limit; that's another way the limit shows up. Check the limit is 128Mi and the `dd` count is 20.
- **`mode` still says `production` after a minute.** The kubelet syncs mounted ConfigMaps periodically; wait another minute and read it again.
