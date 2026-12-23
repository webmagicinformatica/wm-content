# A highly available control plane: stacked or external etcd, a load-balanced endpoint and joining control plane nodes

A cluster with one control plane node works well until that node stops. Running Pods keep running, because the kubelets on the workers carry on, but nothing can change: no new Deployments, no scheduling, no rescheduling when a worker fails, and kubectl stops answering. A **highly available (HA)** control plane runs on three or more nodes, so losing one is an inconvenience, not an outage.

## Two shapes: stacked or external etcd

| | Stacked etcd | External etcd |
|---|---|---|
| Where etcd runs | one member on each control plane node | on its own dedicated hosts |
| Machines | 3 control plane nodes | 3 control plane + 3 etcd nodes |
| Set up | kubeadm does it all (the default) | you build etcd first, then point kubeadm at it |
| Risk | losing a node loses an API server **and** an etcd member | the two fail independently |

Stacked is simpler and cheaper, and it's what most kubeadm clusters use. External etcd costs more machines but separates the failure of the data store from the failure of the API servers.

## Quorum: why three, not two

etcd only accepts writes when a **majority** of its members agree. That majority is the quorum.

| Members | Quorum | Can lose |
|---|---|---|
| 1 | 1 | 0 |
| 2 | 2 | 0 |
| 3 | 2 | 1 |
| 5 | 3 | 2 |

Two members are no better than one: lose either and there's no majority. Use an odd number, normally three or five. If quorum is lost, etcd stops accepting writes, and the API server can't change anything until enough members are back (or you restore from a snapshot).

## A stable endpoint

Clients, kubelets and kubeconfig files need one address for the API server that keeps working whichever node is down. That's the **control plane endpoint**: a load balancer (HAProxy, a cloud load balancer) in front of port 6443 on every control plane node, or a virtual IP that moves between nodes (kube-vip, or keepalived with HAProxy).

You set it at the very start, because it's written into every certificate and kubeconfig:

```bash
sudo kubeadm init \
  --control-plane-endpoint "k8s-api.lab.internal:6443" \
  --upload-certs \
  --pod-network-cidr 10.244.0.0/16
```

Adding an endpoint to a single-node cluster later means regenerating certificates, so decide early.

## Joining more control plane nodes

`--upload-certs` stores the control plane certificates, encrypted, in a Secret in `kube-system` for two hours. `kubeadm init` prints two join commands. The one for control plane nodes adds two flags:

```bash
sudo kubeadm join k8s-api.lab.internal:6443 \
  --token <token> \
  --discovery-token-ca-cert-hash sha256:<hash> \
  --control-plane \
  --certificate-key <key>
```

The new node downloads the certificates, starts its own API server, controller manager and scheduler as static Pods and, with stacked etcd, adds an etcd member. If the two hours have passed, make a new key on an existing control plane node:

```bash
sudo kubeadm init phase upload-certs --upload-certs
sudo kubeadm token create --print-join-command --certificate-key <key>
```

## Leader election

API servers are all active together behind the load balancer. The **controller manager** and **scheduler** are different: two schedulers acting at once would fight. They use leader election: one instance holds a Lease and does the work, and the others wait. See who leads:

```bash
kubectl -n kube-system get lease kube-scheduler kube-controller-manager
```

HOLDER shows the instance in charge: its node's hostname plus an ID. If its node fails, another instance takes the Lease within seconds.

## Checking etcd health

```bash
sudo ETCDCTL_API=3 etcdctl \
  --endpoints https://127.0.0.1:2379 \
  --cacert /etc/kubernetes/pki/etcd/ca.crt \
  --cert /etc/kubernetes/pki/etcd/server.crt \
  --key /etc/kubernetes/pki/etcd/server.key \
  member list -w table
```

Swap `member list` for `endpoint health --cluster` to check every member. All three should be `started` and healthy.

## Try it

On a practice cluster with one control plane node, build HA on paper: draw the three-node layout, mark which node holds each Lease, and work out how many etcd members you can lose with three and with five. If you have the memory for three more VMs, build a stacked HA cluster behind HAProxy.

## Key terms

- **Quorum**: the majority of etcd members needed to accept a write.
- **Control plane endpoint**: the single, stable address that reaches any healthy API server.
- **Leader election**: how only one controller manager and one scheduler act at a time, using Lease objects.
