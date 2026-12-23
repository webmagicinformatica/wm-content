# Investigating a suspicious pod: crictl, /proc, processes and connections

A Falco alert on a worker node says a process in container `3f2a9c1d7e4b` opened a connection to an unknown address. Or a node's CPU is pegged, and `top` shows a process called `kworkerd` that nobody recognises. Either way, you are on the node with a container ID or a process ID, and you need to answer: which pod is this, what is it running, what is it connected to, and who deployed it?

## From an alert to a pod

Falco's output includes the container ID (the short form of the runtime's ID). On the node, `crictl` talks to the container runtime directly:

```bash
sudo crictl ps --id 3f2a9c1d7e4b          # the container: image, state, pod ID
sudo crictl inspect 3f2a9c1d7e4b          # full details, including the process ID
sudo crictl pods --id <pod-id>            # the pod: name and namespace
```

In `crictl inspect` output, `info.pid` is the container's main process ID on the node, and the labels `io.kubernetes.pod.name` and `io.kubernetes.pod.namespace` name the pod. To get just the process ID:

```bash
sudo crictl inspect --output go-template --template '{{.info.pid}}' 3f2a9c1d7e4b
```

## From a process to a container

If you start from a process instead, its cgroup names the container:

```bash
cat /proc/4321/cgroup
# 0::/kubepods.slice/.../cri-containerd-3f2a9c1d7e4b....scope
```

The long ID after `cri-containerd-` is the container ID to use with `crictl`. The exact path depends on the cgroup driver and runtime, but the container ID is always in it.

## What is the process doing? /proc

Every process has a directory under `/proc/<pid>` on the node:

| Path | What it shows |
|---|---|
| `/proc/<pid>/exe` | A link to the binary actually running, even if the file was deleted |
| `/proc/<pid>/cmdline` | The full command line (null-separated: `tr '\0' ' '`) |
| `/proc/<pid>/environ` | The environment variables, which may include injected secrets |
| `/proc/<pid>/fd/` | Open files and sockets |
| `/proc/<pid>/root/` | The container's filesystem, as the process sees it |

```bash
sudo ls -l /proc/4321/exe
sudo cat /proc/4321/cmdline | tr '\0' ' '
sudo cat /proc/4321/environ | tr '\0' '\n'
sudo ls -l /proc/4321/fd
```

A binary under `/tmp` or `/dev/shm`, or an `exe` link marked `(deleted)`, is a strong sign that something was dropped into the container after it started. `ps aux` or `ps -ef --forest` on the node shows the process and its parents.

## What is it connected to?

`ss -tnp` lists TCP connections with the process behind each one. On the node it shows the node's own network namespace, which includes pods with `hostNetwork: true`. A normal pod has its own network namespace, so enter it with `nsenter`:

```bash
sudo ss -tnp                               # node's namespace
sudo nsenter -t 4321 -n ss -tnp            # the container's network namespace
```

`nsenter -t <pid> -n` runs the command in that process's network namespace, using the node's tools, so it works even when the container has no shell.

## A worked example: from a connection to a deployment

1. `sudo nsenter -t 4321 -n ss -tnp` shows an established connection to `203.0.113.50:3333` from a process `kworkerd` with pid 4321.
2. `cat /proc/4321/cgroup` gives the container ID; `sudo crictl inspect <id>` shows the pod `web-7d9f8b6c5-x2kq4` in namespace `shop`.
3. `ls -l /proc/4321/exe` points to `/tmp/kworkerd`: a binary that is not part of the image.
4. `kubectl get pod web-7d9f8b6c5-x2kq4 -n shop -o jsonpath='{.metadata.ownerReferences[0].name}'` gives the ReplicaSet `web-7d9f8b6c5`; its owner is the deployment `web`. `kubectl get deploy web -n shop -o jsonpath='{.spec.template.spec.containers[*].image}'` gives the image it was built from.

## Contain, but save evidence first

1. **Isolate**: apply a NetworkPolicy that selects the pod's labels and allows nothing, so it can no longer talk to anyone.
2. **Save evidence**: `crictl inspect` output, `kubectl get pod -o yaml`, `kubectl logs`, the `cmdline` and `environ` contents, the list of connections, and a copy of the binary (`sudo cp /proc/4321/exe /root/evidence/kworkerd`).
3. **Stop it**: scale the deployment to zero (`kubectl scale deploy web -n shop --replicas=0`) or delete it, as the task asks. Deleting only the pod lets the ReplicaSet create a new one.

## Try it

1. On a test cluster, run `kubectl run sleeper --image=busybox:1.36 -- sleep 3600`.
2. On its node, find the container with `crictl ps`, get its pid with `crictl inspect`, and read `/proc/<pid>/cmdline`.
3. Run `nsenter -t <pid> -n ss -tnp` and `nsenter -t <pid> -n ip addr`, and compare with the node's own output.
4. Clean up: `kubectl delete pod sleeper`.

## Exam tips

- `crictl ps`, `crictl inspect` and `crictl pods` work on the node even when you only have a container ID.
- Find the owner with `ownerReferences` and act on the deployment, not the pod.
- `nsenter -t <pid> -n` lets node tools see a pod's network.
- If a task asks for evidence or answers in a file, write them before you delete anything.

## Key terms

- **crictl**: a command-line client for CRI container runtimes such as containerd.
- **/proc**: a virtual filesystem with details of every running process.
- **Network namespace**: a separate network stack; each normal pod has its own.
- **nsenter**: runs a command inside another process's namespaces.
- **ownerReferences**: the field that links a pod to the ReplicaSet and deployment that own it.
