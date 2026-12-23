# Installing kubeadm, kubelet and kubectl from the pkgs.k8s.io repositories

Your nodes are prepared and the container runtime runs. Now you need three programs on every node: **kubeadm** to build the cluster, the **kubelet** to run Pods on each node, and **kubectl** to talk to the API. This page installs a chosen Kubernetes version from the official package repositories and keeps it from moving by accident.

## The community repositories: pkgs.k8s.io

Kubernetes packages come from the community-owned repositories at `pkgs.k8s.io`. The old Google-hosted repositories (`apt.kubernetes.io` and `yum.kubernetes.io`) were frozen in 2023 and no longer receive packages, so old guides that use them fail.

The new repositories have **one repository per minor version**: `v1.36`, `v1.37` and so on. The repository you add decides which minor version you can install. To upgrade to the next minor version later, you change the repository line first.

## Install on Ubuntu or Debian (apt)

```bash
sudo apt-get update
sudo apt-get install -y apt-transport-https ca-certificates curl gpg
sudo mkdir -p -m 755 /etc/apt/keyrings
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.37/deb/Release.key | \
  sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.37/deb/ /' | \
  sudo tee /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
```

List the patch versions available, then install all three at the same version:

```bash
apt-cache madison kubeadm
sudo apt-get install -y kubelet='1.37.1-*' kubeadm='1.37.1-*' kubectl='1.37.1-*'
sudo apt-mark hold kubelet kubeadm kubectl
sudo systemctl enable --now kubelet
```

`apt-mark hold` stops an ordinary `apt-get upgrade` from moving the cluster to a new version. Upgrades should be deliberate, one node at a time, with `apt-mark unhold` and `hold` around them.

## Install on RHEL-family systems (dnf)

On Rocky Linux, AlmaLinux or RHEL, the repository is a file, and `exclude=` plays the role of the hold:

```ini
# /etc/yum.repos.d/kubernetes.repo
[kubernetes]
name=Kubernetes
baseurl=https://pkgs.k8s.io/core:/stable:/v1.37/rpm/
enabled=1
gpgcheck=1
gpgkey=https://pkgs.k8s.io/core:/stable:/v1.37/rpm/repodata/repomd.xml.key
exclude=kubelet kubeadm kubectl cri-tools kubernetes-cni
```

```bash
sudo dnf install -y kubelet kubeadm kubectl --disableexcludes=kubernetes
sudo systemctl enable --now kubelet
```

## The kubelet restarts in a loop: that's expected

Right after installation, `systemctl status kubelet` shows the kubelet starting, failing and restarting every few seconds. It has no configuration yet. `kubeadm init` (on the control plane) or `kubeadm join` (on a worker) writes its configuration, and then it settles. Don't try to fix it before that.

## Version skew

The components don't all have to run the same version, but there are limits:

| Component | Allowed versions compared with kube-apiserver |
|---|---|
| kubelet | the same, or up to three minor versions older; never newer |
| kubectl | one minor version older, the same, or one newer |
| kubeadm | the version you are installing or upgrading to |

That is why a cluster is upgraded control plane first, then kubelets: during the upgrade the kubelets are briefly older than the API server, which is allowed.

## Check what you installed

```bash
kubeadm version -o short
kubelet --version
kubectl version --client
```

All three should show the same `v1.37.x`.

## What each package does

It helps to know what you are installing before you hold it:

- **kubeadm** runs once per node, at install, join and upgrade time. It writes certificates, kubeconfig files and static Pod manifests, then gets out of the way. It is not a service and doesn't run between those commands.
- **kubelet** is a systemd service that runs all the time on every node, control plane nodes included. It reads its configuration from `/var/lib/kubelet/config.yaml`, registers the node with the API server and starts the Pods assigned to it through the container runtime.
- **kubectl** is only a client. You need it wherever you type commands, usually on the control plane node and your own computer; workers can run without it.

The packages also pull in `cri-tools` (which provides `crictl`) and the standard CNI plug-in binaries in `/opt/cni/bin`.

## Common mistakes

- Adding the repository for one minor version on the control plane and another on a worker. Keep the repository line the same on every node, except during an upgrade.
- Installing without a version, which picks the newest patch in the repository; a later node then ends up on a different patch from the first one.
- Forgetting `systemctl enable`, so the kubelet doesn't start again after a reboot.
- Following an old guide that still uses `apt.kubernetes.io`: the repository no longer serves current packages.

## Try it

1. On a prepared Ubuntu node, add the `pkgs.k8s.io` key and the repository for a minor version.
2. Run `apt-cache madison kubeadm` and pick a patch version.
3. Install kubelet, kubeadm and kubectl at that version and hold them.
4. Check the three versions and look at `systemctl status kubelet`.
5. Clean up: nothing to remove; the packages are needed to create the cluster.

## Exam tips

- The repository URL contains the minor version (`/v1.37/`): to install or upgrade to another minor version, edit that line first.
- Always pin the exact patch version a task asks for, and hold the packages afterwards.
- A crash-looping kubelet before `kubeadm init` or `join` is normal, not a fault to fix.
- The kubelet must never be newer than the API server.

## Key terms

- **pkgs.k8s.io**: the community-owned package repositories for Kubernetes, one per minor version.
- **Minor version**: the middle number in `v1.37.1`; patch versions are the last number.
- **apt-mark hold**: stops apt from upgrading a package until you unhold it.
- **Version skew policy**: the rules for how far apart component versions may be.
