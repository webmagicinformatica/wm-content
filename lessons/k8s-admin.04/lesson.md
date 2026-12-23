# kubeadm init: the configuration file, control plane static Pods and the admin kubeconfig

One command turns a prepared Linux machine into a Kubernetes control plane: `kubeadm init`. It takes a minute or two and prints a lot of output. Knowing what it does, and where it writes its files, is what lets you fix a cluster later. This page creates a control plane, with flags and with a configuration file, and walks through what is left on the node.

## What kubeadm init does

`kubeadm init` runs a series of **phases**. You can see the full list with `kubeadm init --help`. The important ones, roughly in order:

1. **preflight**: checks the node (runtime, cgroups, swap, ports) and stops if something is wrong.
2. **certs**: creates a cluster certificate authority and certificates for every component in `/etc/kubernetes/pki`.
3. **kubeconfig**: writes kubeconfig files for the administrator, the kubelet, the scheduler and the controller manager.
4. **etcd** and **control-plane**: writes static Pod manifests for etcd, the API server, the controller manager and the scheduler into `/etc/kubernetes/manifests`.
5. **kubelet-start**: writes the kubelet's configuration and starts it; the kubelet then runs the static Pods.
6. **upload-config**, **mark-control-plane** and **bootstrap-token**: stores the cluster configuration in ConfigMaps, taints the node so ordinary Pods don't run there, and creates a token for joining nodes.
7. **addon**: installs CoreDNS and kube-proxy.

At the end it prints how to set up `kubectl` and a `kubeadm join` command for workers.

## Common flags

```bash
sudo kubeadm init \
  --pod-network-cidr=10.244.0.0/16 \
  --apiserver-advertise-address=192.168.64.10 \
  --kubernetes-version=v1.37.1
```

- `--pod-network-cidr`: the address range for Pod IPs. It must match what your network plugin expects, and must not overlap your node network or the Service range (10.96.0.0/12 by default).
- `--apiserver-advertise-address`: the node IP the API server listens on and advertises. Needed when the machine has more than one interface.
- `--control-plane-endpoint`: a stable DNS name or address (a load balancer) for the API server. Set it from the start if you might add control plane nodes later; it's hard to change afterwards.
- `--kubernetes-version`: the control plane version to install.

## A configuration file instead of flags

For anything repeatable, use a file. `kubeadm config print init-defaults` prints a complete example to start from.

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: InitConfiguration
localAPIEndpoint:
  advertiseAddress: 192.168.64.10
---
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
kubernetesVersion: v1.37.1
controlPlaneEndpoint: cp1:6443
networking:
  podSubnet: 10.244.0.0/16
  serviceSubnet: 10.96.0.0/12
```

```bash
sudo kubeadm init --config kubeadm-config.yaml
```

`InitConfiguration` holds settings for this node; `ClusterConfiguration` holds settings for the whole cluster, and kubeadm stores it in the `kubeadm-config` ConfigMap in `kube-system`, where upgrades read it.

## What is left on the node

```text
/etc/kubernetes/
├── admin.conf               # cluster administrator (kubeadm:cluster-admins group)
├── super-admin.conf         # break-glass, bypasses RBAC (system:masters)
├── controller-manager.conf
├── scheduler.conf
├── kubelet.conf
├── manifests/               # static Pods the kubelet runs
│   ├── etcd.yaml
│   ├── kube-apiserver.yaml
│   ├── kube-controller-manager.yaml
│   └── kube-scheduler.yaml
└── pki/                     # CA and component certificates, etcd/ subfolder
```

The control plane runs as **static Pods**: the kubelet reads the manifests folder and runs whatever is there. Editing one of those files restarts that component, which is how you change an API server flag.

## Set up kubectl

```bash
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
kubectl get nodes
```

Use `admin.conf` for daily administration. `super-admin.conf` belongs to the `system:masters` group, which RBAC can't restrict; keep it for emergencies only.

## NotReady is expected, for now

`kubectl get nodes` shows the node as `NotReady`, and the CoreDNS Pods stay `Pending`. That's because there is no Pod network yet: you install a CNI plugin next.

If `init` fails or you used the wrong settings, `sudo kubeadm reset` undoes it (then remove `/etc/cni/net.d` and `$HOME/.kube/config`) so you can run it again.

## Try it

1. On a prepared control plane VM, print the defaults with `kubeadm config print init-defaults`.
2. Write a short configuration file with your node IP, a version and `podSubnet: 10.244.0.0/16`.
3. Run `sudo kubeadm init --config` with it, and read the output.
4. Copy `admin.conf` to `~/.kube/config` and run `kubectl get nodes` and `kubectl get pods -n kube-system`.
5. List `/etc/kubernetes/manifests` and `/etc/kubernetes/pki`.
6. Clean up: keep the control plane for joining workers, or run `sudo kubeadm reset` to remove it.

## Exam tips

- Copy the `kubeadm join` command from the output into a file; if it's lost, `sudo kubeadm token create --print-join-command` makes a new one.
- A changed API server flag goes into `/etc/kubernetes/manifests/kube-apiserver.yaml`, not into a running Pod.
- `--pod-network-cidr` must match the network plugin's configuration, or Pods won't get working addresses.
- `NotReady` straight after `init` means no CNI plugin yet, not a broken control plane.

## Key terms

- **Phases**: the steps `kubeadm init` runs; each can be run alone with `kubeadm init phase`.
- **Static Pod**: a Pod the kubelet runs from a file in its manifests folder, without the scheduler.
- **admin.conf**: the administrator's kubeconfig written by kubeadm.
- **Pod network CIDR**: the address range Pod IPs come from.
- **ClusterConfiguration**: the cluster-wide kubeadm settings, stored in the `kubeadm-config` ConfigMap.
