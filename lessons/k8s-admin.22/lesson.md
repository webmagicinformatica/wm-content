# Troubleshooting nodes: NotReady, the kubelet, containerd, journalctl, crictl and kubectl debug node

`kubectl get nodes` shows a worker as `NotReady`. Its Pods are being moved or stuck, and nothing new is scheduled there. A node is only as healthy as the kubelet and the container runtime running on it, so that's where the fix almost always is. This page goes from the node's conditions to the services, their logs and their configuration, and back to `Ready`.

## Read the node from the cluster first

```bash
kubectl get nodes
kubectl describe node w1
```

In `describe`, look at three parts:

- **Conditions**: `Ready`, `MemoryPressure`, `DiskPressure`, `PIDPressure` and, with some network plugins, `NetworkUnavailable`. `Ready: Unknown` with the message "Kubelet stopped posting node status" means the control plane hasn't heard from the kubelet at all.
- **Taints**: a node that isn't ready gets `node.kubernetes.io/not-ready` or `node.kubernetes.io/unreachable`, so no new Pods land on it. Pods already there tolerate these taints for five minutes by default, and then they are evicted.
- **The last heartbeat**: the time of the kubelet's last report. If it stopped minutes ago, the kubelet is down or can't reach the API server.

A pressure condition points at resources (memory, disk or process IDs). `Ready: Unknown` points at the kubelet itself.

## On the node: the two services

SSH to the node and check both services the node depends on:

```bash
sudo systemctl status kubelet
sudo systemctl status containerd
sudo journalctl -u kubelet -f              # follow the kubelet's log
sudo journalctl -u kubelet --no-pager | tail -20
```

The usual causes:

| Cause | What you see |
|---|---|
| The kubelet is stopped or disabled | `inactive (dead)`; fix with `sudo systemctl enable --now kubelet` |
| A wrong configuration file path | The kubelet restarts in a loop; the log says it can't load the config file |
| A bad or missing certificate | Log errors about the client certificate or the kubeconfig |
| Swap turned back on | Log error about swap; turn it off and remove it from `/etc/fstab` |
| A full disk | `DiskPressure: True`; free space under `/var` |
| containerd stopped | The kubelet logs errors connecting to the runtime socket |

## The kubelet's configuration files

On a kubeadm node, the kubelet's settings come from three places:

- `/var/lib/kubelet/config.yaml`: the KubeletConfiguration (static Pod path, log rotation, eviction thresholds and more).
- `/var/lib/kubelet/kubeadm-flags.env`: extra flags kubeadm wrote, such as the runtime endpoint.
- The **systemd drop-in** `10-kubeadm.conf`: it starts the kubelet with `--config`, `--kubeconfig` and the flags file. `systemctl cat kubelet` prints the unit and its drop-ins, wherever they live.

The kubelet's own kubeconfig, `/etc/kubernetes/kubelet.conf`, holds the address of the API server and the certificate it uses.

## Check the runtime with crictl

```bash
sudo crictl ps        # running containers
sudo crictl pods      # Pod sandboxes on this node
sudo crictl info      # runtime status, including whether the network is ready
```

`crictl` works even while the kubelet is down, because it talks straight to containerd. If `crictl info` reports that the network isn't ready, the CNI plugin's configuration in `/etc/cni/net.d` is missing or its Pod isn't running on this node.

## kubectl debug node

When you can't SSH to a node but the node still runs Pods, kubectl can give you a shell there:

```bash
kubectl debug node/w1 -it --image=busybox
```

It starts a Pod on that node with the node's root filesystem mounted at `/host`. Read `/host/var/lib/kubelet/config.yaml` or `/host/var/log/pods`, or run `chroot /host` for a shell that sees the node's own files. Delete the debug Pod (named `node-debugger-w1-...`) when you are done.

## Worked example: a wrong config path

```bash
sudo systemctl status kubelet
# Active: activating (auto-restart)
sudo journalctl -u kubelet --no-pager | tail -5
# "command failed" err="failed to load kubelet config file, path: /var/lib/kubelet/config.yml ..."
sudo systemctl cat kubelet | grep config
```

Someone changed `config.yaml` to `config.yml` in the drop-in. Fix the path, then:

```bash
sudo systemctl daemon-reload
sudo systemctl restart kubelet
kubectl get nodes -w        # from the control plane: w1 turns Ready
```

`daemon-reload` is needed because a systemd unit file changed. Within a minute the node reports `Ready`, and the not-ready taint is removed on its own. Finally, check the Pods on that node: anything that was stuck there should start again now that the kubelet is back.

## Try it

1. On a test worker, run `sudo systemctl stop kubelet`.
2. Watch `kubectl get nodes` until the node shows `NotReady`, then run `kubectl describe node` and read the conditions and taints.
3. On the node, read `journalctl -u kubelet` for the stop.
4. Clean up: `sudo systemctl start kubelet` and check the node turns `Ready` again.

## Exam tips

- Always check both `kubelet` and `containerd` with `systemctl status`.
- `journalctl -u kubelet` is the single most useful command for a NotReady node.
- After editing a unit or drop-in, run `systemctl daemon-reload` before restarting; after editing `config.yaml`, a restart is enough.
- Check that the kubelet is `enabled` as well as running, so the fix survives a reboot.

## Key terms

- **Node condition**: a status on a node, such as `Ready` or `DiskPressure`.
- **Heartbeat**: the kubelet's regular report that the node is alive.
- **Drop-in**: a systemd file that adds settings to a unit, such as `10-kubeadm.conf`.
- **kubectl debug node**: a Pod on the node with its root filesystem at `/host`.
