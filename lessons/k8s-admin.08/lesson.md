# Upgrading a kubeadm cluster: control plane first, then each node

Kubernetes ships a new minor version about three times a year, and each one is supported for roughly fourteen months. Keeping a cluster current is routine work for an administrator, and on the CKA it's a common task: "upgrade the control plane and one worker to v1.37.x". kubeadm does the hard parts. Your job is to do the steps in the right order, one node at a time, so workloads keep running.

## The rules

- **One minor version at a time.** From v1.36 you go to v1.37, never straight to v1.38. Patch versions within a minor (v1.37.0 to v1.37.2) can be skipped freely.
- **Control plane first, then workers.** The kubelet may be older than the API server (up to three minor versions), but never newer.
- **Read the release notes first.** Look for removed APIs and deprecated flags that your manifests or Helm charts still use.
- **Back up etcd** before you start, with an etcd snapshot. An upgrade rarely fails, but you want a way back.

## Step 1: the package repository

The pkgs.k8s.io repositories are per minor version. Point the node at the new one, then refresh:

```bash
sudo sed -i 's/v1.36/v1.37/' /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
apt-cache madison kubeadm   # lists the 1.37.x versions available
```

The signing key is the same across minors, so you don't download it again.

## Step 2: upgrade kubeadm on the first control plane node

The packages are held so that `apt upgrade` doesn't move them by accident. Unhold, install the exact version, hold again:

```bash
sudo apt-mark unhold kubeadm
sudo apt-get install -y kubeadm='1.37.1-1.1'
sudo apt-mark hold kubeadm
kubeadm version
```

## Step 3: plan and apply

```bash
sudo kubeadm upgrade plan
sudo kubeadm upgrade apply v1.37.1
```

`upgrade plan` checks the cluster's health and prints the versions it can move to, plus any component configuration that needs a manual change. `upgrade apply` rewrites the control plane static Pod manifests (API server, controller manager, scheduler, etcd), upgrades CoreDNS and kube-proxy, and **renews the control plane certificates**. It ends with a success message saying the cluster was upgraded.

On any other control plane node, run `sudo kubeadm upgrade node` instead of `apply`: the cluster is already at the new version and that node only needs its own manifests updated.

## Step 4: the kubelet and kubectl on the control plane node

The control plane Pods now run v1.37, but the node's kubelet is still v1.36. Drain the node first, so that its regular Pods move elsewhere:

```bash
kubectl drain cp1 --ignore-daemonsets
sudo apt-mark unhold kubelet kubectl
sudo apt-get install -y kubelet='1.37.1-1.1' kubectl='1.37.1-1.1'
sudo apt-mark hold kubelet kubectl
sudo systemctl daemon-reload
sudo systemctl restart kubelet
kubectl uncordon cp1
```

`--ignore-daemonsets` is needed because DaemonSet Pods can't move; they stay and come back with the node. Add `--delete-emptydir-data` if a Pod uses an emptyDir volume, knowing that its data is lost.

## Step 5: each worker, one at a time

| Where | Command |
|---|---|
| worker | update the repository, then upgrade the **kubeadm** package |
| control plane | `kubectl drain w1 --ignore-daemonsets` |
| worker | `sudo kubeadm upgrade node` (updates the local kubelet configuration) |
| worker | upgrade **kubelet** and **kubectl**, `daemon-reload`, `restart kubelet` |
| control plane | `kubectl uncordon w1` |

Then repeat for w2. Upgrading one worker at a time keeps enough capacity for the Pods you drained. PodDisruptionBudgets can make a drain wait: that's them doing their job, not a fault.

## Checking

```bash
kubectl get nodes
```

The VERSION column changes node by node: cp1 first, then w1, then w2. Check that system Pods are Running in `kube-system`. The CNI plugin (Calico, Cilium) isn't part of the kubeadm upgrade: check its own compatibility notes and upgrade it separately if needed.

## Try it

1. On cp1, switch the repository to the next minor version and run `kubeadm upgrade plan` without applying.
2. If your practice cluster is one minor behind, upgrade it fully: cp1, then w1, then w2.
3. Watch `kubectl get nodes` between steps.

## Exam tips

- Read the task carefully: it often asks for an exact patch version and only some nodes.
- `kubeadm upgrade apply` once, on one control plane node; `kubeadm upgrade node` everywhere else.
- Run `drain` and `uncordon` from where kubectl works (usually the control plane), and the package steps on the node itself.
- Forgetting `uncordon` leaves the node SchedulingDisabled: a classic lost point.

## Key terms

- **Drain**: cordon a node and evict its Pods so they move to other nodes.
- **Cordon / uncordon**: mark a node unschedulable / schedulable again.
- **Version skew**: the allowed difference between component versions; the kubelet may lag the API server but never lead it.
