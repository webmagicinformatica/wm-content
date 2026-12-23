# Container output streams on the node: stdout and stderr, kubelet log files, crictl logs and rotation

`kubectl logs` usually answers in a second. But on the day the API server is down, or a node has dropped off the network, it returns an error instead, and that is exactly when you need the logs most. The output is still there, in files on the node. This page shows where those files are, how they are written and rotated, and how to read them without kubectl.

## From stdout to a file

A container writes its output to two streams: **stdout** (standard output) and **stderr** (standard error). It doesn't need to know about files or log servers. The container runtime, such as containerd, captures both streams and writes every line to a log file on the node. The kubelet decides where those files go and when they rotate.

Each line in the file has a fixed format: a timestamp, the stream name, a tag (`F` for a full line, `P` for part of a long one), then the message:

```text
2026-12-20T10:15:02.123456789Z stdout F GET /health 200
2026-12-20T10:15:03.004512345Z stderr F warning: cache miss
```

## Where the files are

```text
/var/log/pods/<namespace>_<pod-name>_<pod-uid>/<container-name>/<N>.log
```

- One folder per Pod, one subfolder per container.
- `N` is the container's restart count: `0.log` for the first run, `1.log` after one restart, and so on. The file of the run before the current one is kept, which is what `--previous` reads.
- `/var/log/containers/` holds a symlink for each container, named `<pod>_<namespace>_<container>-<container-id>.log`, pointing into `/var/log/pods`. Log agents often read from there.

You need root to read them: use `sudo`. When a Pod is deleted, its folder is removed too, so read the files before you clean up.

## crictl: logs without the API server

`crictl` talks to the container runtime directly on the node, so it works even when the API server is down:

```bash
sudo crictl ps -a                         # all containers, including exited ones
sudo crictl ps -a --name kube-apiserver   # filter by name
sudo crictl logs <container-id>           # its output
sudo crictl logs --tail 20 <container-id> # the last 20 lines
sudo crictl logs --previous <container-id>
```

`ps -a` matters: a container that crashed is `Exited` and only shows with `-a`.

## How kubectl logs works, and why it fails

`kubectl logs` asks the API server, which asks the kubelet on the Pod's node, which reads the files above. So it breaks when any link in that chain is broken:

- the API server is down;
- the node is `NotReady` or the kubelet is stopped;
- the network between the API server and the kubelet's port (10250) is blocked.

A `NotReady` node is a common case: `kubectl logs` fails, yet the containers on that node may still be running and writing their files. In each case, SSH to the node and read the files or use `crictl logs`.

## Rotation

Logs would fill the disk if nothing trimmed them. The kubelet rotates each container's log file using two settings in its configuration file, `/var/lib/kubelet/config.yaml`:

| Setting | Default | Meaning |
|---|---|---|
| `containerLogMaxSize` | `10Mi` | Rotate the file when it reaches this size |
| `containerLogMaxFiles` | `5` | Keep at most this many files per container |

Older rotated files sit beside the current one. `kubectl logs` reads only the current file, so older output is only on the node, and only until it is rotated away. After changing these settings, restart the kubelet with `sudo systemctl restart kubelet`.

## The control plane's own logs

- **Static Pods** (API server, scheduler, controller manager, etcd on kubeadm clusters) are containers too: read them with `crictl logs` or under `/var/log/pods/kube-system_...`.
- **The kubelet** and **containerd** are systemd services, not containers: read them with `journalctl -u kubelet` and `journalctl -u containerd`.

## Cluster-level logging

Node files are short-lived and spread across nodes. For history and search, clusters run a log agent as a DaemonSet on every node; it reads these files and ships them to a central store.

## Worked example: the API server keeps restarting

`kubectl` answers "connection refused". On the control plane node:

```bash
sudo crictl ps -a --name kube-apiserver
sudo crictl logs --tail 20 <exited-container-id>
```

The last lines name a flag the API server didn't accept. Fix it in `/etc/kubernetes/manifests/kube-apiserver.yaml`, and the kubelet starts a new container. If no container appears at all, read `journalctl -u kubelet`.

## Try it

1. Create a Pod that writes to both streams: `kubectl run talker --image=busybox -- sh -c 'while true; do echo out; echo err >&2; sleep 5; done'`.
2. Find its node with `kubectl get pod talker -o wide`, then SSH to that node.
3. Read the file under `/var/log/pods/default_talker_*/talker/` and spot the `stdout` and `stderr` lines.
4. Read the same output with `sudo crictl logs`.
5. Clean up: `kubectl delete pod talker`.

## Exam tips

- When kubectl can't answer, use `crictl ps -a` and `crictl logs` on the node.
- Know the path pattern: `/var/log/pods/<namespace>_<pod>_<uid>/<container>/`.
- The kubelet's own logs come from `journalctl -u kubelet`, not from a file under `/var/log/pods`.
- If a task asks you to save logs to a file, redirect the output: `kubectl logs <pod> > /path/file`.

## Key terms

- **stdout and stderr**: a process's standard output and error streams.
- **CRI log format**: timestamp, stream, tag and message on each line.
- **crictl**: a command-line tool that talks to the container runtime directly.
- **Log rotation**: replacing a full log file with a new one and deleting the oldest.
