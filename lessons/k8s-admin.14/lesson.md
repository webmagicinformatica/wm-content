# Services under the hood: EndpointSlices, kube-proxy modes and ExternalName Services

You create a Service, call its IP from a Pod, and get no answer. The Service exists, the Pods are running, and still nothing. To find out why, you need to know how a Service's virtual IP is turned into a real Pod IP. This page follows that path: EndpointSlices, kube-proxy and the rules it writes on every node.

## A Service is a virtual IP plus a list

A ClusterIP Service gets an address from the Service range. No interface on any node owns that address. It works only because every node has packet rules that rewrite it to the IP of a real Pod.

Two things feed those rules:

- **The Service**: its ClusterIP, ports and type.
- **Its EndpointSlices**: the IPs and ports of the Pods behind it.

## EndpointSlices

When a Service has a selector, the EndpointSlice controller finds the matching Pods and writes their IPs and ports into EndpointSlice objects (`discovery.k8s.io/v1`). Each slice carries the label `kubernetes.io/service-name=<service>`. Each endpoint has conditions: only Pods whose readiness checks pass are marked `ready` and get new traffic.

```bash
kubectl get endpointslices -l kubernetes.io/service-name=web
```

The older Endpoints API is deprecated; read and write EndpointSlices instead.

A Service **without** a selector gets no slices automatically. You create them yourself, for example to point a Service at a database outside the cluster:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: legacy-db
spec:
  ports:
  - port: 5432
---
apiVersion: discovery.k8s.io/v1
kind: EndpointSlice
metadata:
  name: legacy-db-1
  labels:
    kubernetes.io/service-name: legacy-db
    endpointslice.kubernetes.io/managed-by: cluster-admins
addressType: IPv4
ports:
- name: ""
  protocol: TCP
  port: 5432
endpoints:
- addresses:
  - "192.168.10.50"
```

## kube-proxy and its modes

kube-proxy runs on every node; on kubeadm clusters it is a DaemonSet in `kube-system`. It watches Services and EndpointSlices and turns them into packet rules in the kernel.

| Mode | Status | Notes |
|---|---|---|
| `iptables` | Default on Linux | Rules in the `nat` table, chains named `KUBE-SVC-...` |
| `nftables` | Stable since v1.33 | Uses nftables, scales better with many Services |
| `ipvs` | Deprecated since v1.35 | Don't choose it for new clusters |

The mode is in the `kube-proxy` ConfigMap. An empty value means the default, iptables:

```bash
kubectl -n kube-system get configmap kube-proxy -o yaml | grep mode
```

## Seeing the rules

You rarely need to read the rules, but it helps to know where they are. On a node in iptables mode, each Service has a chain in the `nat` table; in nftables mode, kube-proxy keeps its own table:

```bash
sudo iptables -t nat -L KUBE-SERVICES -n | grep 10.96.120.15
sudo nft list table ip kube-proxy
```

If a Service has endpoints but its IP is missing from these rules, kube-proxy on that node is not doing its job: check its Pod and its logs.

## Ranges and ports

- The **Service CIDR** comes from the API server's `--service-cluster-ip-range` flag (kubeadm's default is `10.96.0.0/12`).
- **NodePort** Services open a port from 30000 to 32767 on every node by default.

## Traffic policy and affinity

`externalTrafficPolicy` applies to NodePort and LoadBalancer traffic:

- **Cluster** (default): any node accepts the traffic and may forward it to a Pod on another node. The client's source IP is replaced on the way.
- **Local**: a node only sends traffic to Pods on itself. The client's source IP is kept, but a node with no matching Pod drops the traffic.

`sessionAffinity: ClientIP` sends repeat requests from one client IP to the same Pod.

## ExternalName and LoadBalancer

An **ExternalName** Service has no ClusterIP and no proxying. It is only a DNS alias: a lookup of the Service name returns a CNAME to the name you set, such as `db.example.com`.

A **LoadBalancer** Service asks something outside Kubernetes for an external address. In a cloud, the cloud controller manager does this. On bare metal you need a tool such as MetalLB; without one, `EXTERNAL-IP` stays `<pending>`. By default a LoadBalancer Service also gets a NodePort, and the external load balancer sends traffic to that port on the nodes.

## Worked example: a Service with no endpoints

`kubectl get endpointslices -l kubernetes.io/service-name=web` shows `<unset>` under ENDPOINTS. Check in this order:

1. Compare the Service's selector with the Pod labels: `kubectl get svc web -o wide` and `kubectl get pods --show-labels`. A typo in one label is enough.
2. Check the Pods are Ready. A failing readiness probe keeps them out.
3. If endpoints exist but connections fail, compare the Service's `targetPort` with the port the container listens on.
4. Still failing? Check the kube-proxy Pods and their logs in `kube-system`.

## Try it

1. `kubectl create deployment web --image=nginx --replicas=3`
2. `kubectl expose deployment web --port=80`
3. `kubectl get endpointslices -l kubernetes.io/service-name=web` and note three Pod IPs.
4. `kubectl scale deployment web --replicas=1` and look again: one IP is left.
5. Clean up: `kubectl delete service web` and `kubectl delete deployment web`.

## Exam tips

- An empty EndpointSlice almost always means a selector that doesn't match, or Pods that aren't Ready.
- `kubectl expose` builds the selector for you and avoids typos.
- Remember port versus targetPort: the Service's port, and the container's port.
- Know where the kube-proxy mode lives: the `kube-proxy` ConfigMap in `kube-system`.

## Key terms

- **ClusterIP**: a Service's virtual IP from the Service range.
- **EndpointSlice**: an object listing the Pod IPs and ports behind a Service.
- **kube-proxy**: the node agent that turns Services into packet rules.
- **externalTrafficPolicy**: whether external traffic may cross nodes (Cluster) or stays on the receiving node (Local).
- **ExternalName**: a Service that is only a DNS alias.
