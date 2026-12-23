# Your CKS practice cluster: kubeadm and Cilium on two Multipass VMs

Security tasks touch parts of a cluster that managed services hide: the API server's manifest, the kubelet's configuration file, AppArmor and seccomp profiles on a node, the etcd data. To practise them, you need a cluster where all of that is yours to edit and break. Two small virtual machines on your own computer are enough.

## Why a kubeadm cluster

- On a **managed** service (EKS, AKS, GKE), the provider runs the control plane. You can't edit `kube-apiserver` flags, read etcd, or change the control plane's admission plugins.
- A **kubeadm** cluster runs the control plane as static pods from files in `/etc/kubernetes/manifests`, exactly the layout most security tasks expect.
- Breaking it costs nothing: you can roll back to a snapshot or rebuild it in minutes.

## The shape of the lab

| Machine | Role | Size |
|---|---|---|
| `cp1` | Control plane: API server, etcd, controller manager, scheduler, kubelet | 2 CPUs, 4 GB memory, 20 GB disk |
| `worker1` | Worker: kubelet and your workloads | 2 CPUs, 3 GB memory, 20 GB disk |

Both run **Ubuntu 24.04 LTS** in **Multipass**, Canonical's free tool for launching Ubuntu VMs on Windows, macOS and Linux. Together they need about 8 GB of free memory. If your computer can't spare it, the same steps work on two small cloud VMs; stop them when you are not using them, because cloud VMs cost money while they run.

## The software

- **containerd** as the container runtime, configured to use the systemd cgroup driver like the kubelet.
- **kubeadm, kubelet and kubectl** from the community package repository `pkgs.k8s.io`, which has a separate repository per minor version. The lab installs **one minor version behind the current exam version**, so the upgrade lab can move it forward exactly like a real upgrade.
- **Cilium** as the CNI plugin, installed with the Cilium CLI. Cilium enforces standard NetworkPolicies, adds its own L7-aware policies, and can encrypt traffic between pods, all of which appear in later labs.

## The steps, in outline

1. `multipass launch 24.04 --name cp1 --cpus 2 --memory 4G --disk 20G`, and the same for `worker1` with 3G.
2. On both: turn swap off, load the `overlay` and `br_netfilter` kernel modules, enable IP forwarding, install containerd 2.x and the three Kubernetes packages, and hold their versions.
3. On `cp1`: `kubeadm init` with a pod network range that doesn't overlap your VM network, then copy `/etc/kubernetes/admin.conf` to `~/.kube/config`.
4. On `worker1`: run the `kubeadm join` command that `init` printed.
5. Install Cilium and wait for `cilium status` to report OK; `kubectl get nodes` then shows both nodes Ready.
6. Stop both VMs and take a snapshot (`multipass snapshot cp1`), so later labs can roll back.

The lab guide has every command, ready to copy.

## Where the security-relevant files live

| Path (on the node) | What it is |
|---|---|
| `/etc/kubernetes/manifests/` | Static pod manifests: kube-apiserver, etcd, controller manager, scheduler |
| `/etc/kubernetes/pki/` | The cluster's certificates and keys, including the CA and etcd certificates |
| `/var/lib/kubelet/config.yaml` | The kubelet's configuration |
| `/var/lib/kubelet/seccomp/` | Custom seccomp profiles |
| `/etc/apparmor.d/` | AppArmor profiles |
| `/var/log/kubernetes/` | Where the audit log goes once you turn it on |

## Habits from now on

- **Back up before you edit**: `cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/`. Never leave a backup inside the manifests folder.
- **Watch the restart**: after editing a manifest, `crictl ps` until the new container is running; after a kubelet change, `systemctl restart kubelet` and `systemctl status kubelet`.
- **Verify** every change the way a grader would.
- **Roll back** with `multipass restore` when a lab leaves the cluster in a bad state, or delete and rebuild.

## Try it

1. Install Multipass and check `multipass version`.
2. Read the lab guide once from start to end before running anything.
3. Build the cluster, then run `kubectl get nodes -o wide` and `cilium status`.
4. Nothing to clean up: you'll use the cluster in every lab. Stop the VMs with `multipass stop cp1 worker1` when you finish for the day.

## Common mistakes

- Leaving swap on, or forgetting `SystemdCgroup = true` in containerd's config: the kubelet won't run properly.
- A pod network range that overlaps the VMs' own network.
- Running `kubeadm join` with an expired token: create a new one with `kubeadm token create --print-join-command`.
- Editing manifests without a backup.

## Key terms

- **kubeadm**: the Kubernetes tool that installs and upgrades clusters.
- **Multipass**: a free tool that launches Ubuntu virtual machines.
- **Static pod**: a pod the kubelet runs from a file, used for control plane components.
- **CNI plugin**: the network plugin that connects pods and enforces policies; here, Cilium.
