# Lab: An init container, a native sidecar and a persistent volume

**Goal:** build one Pod that uses three kinds of container and two kinds of storage: an init container that prepares a web page, an nginx app container that serves it, and a native sidecar that copies nginx's access log onto a PersistentVolumeClaim, where it survives the Pod being deleted.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 25 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Then:

```bash
mkdir -p ~/ckad/lab05 && cd ~/ckad/lab05
k create namespace storage-lab
k config set-context --current --namespace=storage-lab
k get storageclass
```

The last command shows one StorageClass, `standard (default)`, provided by kind's local-path provisioner. Its VOLUMEBINDINGMODE is `WaitForFirstConsumer`.

## Step 1: Create the PersistentVolumeClaim

Save as `pvc.yaml`:

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data-pvc
spec:
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 100Mi
```

There is no `storageClassName`, so the default class is used.

```bash
k apply -f pvc.yaml
k get pvc data-pvc
```

STATUS is `Pending`. That is expected: with `WaitForFirstConsumer`, the volume is only created when a Pod that uses the claim is scheduled, so it lands on the same node as the Pod.

## Step 2: Write the Pod

Save as `pod.yaml`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
  labels:
    app: web
spec:
  initContainers:
  - name: write-page
    image: busybox:1.37
    command: ["sh", "-c", "echo '<h1>Written by the init container</h1>' > /html/index.html"]
    volumeMounts:
    - name: html
      mountPath: /html
  - name: log-shipper
    image: busybox:1.37
    restartPolicy: Always
    command: ["sh", "-c", "tail -F /logs/access.log >> /data/access.log"]
    volumeMounts:
    - name: logs
      mountPath: /logs
    - name: data
      mountPath: /data
  containers:
  - name: nginx
    image: nginx:1.27
    ports:
    - containerPort: 80
    volumeMounts:
    - name: html
      mountPath: /usr/share/nginx/html
    - name: logs
      mountPath: /var/log/nginx
  volumes:
  - name: html
    emptyDir: {}
  - name: logs
    emptyDir: {}
  - name: data
    persistentVolumeClaim:
      claimName: data-pvc
```

How it fits together:

- `write-page` is an ordinary init container. It runs once, writes `index.html` into the `html` emptyDir and exits. Nothing else starts until it succeeds.
- `log-shipper` is also listed under `initContainers`, but `restartPolicy: Always` makes it a native sidecar: it starts before the app container, keeps running beside it, and is restarted if it stops.
- `nginx` serves the `html` volume. Mounting the `logs` emptyDir over `/var/log/nginx` makes nginx write a real `access.log` file there instead of to its standard output, and the sidecar follows that file and appends it to the PVC.

## Step 3: Watch the start order and read each log

1. Open a watch, then apply the Pod from a second terminal (or apply first and watch quickly):

   ```bash
   k get pod web -w
   ```

   ```bash
   k apply -f pod.yaml
   ```

   The watch shows `Init:0/2`, then `Init:1/2` once the page is written and the sidecar has started, then `Running` with READY `2/2`: nginx and the sidecar. Press Ctrl+C.

2. Confirm the details:

   ```bash
   k describe pod web
   ```

   Under **Init Containers**, `write-page` is `Terminated` with reason `Completed`, and `log-shipper` is `Running` with `Restart Policy: Always`. The **Events** list shows the containers created and started in the order `write-page`, `log-shipper`, `nginx`. `k get pvc data-pvc` now shows `Bound`.

3. Send a few requests through a port-forward:

   ```bash
   k port-forward pod/web 8080:80 &
   sleep 2
   curl localhost:8080
   curl localhost:8080
   kill %1
   ```

   Each curl prints `<h1>Written by the init container</h1>`.

4. Read each container's log with `-c`:

   ```bash
   k logs web -c write-page
   k logs web -c log-shipper
   k logs web -c nginx
   k exec web -c log-shipper -- cat /data/access.log
   ```

   `write-page` printed nothing. `log-shipper` may show one line saying it can't open `/logs/access.log`; that was before nginx created the file, and `tail -F` kept retrying. The nginx log is short, because access lines now go to the file. The last command shows two `GET /` lines on the PVC.

## Step 4: Recreate the Pod and keep the log

```bash
k delete pod web
k apply -f pod.yaml
k wait --for=condition=Ready pod/web --timeout=90s
k port-forward pod/web 8080:80 &
sleep 2
curl localhost:8080
kill %1
sleep 2
k exec web -c log-shipper -- cat /data/access.log
```

`sleep 2` gives `tail` time to copy the new line. The file now has three `GET /` lines: the two from before the delete and one new one. Both emptyDirs started empty in the new Pod, but the PVC kept its data. The local-path volume lives on one node, so the scheduler puts the new Pod on that same node.

## Check your work

- `curl localhost:8080` through the port-forward returned the page written by the init container.
- `k get pod web` shows `2/2` ready and `k describe pod web` shows `log-shipper` running as a sidecar.
- `/data/access.log` on the PVC still holds the lines from before the Pod was recreated.

## Clean up

```bash
k delete pod web
k delete pvc data-pvc
k delete namespace storage-lab
k config set-context --current --namespace=default
```

Deleting the PVC also deletes its volume, because the `standard` class uses the `Delete` reclaim policy. Keep the `ckad` cluster for the next lab.
