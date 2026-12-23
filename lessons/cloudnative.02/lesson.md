# Container runtimes in Kubernetes: the CRI, containerd, CRI-O and sandboxed runtimes

You run `kubectl get nodes -o wide` on two clusters. One shows `containerd` in the CONTAINER-RUNTIME column, the other shows `cri-o`. The same Pods, from the same images, run happily on both. Kubernetes doesn't care which runtime a node uses, as long as the runtime speaks one agreed interface.

## The Container Runtime Interface (CRI)

The **Container Runtime Interface (CRI)** is the API between the **kubelet**, the agent on every node, and a **container runtime**. It is a gRPC API: the kubelet sends requests such as "create a Pod sandbox", "pull this image" and "start this container", and the runtime carries them out.

Think of the CRI as a universal power socket. The kubelet doesn't care which brand of runtime is plugged in, as long as the plug fits. This keeps Kubernetes from being tied to any single runtime, and lets runtimes improve on their own schedule.

The CRI has two parts:

- a **runtime service**, for Pod sandboxes and containers (create, start, stop, remove, list, logs, exec);
- an **image service**, for images (pull, list, remove).

## CRI runtimes: containerd and CRI-O

Two runtimes are used in almost every cluster today. Both are CNCF graduated projects.

| | containerd | CRI-O |
|---|---|---|
| Built for | General use; also sits under Docker | Kubernetes only |
| How it speaks CRI | A built-in CRI plugin | CRI is its whole purpose |
| Creates containers with | An OCI runtime such as runc | An OCI runtime such as runc or crun |

Neither one creates containers by itself. Each calls a low-level **OCI runtime**, usually **runc** (CRI-O now defaults to **crun**), which asks the Linux kernel for the namespaces and cgroups that make up a container.

### What dockershim's removal meant

The Docker daemon never implemented the CRI, so Kubernetes once shipped an adapter called **dockershim**. It was **removed in Kubernetes v1.24**. For images, nothing changed: Docker builds standard OCI images, and they run unchanged. For nodes, it was a runtime change: nodes that used the Docker daemon moved to containerd or CRI-O.

## How a Pod starts

Follow one Pod from your command to running containers:

1. You apply a Pod (or a Deployment creates one). The **API server** checks the request and stores the Pod.
2. The **scheduler** sees a Pod with no node and assigns it to one.
3. The **kubelet** on that node sees a Pod assigned to it.
4. Over the CRI, the kubelet asks the runtime to create a **Pod sandbox**. The runtime starts a tiny **pause container** that holds the Pod's network namespace, so every container in the Pod shares one IP address and can reach the others on `localhost`.
5. The runtime **pulls the image** if the node doesn't have it.
6. The runtime asks the OCI runtime (runc or crun) to **create and start** each container inside the sandbox.

## Looking at a node with crictl

`kubectl` shows the cluster view through the API server. On the node itself, **crictl** talks to the runtime directly over the CRI. It is a debugging tool, useful when the kubelet or the API server is having trouble.

```bash
crictl ps          # running containers on this node
crictl pods        # Pod sandboxes on this node
crictl images      # images the runtime has pulled
crictl logs <container-id>   # a container's logs
```

To see which runtime each node uses, run this from anywhere with cluster access:

```bash
kubectl get nodes -o wide
```

The CONTAINER-RUNTIME column shows the runtime and its version, for example `containerd://` followed by a version number.

## Sandboxed runtimes

Normal containers share the host's Linux kernel. If code inside a container finds a kernel flaw, it might escape to the host. For untrusted or multi-tenant workloads, **sandboxed runtimes** add a stronger wall:

- **gVisor** puts a user-space kernel between the container and the host. It intercepts the container's system calls, so the container never talks to the host kernel directly. Its OCI runtime is called **runsc**.
- **Kata Containers** runs each Pod inside a **lightweight virtual machine** with its own kernel, while still looking like a normal container to Kubernetes.

The extra isolation costs some performance and compatibility, so you use it only where it's needed.

### Choosing a runtime per Pod with RuntimeClass

A **RuntimeClass** names a runtime configuration. Its `handler` must match a handler configured in the node's runtime (containerd or CRI-O). A Pod picks it with `runtimeClassName`:

```yaml
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: gvisor
handler: runsc
---
apiVersion: v1
kind: Pod
metadata:
  name: untrusted-app
spec:
  runtimeClassName: gvisor
  containers:
  - name: app
    image: nginx:1.29
```

Pods without `runtimeClassName` use the node's default runtime. If no node has the `runsc` handler installed, this Pod cannot start, so sandboxed runtimes must be set up on the nodes first.

## Try it

You need a kind cluster (`kind create cluster`) and kubectl.

1. Run `kubectl get nodes -o wide` and read the CONTAINER-RUNTIME column. kind nodes use containerd.
2. Open a shell on the node container: `docker exec -it kind-control-plane bash`.
3. Inside it, run `crictl ps` and `crictl images`. You will see the control plane's own containers, such as the API server.
4. Type `exit` to leave the node.
5. Clean up: `kind delete cluster`.

## Exam tips

- Exam questions often ask what the CRI connects: the kubelet and the container runtime.
- containerd and CRI-O are CRI runtimes; runc is the low-level OCI runtime they call.
- Sandboxed runtimes: gVisor uses a user-space kernel (runsc); Kata Containers uses lightweight VMs. A Pod selects one with a RuntimeClass, through `runtimeClassName`.
- dockershim was removed in v1.24; Docker-built images still run.
- crictl is the node-level CRI tool; kubectl works through the API server.

## Key terms

- **CRI**: Container Runtime Interface, the gRPC API between the kubelet and a runtime.
- **Pod sandbox**: the environment a Pod's containers share, held by the pause container.
- **crictl**: a command-line tool for debugging CRI runtimes on a node.
- **Sandboxed runtime**: a runtime that adds isolation beyond a shared kernel.
- **RuntimeClass**: a Kubernetes object that maps a name to a runtime handler.
