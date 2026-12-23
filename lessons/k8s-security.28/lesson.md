# Isolation and multi-tenancy: namespaces, node isolation and sandboxed runtimes with RuntimeClass

Your platform runs code from several teams, and now a new service will run scripts that customers upload. If one of those scripts finds a kernel bug, every other container on that node is at risk, because all of them share the same Linux kernel. Isolation in Kubernetes is built in layers, and the strongest layer is a different runtime.

## Soft multi-tenancy with namespaces

A **namespace** is the basic unit of separation. On its own it only groups names, so you add controls per namespace:

- **RBAC**: each team gets roles in its own namespaces only.
- **ResourceQuota**: caps the total CPU, memory and object counts a namespace can use, so one tenant cannot starve the others.
- **LimitRange**: default and maximum requests and limits for each container.
- **NetworkPolicy**: default deny, then allow only the traffic each app needs.
- **Pod Security Admission**: the `restricted` profile enforced by namespace labels.

This is **soft multi-tenancy**: good when the tenants are teams who trust each other somewhat. They still share the control plane, the nodes and the kernel.

## Node isolation

To keep sensitive or untrusted workloads on their own nodes, use two tools together:

- A **taint** on the node repels pods that do not tolerate it: `kubectl taint nodes node3 tenant=untrusted:NoSchedule`.
- A **toleration** plus **node affinity** (or a `nodeSelector`) on the pod lets it run there and makes it go there.

A taint alone keeps other pods off, but does not pull your pods on. Affinity alone pulls your pods on, but does not keep others off. You need both.

## Sandboxed runtimes

A normal container is a process on the node, separated by namespaces and cgroups but calling the node's kernel directly. A **sandboxed runtime** adds another boundary:

| Runtime | How it isolates |
|---|---|
| **gVisor** (`runsc`) | A user-space kernel intercepts the container's system calls, so few of them reach the host kernel |
| **Kata Containers** | Each pod runs inside a lightweight virtual machine with its own kernel |

Both cost some performance and compatibility, so use them for workloads you do not trust, not for everything.

## RuntimeClass

A **RuntimeClass** (API `node.k8s.io/v1`) gives a name to a runtime configured on the nodes. Its `handler` must match a runtime name in the container runtime's configuration. A pod picks it with `spec.runtimeClassName`.

## A worked example: gVisor

1. Install `runsc` on the node, then add a runtime to `/etc/containerd/config.toml`. For containerd 2.x the section is:

```toml
[plugins."io.containerd.cri.v1.runtime".containerd.runtimes.runsc]
  runtime_type = "io.containerd.runsc.v1"
```

The exact section path depends on your containerd version (containerd 1.x uses `plugins."io.containerd.grpc.v1.cri"`), so check the gVisor documentation for yours. Then run `sudo systemctl restart containerd`.

2. Create the RuntimeClass and a pod that uses it:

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
  name: sandboxed
spec:
  runtimeClassName: gvisor
  containers:
  - name: app
    image: nginx:1.27
```

3. Compare:

```bash
kubectl exec sandboxed -- dmesg        # gVisor's own start-up messages
kubectl exec sandboxed -- uname -r     # a kernel version that differs from the node's
uname -r                               # on the node: the real kernel
```

If the handler is not configured on the node the pod lands on, the pod stays in `ContainerCreating` and its events show that the sandbox could not be created. A RuntimeClass can include `scheduling.nodeSelector` so its pods only go to nodes that have the runtime.

## Hard multi-tenancy

When tenants do not trust each other at all, sharing one control plane is a risk in itself. Options are **virtual clusters**, which give each tenant its own API server on shared nodes, and **separate clusters**, which give the strongest isolation at the highest cost.

## Try it

1. On a test node, install gVisor and configure containerd as above.
2. Create the `gvisor` RuntimeClass and the `sandboxed` pod, plus a normal pod.
3. Compare `dmesg` and `uname -r` in both pods and on the node.
4. Clean up: delete both pods and the RuntimeClass (or keep the RuntimeClass for later practice).

## Exam tips

- The RuntimeClass `handler` must equal the runtime name in containerd's config, for example `runsc`.
- The pod field is `spec.runtimeClassName`, not something in `securityContext`.
- After editing containerd's config, restart containerd, then check pods on that node.
- For tasks that move workloads to a dedicated node, use a taint, a toleration and node affinity together.

## Key terms

- **Multi-tenancy**: several teams or customers sharing one cluster.
- **Taint and toleration**: a node marking that repels pods, and a pod setting that accepts it.
- **Sandboxed runtime**: a container runtime that adds a boundary between the container and the host kernel.
- **RuntimeClass**: a cluster object that names a runtime handler for pods to select.
- **gVisor**: a sandbox that intercepts system calls in a user-space kernel.
