# The Pod network in depth: CNI plugins, routes, overlays and Pod-to-Pod traffic across nodes

A Pod on one node calls a Pod on another node by its IP address, and it just works. When it stops working, you need to know what sits between the two Pods. This page follows one packet from Pod to Pod across nodes and shows where the CNI plugin set up each hop, and how to inspect it.

## The model: one IP per Pod, no NAT

Kubernetes asks every network implementation for three things:

- Every Pod gets its own IP address.
- Every Pod can reach every other Pod, on any node, using that IP, without NAT (network address translation).
- Agents on a node, such as the kubelet, can reach every Pod on that node.

Kubernetes doesn't build this network itself. A CNI plugin (Container Network Interface) such as Calico, Cilium or Flannel does. The container runtime calls the plugin's binaries in `/opt/cni/bin`, using the configuration in `/etc/cni/net.d`, every time a Pod starts or stops.

## On the node: namespace, veth pair, route

When a Pod starts, the runtime creates a **network namespace** for it: a private copy of the network stack with its own interfaces and routes. All containers in the Pod share it. The CNI plugin then wires it up:

1. It creates a **veth pair**, a virtual cable with two ends. One end goes inside the namespace as `eth0`; the other stays on the host (Calico names it `cali...`, Cilium `lxc...`).
2. It gives `eth0` an IP from the node's Pod range.
3. It connects the host end. Some plugins attach it to a bridge such as `cni0`; Calico adds a route for the Pod's IP that points at the host end instead.

So on the node, reaching a local Pod is a normal route lookup.

## Between nodes: routed or overlay

The packet must then cross the node network. There are two approaches.

| | Routed | Overlay |
|---|---|---|
| How | Nodes learn routes to each other's Pod ranges | Pod packets are wrapped in a packet between node IPs |
| Examples | Calico with BGP, Cilium native routing | VXLAN or Geneve encapsulation |
| Needs | A network that carries Pod IPs (often one subnet) | Only node-to-node IP reachability |
| Cost | No extra header | Extra header, so a smaller MTU |

In a **routed** setup, Calico runs a BGP agent on every node, and each node announces its Pod block to the others. In an **overlay**, the sending node wraps the Pod packet inside a UDP packet addressed to the other node; the receiving node unwraps it and hands it to the Pod. Overlays work on almost any network, which is why many plugins use them by default.

## The Pod CIDR

Each cluster has a Pod range, set when the cluster is created (with kubeadm, `--pod-network-cidr`). Each node gets a slice of it:

```bash
kubectl get node w1 -o jsonpath='{.spec.podCIDR}'
```

Some plugins use that field. Others, Calico included, manage their own IP pools and hand out smaller blocks, so check the plugin's own resources too (for Calico, its `IPPool` objects).

The Pod range must not overlap the node network or the Service range (`--service-cluster-ip-range`, `10.96.0.0/12` by default on kubeadm). If it does, a node cannot tell whether an address is a Pod, a node or a Service, and traffic goes to the wrong place. A common trap: nodes on `192.168.x.x` and a plugin default of `192.168.0.0/16`.

## Worked example: trace a packet

Pod `web-a` runs on node w1 with IP `10.244.1.10`; Pod `web-b` runs on w2 with `10.244.2.20`. On w1:

```bash
kubectl get pods -o wide              # Pod IPs and their nodes
ip addr                               # node interfaces: cali..., tunl0, vxlan.calico or cni0
ip route                              # where each Pod range goes
```

With Calico in BGP mode you might see:

```text
10.244.1.10 dev cali1a2b3c4d5e6 scope link
10.244.2.0/26 via 192.168.64.12 dev ens3 proto bird
```

The first line sends traffic for the local Pod into its veth. The second sends the whole w2 block to w2's node IP, a route learned over BGP. With an overlay, the same block would point at a tunnel device such as `vxlan.calico` instead.

To look inside a Pod's namespace from the node, find the Pod sandbox with crictl:

```bash
sudo crictl pods --name web-a -q
sudo crictl inspectp <pod-id> | grep -i netns
```

The path shows the namespace the runtime created. Each plugin also has its own tools, such as `calicoctl node status` for BGP peers and `cilium status` for Cilium.

## eBPF data planes

Some plugins use eBPF programs in the kernel instead of iptables rules. Cilium can also replace kube-proxy entirely, handling Service traffic itself. On such clusters there may be no kube-proxy Pods at all, and that is by design.

## Try it

1. Create two Pods: `kubectl run pa --image=busybox -- sleep 3600` and `kubectl run pb --image=busybox -- sleep 3600`.
2. Run `kubectl get pods -o wide`. If both landed on the same node, delete one and recreate it until they are on different nodes.
3. Ping across nodes: `kubectl exec pa -- ping -c 3 <pb-ip>`.
4. On pa's node, run `ip route` and find the route that covers pb's IP. Is it a direct route or a tunnel?
5. Clean up: `kubectl delete pod pa pb`.

## Exam tips

- If Pods on the same node can talk but Pods across nodes can't, look between the nodes: routes, tunnels and firewalls.
- `kubectl get pods -o wide` gives Pod IPs and nodes in one command; start there.
- Check `/etc/cni/net.d` and the plugin's Pods in `kube-system` (or the plugin's own namespace) when new Pods get no IP.
- A Pod range that overlaps the node or Service range causes strange failures; compare the three ranges first.

## Key terms

- **CNI plugin**: the program that gives each Pod its interface, IP and routes.
- **Network namespace**: a private network stack for one Pod.
- **veth pair**: a virtual cable joining the Pod's namespace to the host.
- **Overlay**: Pod packets wrapped in node-to-node packets (VXLAN, Geneve).
- **BGP**: the routing protocol Calico uses to share Pod routes between nodes.
- **Pod CIDR**: the address range Pod IPs come from.
