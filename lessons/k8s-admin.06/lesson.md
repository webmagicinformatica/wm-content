# Extension interfaces: the CRI, CNI and CSI and what plugs into each

Kubernetes runs containers, but it contains no container runtime. It gives every Pod an IP address, but it has no network code for that. It mounts cloud disks, but it doesn't know any cloud's storage API. Each of those jobs is done by a plug-in that speaks a standard interface. This page explains the three main ones, the CRI, the CNI and the CSI, and how to find which plug-ins a cluster uses.

## Why interfaces

In early versions, code for Docker, for networking and for each cloud's disks lived inside Kubernetes itself. Every vendor change needed a Kubernetes release. The interfaces moved that code out: Kubernetes keeps a small, stable contract, and vendors ship plug-ins on their own schedule. Think of standard wall sockets: any appliance with the right plug works, whoever made it.

## CRI: the Container Runtime Interface

The kubelet never starts containers itself. It calls a **container runtime** over the CRI, a gRPC API on a local Unix socket. The common runtimes are **containerd** and **CRI-O**. (Docker Engine is no longer supported directly; the dockershim was removed in v1.24.)

- Socket for containerd: `unix:///run/containerd/containerd.sock`; for CRI-O: `unix:///var/run/crio/crio.sock`.
- The kubelet's `containerRuntimeEndpoint` setting (in `/var/lib/kubelet/config.yaml`) or the `--container-runtime-endpoint` flag points at it.
- `crictl` is a command-line client for the same API, so it sees exactly what the kubelet sees: `crictl ps`, `crictl pods`, `crictl logs`, `crictl info`.

```bash
kubectl get nodes -o wide          # CONTAINER-RUNTIME column, e.g. containerd://2.x
sudo crictl info | head -20
```

## CNI: the Container Network Interface

When a Pod's sandbox is created, the container runtime calls the **CNI plug-in** to set up its network: create an interface in the Pod's network namespace, give it an IP address from the Pod range, and add the routes it needs.

- Plug-in binaries live in `/opt/cni/bin`.
- The active configuration lives in `/etc/cni/net.d` (the first file in name order is used).
- Plug-ins such as **Calico**, **Cilium** and **Flannel** usually also run Pods (a DaemonSet on every node) to program routes and policies.

```bash
ls /etc/cni/net.d /opt/cni/bin
kubectl get pods -A -o wide | grep -E 'calico|cilium|flannel'
```

## CSI: the Container Storage Interface

A **CSI driver** lets Kubernetes create, attach, mount, resize and snapshot volumes on a storage system: a cloud disk, a SAN, NFS or local disks. A driver usually has two parts:

- a **controller** Deployment that talks to the storage system's API (create and delete volumes, attach them to nodes),
- a **node plug-in** DaemonSet that mounts volumes on each node for the kubelet.

A StorageClass names the driver in its `provisioner` field (for example `ebs.csi.aws.com` or `pd.csi.storage.gke.io`). The driver registers a `CSIDriver` object and, per node, a `CSINode` entry.

```bash
kubectl get csidrivers
kubectl get storageclass
```

## How they fit together

| Interface | Who calls it | Plug-in examples | Where to look |
|---|---|---|---|
| CRI | kubelet | containerd, CRI-O | `crictl info`, kubelet config |
| CNI | container runtime | Calico, Cilium, Flannel | `/etc/cni/net.d`, `/opt/cni/bin` |
| CSI | kubelet and CSI controllers | cloud disk drivers, NFS, local | `kubectl get csidrivers` |

## Other extension points

Kubernetes has more ways to plug things in: **device plug-ins** and **Dynamic Resource Allocation (DRA)** for GPUs and other hardware, **admission webhooks** to check or change requests, **CustomResourceDefinitions** to add new object types, and the **aggregation layer** to add whole APIs (the Metrics API works this way).

## Try it

1. Run `kubectl get nodes -o wide` and read the container runtime column.
2. On a node, run `sudo crictl info` and `sudo crictl ps`.
3. List `/etc/cni/net.d` and `/opt/cni/bin`, and find the plug-in's Pods.
4. Run `kubectl get csidrivers` and `kubectl get storageclass` and match each class to a driver.
5. Clean up: nothing was created.

## Exam tips

- `crictl` talks to the runtime directly, so it still works when the API server is down.
- A Pod stuck in `ContainerCreating` with a network error usually points at the CNI plug-in or its config in `/etc/cni/net.d`.
- A PVC that never binds may name a StorageClass whose `provisioner` (CSI driver) isn't installed.
- Know which interface each tool belongs to: `crictl` for CRI, `/etc/cni/net.d` for CNI, `csidrivers` for CSI.

## Key terms

- **CRI**: the gRPC API between the kubelet and a container runtime.
- **CNI**: the specification and plug-ins that set up Pod networking.
- **CSI**: the interface storage vendors implement to provide volumes.
- **crictl**: a command-line client for the CRI.
- **Provisioner**: the field in a StorageClass that names the CSI driver.
