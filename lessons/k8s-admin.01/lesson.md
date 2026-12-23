# A practice cluster for administrators: kubeadm on three Multipass VMs

You can learn to *use* Kubernetes on any cluster. To learn to *run* one, you need a cluster you can install, upgrade, back up and break on purpose. A managed service hides exactly those parts. This page plans a small, free practice cluster on your own computer: three Ubuntu virtual machines made with Multipass, turned into a cluster with kubeadm.

## Why a real kubeadm cluster

Administrator work happens below the API:

- preparing nodes and installing the container runtime,
- creating the control plane with `kubeadm init` and joining nodes,
- upgrading the control plane and the kubelets one version at a time,
- backing up and restoring etcd,
- fixing a node whose kubelet won't start, or a control plane component with a broken manifest.

None of that is possible on a managed service, where the provider owns the control plane. A cluster built with kubeadm on plain Linux machines gives you every file, service and log to practise on.

## The plan: three VMs

| VM | Role | CPUs | Memory | Disk |
|---|---|---|---|---|
| `cp1` | control plane | 2 | 4 GB | 20 GB |
| `w1` | worker | 2 | 2 GB | 20 GB |
| `w2` | worker | 2 | 2 GB | 20 GB |

kubeadm needs at least 2 CPUs and 2 GB of memory on a control plane node; the extra memory on `cp1` leaves room for add-ons. In total you need about 8 GB of free memory on your computer. Two workers let you practise draining one node while workloads keep running on the other.

## Multipass

Multipass is a free tool from Canonical that launches Ubuntu VMs with one command on Windows, macOS and Linux. It uses the computer's own hypervisor (Hyper-V or VirtualBox on Windows, the macOS virtualization framework, KVM on Linux).

```bash
multipass launch 24.04 --name cp1 --cpus 2 --memory 4G --disk 20G
multipass launch 24.04 --name w1  --cpus 2 --memory 2G --disk 20G
multipass launch 24.04 --name w2  --cpus 2 --memory 2G --disk 20G
multipass list
```

`multipass list` shows each VM's state and IPv4 address. The VMs share a private network, so they can reach each other by IP. Add the names to `/etc/hosts` on every VM so you can use `cp1`, `w1` and `w2` instead of addresses (use your own IPs). Multipass VMs rebuild `/etc/hosts` from a cloud-init template at every boot, so first tell cloud-init to leave the file alone, or your lines vanish after a restart:

```bash
echo 'manage_etc_hosts: false' | sudo tee /etc/cloud/cloud.cfg.d/99-keep-hosts.cfg
sudo tee -a /etc/hosts <<'EOF'
192.168.64.10 cp1
192.168.64.11 w1
192.168.64.12 w2
EOF
```

Open a shell with `multipass shell cp1`. Stop all VMs when you finish with `multipass stop --all`, and start them again with `multipass start --all`.

## When kind is enough

kind (Kubernetes in Docker) runs a whole cluster as containers on one machine. It starts in about a minute and is ideal for practising objects and `kubectl`: Deployments, Services, RBAC, NetworkPolicies, Helm charts. Its nodes are containers, though, so it is not the place to practise `kubeadm upgrade`, kubelet troubleshooting or etcd restores. Use kind for quick drills and the VMs for administrator work.

| Practice | kind | kubeadm VMs |
|---|---|---|
| kubectl and API objects | yes | yes |
| Installing and joining nodes | no | yes |
| Upgrades and etcd restore | no | yes |
| Fixing kubelet and static Pods | no | yes |

## Breaking and rebuilding

A practice cluster is meant to be broken. When a VM is beyond repair, delete it and start again:

```bash
kubectl delete node w2
multipass delete w2 && multipass purge
multipass launch 24.04 --name w2 --cpus 2 --memory 2G --disk 20G
```

The new VM is blank and may get a new address: update `/etc/hosts` on every VM, prepare the node again and join it to the cluster.

## A habit for every task

Each task, in a lab or in an exam, follows the same routine: note the host (and the kubectl context, if the task names one), do the task, verify the result with `kubectl get` or a test request, and clean up what the task doesn't need.

## Try it

1. Install Multipass from its official site.
2. Launch `cp1`, `w1` and `w2` with the sizes above.
3. Run `multipass list` and add the three names to `/etc/hosts` on each VM.
4. From `cp1`, run `ping -c1 w1` and `ping -c1 w2`.
5. Clean up: run `multipass stop --all` when you are done for the day (keep the VMs if you will build a cluster on them).

## Exam tips

- Practise installation, upgrades and etcd restores on real VMs: the exam's tasks run on full Linux nodes reached with `ssh`.
- Get used to working on the node itself with `sudo`: many tasks need files under `/etc/kubernetes` or `/var/lib/kubelet`.
- Rebuild your cluster from scratch at least twice before the exam so the kubeadm steps feel routine.

## Key terms

- **kubeadm**: the official tool that bootstraps a Kubernetes cluster on machines you provide.
- **Multipass**: a free tool that launches Ubuntu virtual machines from the command line.
- **kind**: Kubernetes in Docker, a cluster whose nodes are containers, for quick tests.
- **Control plane node**: the machine that runs the API server, scheduler, controller manager and etcd.
- **Worker node**: a machine that runs your Pods.
