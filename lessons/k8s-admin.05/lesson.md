# Installing a CNI plugin and joining worker nodes with kubeadm join

Right after `kubeadm init`, the control plane node reports `NotReady` and the CoreDNS Pods sit in `Pending`. Nothing is broken: the cluster simply has no Pod network yet. This page installs a network plugin so the node turns `Ready`, then joins worker nodes to the cluster.

## Why a CNI plugin is needed

Kubernetes defines the network model (every Pod gets its own IP and can reach every other Pod) but doesn't implement it. A **CNI plugin** does. When the kubelet starts a Pod, the container runtime calls the plugin, which gives the Pod an address from the Pod network range and connects it to the node and to other nodes.

Until a plugin is installed and its configuration file appears in `/etc/cni/net.d`, the kubelet reports the node's network as not ready, so the node stays `NotReady` and Pods that need the Pod network, such as CoreDNS and your applications, can't start.

## Choosing a plugin

| Plugin | Notes |
|---|---|
| **Calico** | routed or overlay networking, full NetworkPolicy support; installed with an operator or a Helm chart |
| **Cilium** | eBPF data plane, NetworkPolicy plus its own L7 policies, can replace kube-proxy; installed with its CLI or Helm |
| **Flannel** | simple overlay, no NetworkPolicy enforcement on its own; one manifest |

Three things decide the choice: the Pod CIDR (it must match what you gave `kubeadm init`), whether you need NetworkPolicies (Flannel alone doesn't enforce them), and how it's installed and upgraded.

## Install Calico

Calico publishes a Helm chart for its operator. On Ubuntu you can install Helm with snap, then the chart:

```bash
sudo snap install helm --classic
helm repo add projectcalico https://docs.tigera.io/calico/charts
helm install calico projectcalico/tigera-operator \
  --namespace tigera-operator --create-namespace
```

The operator creates Calico's Pods in the `calico-system` namespace and reads the Pod CIDR from the cluster's kubeadm configuration. Watch them start:

```bash
kubectl get pods -n calico-system -w
kubectl get nodes
```

When the `calico-node` Pod on the node is `Running`, the node turns `Ready` and CoreDNS starts. Check the plugin's files on the node with `ls /etc/cni/net.d` and `ls /opt/cni/bin`.

Calico's documentation also offers plain manifests (`tigera-operator.yaml` and `custom-resources.yaml`); use the version its install page shows.

## Join worker nodes

`kubeadm init` printed a join command. It contains three things:

```bash
sudo kubeadm join cp1:6443 \
  --token abcdef.0123456789abcdef \
  --discovery-token-ca-cert-hash sha256:<hash of the cluster CA>
```

- the **API server endpoint** the worker connects to,
- a **bootstrap token**, which lets the new kubelet authenticate once and request its own certificate,
- the **CA certificate hash**, which lets the worker check it is talking to the right cluster before trusting it.

Run it with `sudo` on each prepared worker (runtime, modules, sysctls and packages in place). The worker's kubelet starts, gets a certificate, registers the node and starts the network plugin's Pod there.

## Tokens expire

Bootstrap tokens last 24 hours by default. If you add a worker later, or lose the output, create a new token and print a complete join command on the control plane:

```bash
sudo kubeadm token list
sudo kubeadm token create --print-join-command
```

## Check the result

```bash
kubectl get nodes -o wide
kubectl get pods -n kube-system -o wide
kubectl get pods -n calico-system -o wide
```

All nodes should be `Ready`, with one `kube-proxy` and one `calico-node` Pod on each. The `ROLES` column shows `<none>` for workers. A label such as `node-role.kubernetes.io/worker=` changes what it shows, but it's only cosmetic: scheduling doesn't depend on it.

## Try it

1. On a fresh control plane, run `kubectl get nodes` and note `NotReady`.
2. Install Calico with Helm and watch the `calico-system` Pods and the node status.
3. Print a join command with `sudo kubeadm token create --print-join-command`.
4. Run it on each worker, then check `kubectl get nodes -o wide`.
5. Run a three-replica nginx Deployment and see its Pods spread over the workers.
6. Clean up: delete the test Deployment; keep the cluster.

## Exam tips

- A node that is `NotReady` right after joining often just needs its CNI Pod to start; check `kubectl get pods -A -o wide` for that node.
- `sudo kubeadm token create --print-join-command` is the quickest way to a working join command.
- Run `kubeadm join` on the worker, not on the control plane, and with `sudo`.
- If Pods get addresses outside the expected range, compare the plugin's IP pool with the `podSubnet` in the `kubeadm-config` ConfigMap.

## Key terms

- **CNI plugin**: software that gives Pods network interfaces and addresses and connects them across nodes.
- **Bootstrap token**: a short-lived token that lets a new node join and request its certificate.
- **Discovery token CA cert hash**: the hash of the cluster CA a joining node checks before trusting the API server.
- **calico-node**: the Calico agent Pod that runs on every node (a DaemonSet).
