# Preparing nodes for kubeadm: containerd, cgroup v2, kernel modules, sysctls and swap

You run `kubeadm init` on a fresh Ubuntu server and it stops after a few seconds with a list of preflight errors. kubeadm checks the node before it changes anything, and a few settings have to be in place first. This page prepares a node so those checks pass: kernel modules, sysctls, the container runtime, the cgroup driver, cgroup v2 and swap. Do the same on every node, control plane and workers.

## Basic requirements

- At least **2 CPUs and 2 GB of memory** on a control plane node (workers can be smaller, but 2 GB is comfortable).
- A **unique hostname, MAC address and product_uuid** on each node (`cat /sys/class/dmi/id/product_uuid`). Cloned VMs sometimes share them.
- Network connectivity between all nodes, and these ports open:

| Port | Component | Node |
|---|---|---|
| 6443 | kube-apiserver | control plane |
| 2379-2380 | etcd | control plane |
| 10250 | kubelet API | all |
| 10256 | kube-proxy health | all |
| 10257 | kube-controller-manager | control plane |
| 10259 | kube-scheduler | control plane |
| 30000-32767 | NodePort Services | workers (and any node serving them) |

## Kernel modules

Container runtimes use the `overlay` filesystem module, and many network plugins need `br_netfilter` so bridged Pod traffic passes through the host's packet filter. Load them now and on every boot:

```bash
cat <<EOF | sudo tee /etc/modules-load.d/k8s.conf
overlay
br_netfilter
EOF
sudo modprobe overlay
sudo modprobe br_netfilter
```

## Sysctls

Pods on different nodes talk through the node, so the kernel must forward IPv4 packets. Some network plugins also expect bridged traffic to be visible to iptables:

```bash
cat <<EOF | sudo tee /etc/sysctl.d/k8s.conf
net.ipv4.ip_forward = 1
net.bridge.bridge-nf-call-iptables = 1
net.bridge.bridge-nf-call-ip6tables = 1
EOF
sudo sysctl --system
sysctl net.ipv4.ip_forward
```

The last command should print `net.ipv4.ip_forward = 1`. Files in `/etc/sysctl.d/` make the settings survive a reboot.

## The container runtime: containerd 2

The kubelet starts containers through the Container Runtime Interface (CRI). containerd is the most common runtime. **Kubernetes v1.36 and later need containerd 2**: the containerd project's support table lists 2.3 or later for v1.36 and v1.37, and containerd 1.7 is end of life. The `containerd` package in Ubuntu 24.04's own repository is still the 1.7 line, so install the official release binaries instead, as containerd's getting-started guide describes. Check the containerd and runc release pages on GitHub for the latest versions and set them first:

```bash
CONTAINERD_VERSION=2.3.8
RUNC_VERSION=1.6.1
ARCH=$(dpkg --print-architecture)
curl -LO "https://github.com/containerd/containerd/releases/download/v${CONTAINERD_VERSION}/containerd-${CONTAINERD_VERSION}-linux-${ARCH}.tar.gz"
sudo tar Cxzf /usr/local "containerd-${CONTAINERD_VERSION}-linux-${ARCH}.tar.gz"
sudo mkdir -p /usr/local/lib/systemd/system
sudo curl -L -o /usr/local/lib/systemd/system/containerd.service \
  https://raw.githubusercontent.com/containerd/containerd/main/containerd.service
curl -L -o runc "https://github.com/opencontainers/runc/releases/download/v${RUNC_VERSION}/runc.${ARCH}"
sudo install -m 755 runc /usr/local/sbin/runc
```

Then generate containerd's full configuration file, which the next step edits:

```bash
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml > /dev/null
```

You don't need the separate CNI plugins download for this course: the network plugin you install later puts its own binaries in `/opt/cni/bin`.

## The cgroup driver: systemd

Cgroups are how Linux limits a process's CPU and memory. On a systemd-based distribution with cgroup v2, the recommended cgroup driver is **systemd**, so that only one manager owns the cgroup tree. Since v1.34 the kubelet doesn't need its own setting for this: it **asks the runtime** through the CRI which driver to use, which is one reason containerd 2 is required. So the setting that matters is containerd's. In containerd 2 it sits under `[plugins.'io.containerd.cri.v1.runtime'.containerd.runtimes.runc.options]`:

```bash
sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
grep -n SystemdCgroup /etc/containerd/config.toml
sudo systemctl daemon-reload
sudo systemctl enable --now containerd
```

`grep` should show `SystemdCgroup = true`. If it prints nothing, add the line `SystemdCgroup = true` under that `runc.options` section yourself, then restart containerd.

## cgroup v2

Current Kubernetes expects **cgroup v2**, the unified hierarchy. Since v1.35 the kubelet refuses to start on a cgroup v1 node unless you override its `failCgroupV1` setting, and cgroup v1 support is being removed. Ubuntu 22.04 and later use cgroup v2 by default. Check:

```bash
stat -fc %T /sys/fs/cgroup
```

`cgroup2fs` means cgroup v2; `tmpfs` means the old v1 layout.

## Swap

By default the kubelet will not start while swap is on (`failSwapOn` is true). kubeadm's preflight only warns about swap, so `kubeadm init` then times out waiting for the kubelet. Swap can be supported, but it needs extra kubelet configuration. On a practice cluster the simple path is to turn it off now and at boot:

```bash
sudo swapoff -a
sudo sed -i '/\sswap\s/ s/^/#/' /etc/fstab
free -h
```

The `Swap:` line of `free -h` should show 0.

## Verify

```bash
systemctl is-active containerd
sudo ctr version
```

`active`, and a `Server` version from `ctr`, mean containerd is running and answering on its socket. `ctr` ships with containerd; `crictl` comes later with the Kubernetes packages (`cri-tools`), and then `sudo crictl info` confirms the kubelet's view of the runtime. The final check is `kubeadm init` itself: its preflight phase reports anything still missing.

## Try it

1. On one Ubuntu VM, load `overlay` and `br_netfilter` and make them persistent.
2. Set the three sysctls and apply them with `sysctl --system`.
3. Install containerd, generate `config.toml`, set `SystemdCgroup = true` and restart it.
4. Confirm cgroup v2 with `stat -fc %T /sys/fs/cgroup` and turn swap off.
5. Check containerd with `systemctl is-active containerd` and `sudo ctr version`.
6. Clean up: nothing to remove; keep the node prepared for installing Kubernetes.

## Exam tips

- Make every change persistent (`/etc/modules-load.d/`, `/etc/sysctl.d/`, `/etc/fstab`): a checker may test the node after a reboot.
- If a task says a node won't join, check containerd is running and its cgroup driver matches the kubelet's.
- Know where to read requirements quickly: the kubeadm installation page in the Kubernetes docs lists the ports and checks.
- `sysctl --system` applies files from `/etc/sysctl.d/`; `sysctl -w` alone does not survive a reboot.

## Key terms

- **Preflight checks**: tests kubeadm runs before it changes the node.
- **containerd**: a CRI container runtime the kubelet uses to run containers.
- **cgroup driver**: how the kubelet and runtime manage cgroups; `systemd` on systemd-based systems.
- **cgroup v2**: the unified Linux control group hierarchy current Kubernetes requires by default.
- **br_netfilter**: the kernel module that lets bridged traffic pass through iptables rules.
