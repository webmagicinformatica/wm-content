# The Kubernetes network model: Pod IPs, CNI plugins and kube-proxy

A Pod on one node calls a Pod on another node by its IP address, and it just works. No port mapping, no address translation, no firewall rules written by hand. A minute later that Pod is replaced and has a new address, yet the callers that use a Service name never notice. Neither of these is magic: Kubernetes sets a few simple rules, and two pieces of software, a **CNI plugin** and **kube-proxy**, make them true.

Think of it this way: every Pod gets its own phone number, and a Service is a switchboard number that forwards each call to whoever is on duty.

## The rules

Kubernetes requires that:

1. **Every Pod gets its own IP address**, unique in the cluster.
2. **Pods can reach all other Pods** on any node **without NAT** (network address translation): the address a Pod sees for itself is the address others use to reach it.
3. **Agents on a node**, such as the kubelet, can reach every Pod on that node.

These rules make a Pod feel like a small machine on a flat network. Apps don't need to know which node they run on or map ports to avoid clashes. (Who is *allowed* to talk to whom is a separate question, answered with NetworkPolicies.)

## Inside one Pod: localhost

All containers in a Pod share one **network namespace**: one IP address, one set of ports. They talk to each other over `localhost`, and two containers in the same Pod can't both listen on the same port.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: shared-net
spec:
  containers:
  - name: web
    image: nginx:1.29
    ports:
    - containerPort: 80
  - name: client
    image: busybox:1.37
    command: ["sh", "-c", "while true; do wget -qO- http://localhost:80 | head -n 4; sleep 10; done"]
```

The `client` container fetches the page from `web` at `localhost:80`, because they share the Pod's network.

## CNI plugins wire the Pods

Kubernetes itself doesn't create Pod networks. When a Pod starts, the kubelet asks the container runtime to set up the Pod, and the runtime calls a **CNI plugin** (Container Network Interface: a standard for network plugins). The plugin:

- creates the Pod's network interface inside its network namespace,
- assigns it an IP address, often from a range of addresses given to its node,
- sets up routes so traffic can reach other Pods.

Which plugin you use decides how the network works. Examples:

| Plugin | Notes |
|---|---|
| **Calico** | Routed networking or overlays, with network policy support |
| **Cilium** | eBPF-based; can also replace kube-proxy |
| **Flannel** | A simple overlay network |
| **Amazon VPC CNI** | Gives Pods addresses from the cloud network itself; other clouds have similar plugins |
| **kindnet** | The default in kind clusters |

## Pod to Pod across nodes

When the two Pods are on different nodes, the plugin moves the packet in one of two ways:

- **Routed**: the network knows which node owns which Pod range, and packets travel as they are.
- **Overlay**: the packet is wrapped inside another packet addressed to the other node, using an encapsulation such as **VXLAN** or **Geneve**, and unwrapped on arrival. This works on almost any network, at the cost of a little overhead.

## Services and kube-proxy

Pod IPs change whenever Pods are replaced, so clients use a **Service**: a stable name and a stable **virtual IP**. No machine actually owns that address. Instead, **kube-proxy**, which runs on every node, watches Services and their endpoints and programs packet rules in the node's kernel. When a packet is sent to the Service's virtual IP, the rules rewrite it to the address of one healthy Pod.

kube-proxy has modes:

- **iptables**: still the default on most clusters.
- **nftables**: generally available since v1.33 and the recommended choice on Linux.
- **ipvs**: deprecated since v1.35; plan to move off it.

Some CNI plugins, such as Cilium, can **replace kube-proxy** entirely and handle Services with eBPF programs in the kernel.

## EndpointSlices

Which Pods are behind a Service? The control plane keeps **EndpointSlices**: lists of the IP addresses and ports of the Pods that match the Service's selector, with their readiness. kube-proxy reads them. A Pod that fails its readiness probe is marked not ready and stops getting traffic.

```bash
kubectl get endpointslices -l kubernetes.io/service-name=web
```

## Dual-stack

Clusters can give Pods and Services both an **IPv4 and an IPv6** address, if the cluster and the CNI plugin are set up for it. A Service chooses with `ipFamilyPolicy` and `ipFamilies`.

## Try it

You need a cluster and kubectl.

1. Apply the `shared-net` Pod above, then read the client's output: `kubectl logs shared-net -c client`. You see the start of the nginx welcome page, fetched over localhost.
2. Show Pod IPs and nodes: `kubectl get pods -o wide`. Each Pod has its own IP.
3. Create a Deployment and a Service: `kubectl create deployment web --image=nginx:1.29 --replicas=3` and `kubectl expose deployment web --port=80`.
4. Compare the Service's virtual IP (`kubectl get service web`) with the Pod IPs in `kubectl get endpointslices -l kubernetes.io/service-name=web`.
5. Clean up: `kubectl delete pod shared-net`, `kubectl delete service web` and `kubectl delete deployment web`.

## Common mistakes

- Testing a Service with `ping`: in most modes its virtual IP isn't a real interface, only rules for its ports. Test the port instead.
- Two containers in one Pod listening on the same port.
- Hard-coding Pod IPs, which change with every replacement.
- Assuming every cluster uses the same plugin and kube-proxy mode; check before you troubleshoot.

## Key terms

- **Pod IP**: the address every Pod gets, reachable from all other Pods without NAT.
- **CNI plugin**: software that wires each Pod into the network.
- **Overlay network**: Pod traffic wrapped in packets between nodes, for example with VXLAN.
- **kube-proxy**: programs node rules that send Service traffic to Pods.
- **EndpointSlice**: the list of Pod addresses behind a Service.
