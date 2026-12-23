# Volumes: emptyDir, hostPath, configMap, Secret and image volumes

Your app writes a cache to `/tmp/cache`. The container crashes, restarts, and the cache is empty again. Another Pod needs a helper container to read the files the main container writes, and a third needs a 2 GB machine learning model that you don't want to bake into every app image. All three are solved with **volumes**: directories a Pod defines and its containers mount.

A useful picture: an `emptyDir` is a whiteboard in a meeting room, wiped when the meeting ends; a persistent volume is a filing cabinet that stays.

## Why volumes exist

A container's own filesystem is **thrown away when the container restarts**. A volume belongs to the **Pod**, so it survives container restarts, and two containers in the same Pod can share it. Most volume types still end with the Pod. Only **persistent volumes** outlive the Pod; they have their own model, with PersistentVolumeClaims.

You define volumes once under `spec.volumes`, then each container mounts the ones it needs under `volumeMounts`:

- `mountPath`: where the volume appears in the container.
- `readOnly: true`: the container can read but not write. Use it whenever you can.
- `subPath`: mount one file or subdirectory of the volume instead of all of it. Files mounted this way from a ConfigMap or Secret **don't update** when the source changes.

## The common types

| Type | What it gives you | Lifetime |
|---|---|---|
| **emptyDir** | An empty directory for scratch space or sharing between containers | Created with the Pod, deleted with it |
| **configMap**, **secret** | Each key as a file | Updated when the object changes (unless `subPath`) |
| **downwardAPI** | Facts about the Pod, such as its labels or name, as files | The Pod's |
| **projected** | Several of the above combined in one directory | The Pod's |
| **hostPath** | A directory from the node | The node's |
| **image** | The contents of an OCI image or artifact, read-only | The Pod's |

### emptyDir

Created empty when the Pod starts on a node, deleted when the Pod is removed. It is ideal for scratch space, caches and files passed between containers. Two options matter:

- `medium: Memory` puts it in RAM (tmpfs): fast, but it counts against the container's memory limit.
- `sizeLimit` caps its size; a Pod that goes over is evicted.

### configMap and secret volumes

Each key becomes a file named after the key. Use `items` to choose keys and file names. Secret volumes are held in memory on the node, not written to its disk.

### hostPath

Mounts a file or directory from the **node itself**. It is risky: a writable hostPath can let a container change the node, and it ties the Pod to whatever is on that particular node. Keep it for **node agents** that really need it (log collectors, for example), mount it read-only, and expect namespaces with the **Baseline** or **Restricted Pod Security** level to reject it.

### Image volumes

An **image volume**, stable since **v1.36**, mounts the contents of an **OCI image or artifact**, read-only, straight from a registry. Use it to ship data separately from the app: a model, a dataset or a set of tools, versioned and pulled like any image. The app image stays small, and you can update the model without rebuilding the app. The container runtime on your nodes must support it.

## Worked example

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: web-config
data:
  index.html: "<h1>Hello from a ConfigMap</h1>"
---
apiVersion: v1
kind: Pod
metadata:
  name: volumes-demo
spec:
  containers:
  - name: writer
    image: busybox:1.37
    command: ["sh", "-c", "while true; do date >> /scratch/log.txt; sleep 5; done"]
    volumeMounts:
    - name: scratch
      mountPath: /scratch
  - name: reader
    image: busybox:1.37
    command: ["sh", "-c", "sleep 3600"]
    volumeMounts:
    - name: scratch
      mountPath: /scratch
      readOnly: true
    - name: config
      mountPath: /etc/web
      readOnly: true
    - name: tools
      mountPath: /opt/tools
      readOnly: true
  volumes:
  - name: scratch
    emptyDir:
      sizeLimit: 100Mi
  - name: config
    configMap:
      name: web-config
  - name: tools
    image:
      reference: busybox:1.37
      pullPolicy: IfNotPresent
```

The `writer` container appends a line to `/scratch/log.txt` every five seconds, and the `reader` sees the same file through the shared emptyDir. The reader also gets `index.html` from the ConfigMap under `/etc/web`, and the whole filesystem of the `busybox:1.37` image, read-only, under `/opt/tools`. In real use, the image volume would point to an image or artifact holding your model or data.

## Also worth knowing

If an AI agent or other automation needs Secrets, give it its own namespace with rules made for it.

## Try it

You need a cluster and kubectl.

1. Save the example as `volumes.yaml` and apply it. If the Pod stays in `ContainerCreating`, your runtime may not support image volumes: remove the `tools` volume and its mount, and apply again.
2. Read the shared file from the other container: `kubectl exec volumes-demo -c reader -- tail -n 3 /scratch/log.txt`.
3. Read the ConfigMap file: `kubectl exec volumes-demo -c reader -- cat /etc/web/index.html`.
4. Try to write to a read-only mount: `kubectl exec volumes-demo -c reader -- touch /scratch/x`. It fails with a read-only file system error.
5. List the image volume: `kubectl exec volumes-demo -c reader -- ls /opt/tools/bin`.
6. Clean up: `kubectl delete pod volumes-demo` and `kubectl delete configmap web-config`. The emptyDir and its log file are gone with the Pod.

## Common mistakes

- Expecting data in an emptyDir to survive the Pod being deleted or rescheduled.
- A memory-backed emptyDir that fills up and gets the container OOMKilled.
- Using hostPath for app data, tying the Pod to one node and exposing the node.
- Mounting a ConfigMap with `subPath` and expecting updates.
- Baking large models into every app image instead of shipping them as an image volume.

## Key terms

- **Volume**: a directory defined by a Pod that its containers can mount.
- **emptyDir**: scratch space that lives as long as the Pod.
- **hostPath**: a directory from the node, for node agents only.
- **Projected volume**: several sources combined in one directory.
- **Image volume**: the read-only contents of an OCI image or artifact.
- **subPath**: mounting one part of a volume, which then doesn't update.
