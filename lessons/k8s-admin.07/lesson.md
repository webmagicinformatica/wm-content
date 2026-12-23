# Static Pods and the kubelet: the manifests directory, kubelet configuration and mirror Pods

You delete a Pod with `kubectl`, and a few seconds later it's back with the same name. There's no Deployment, no ReplicaSet and no DaemonSet behind it. It's a **static Pod**: run by the kubelet on one node from a file on disk. On a kubeadm cluster the whole control plane runs this way. This page shows how static Pods work, how to create, change and remove them, and where the kubelet's own configuration lives.

## What a static Pod is

Normally the API server stores a Pod, the scheduler picks a node and that node's kubelet runs it. A static Pod skips all of that. The kubelet watches a folder on its node and runs every Pod manifest it finds there, even when the API server is unreachable.

The folder is the kubelet's `staticPodPath`. kubeadm sets it to `/etc/kubernetes/manifests` on every node:

```bash
sudo grep staticPodPath /var/lib/kubelet/config.yaml
# staticPodPath: /etc/kubernetes/manifests
```

## Mirror Pods

So that you can see static Pods with `kubectl`, the kubelet creates a read-only **mirror Pod** in the API server. Its name is the Pod's name plus the node name, for example `kube-apiserver-cp1` or `static-web-w1`.

You can read a mirror Pod's status and logs, but you can't really change or delete it. `kubectl delete pod static-web-w1` removes the mirror for a moment, and the kubelet creates it again. The only way to change or stop a static Pod is to change or remove its file on the node.

## The control plane runs as static Pods

On a kubeadm control plane node, `/etc/kubernetes/manifests` holds four files: `etcd.yaml`, `kube-apiserver.yaml`, `kube-controller-manager.yaml` and `kube-scheduler.yaml`. That's how the control plane can start before there is an API server to schedule anything.

To change a component's flag, edit its file. The kubelet notices the change and recreates that Pod. A mistake in the file (a typo in a flag, a wrong path) stops the component, so keep a copy before editing:

```bash
sudo cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.bak
```

Keep backups *outside* the manifests folder: the kubelet tries to run every file it finds there.

## Create, change and remove a static Pod

```bash
# on the node, as root
cat <<EOF | sudo tee /etc/kubernetes/manifests/static-web.yaml
apiVersion: v1
kind: Pod
metadata:
  name: static-web
spec:
  containers:
  - name: web
    image: nginx:1.27
    ports:
    - containerPort: 80
EOF
```

From a machine with `kubectl`, `kubectl get pods -o wide` shows `static-web-<node>` within a few seconds. Change the image in the file and the kubelet replaces the Pod. Remove the file and the Pod goes away.

A quick way to write the file is to generate it: `kubectl run static-web --image=nginx:1.27 --dry-run=client -o yaml`, then save the output into the folder on the node.

**Limits:** static Pods can't use API objects such as Secrets, ConfigMaps or service accounts. Since v1.37 the kubelet always enforces this. They also aren't managed by controllers: no rolling updates, no replicas.

## The kubelet's own configuration

The kubelet is a systemd service on every node. Its settings come from three places:

| Where | What |
|---|---|
| `/var/lib/kubelet/config.yaml` | the `KubeletConfiguration`: `staticPodPath`, `cgroupDriver`, `clusterDNS`, eviction thresholds, log rotation |
| `/var/lib/kubelet/kubeadm-flags.env` | extra flags kubeadm detected for this node |
| the systemd drop-in `10-kubeadm.conf` | how the service is started; see it with `systemctl cat kubelet` |

The kubelet also uses `/etc/kubernetes/kubelet.conf`, a kubeconfig, to reach the API server.

After changing the configuration, reload and restart:

```bash
sudo systemctl daemon-reload
sudo systemctl restart kubelet
sudo systemctl status kubelet
sudo journalctl -u kubelet -n 50 --no-pager
```

## Try it

1. On a worker, find `staticPodPath` in the kubelet configuration.
2. Create `static-web.yaml` in that folder.
3. From the control plane, find `static-web-<node>`, delete it with `kubectl` and watch it return.
4. Change the image tag in the file and see the Pod replaced.
5. Clean up: remove the file from the manifests folder and check the Pod is gone.

## Exam tips

- "Create a static Pod on node X" means: `ssh` to that node, find `staticPodPath`, write the file there.
- A static Pod's name in `kubectl` ends with `-<node name>`.
- If a control plane component disappears after an edit, check the manifest's syntax and flags, and read the container's logs with `crictl`.
- After editing `config.yaml`, restart the kubelet with `systemctl restart kubelet` and check `systemctl status kubelet`.

## Key terms

- **Static Pod**: a Pod the kubelet runs from a file in its `staticPodPath`, without the scheduler.
- **Mirror Pod**: the read-only copy of a static Pod that the kubelet creates in the API server.
- **staticPodPath**: the kubelet setting that names the manifests folder.
- **KubeletConfiguration**: the kubelet's configuration file format, in `/var/lib/kubelet/config.yaml` on kubeadm nodes.
