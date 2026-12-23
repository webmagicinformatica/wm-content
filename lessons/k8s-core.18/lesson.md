# Services: ClusterIP, NodePort, LoadBalancer and headless

Your front end needs to call the API. The API runs as three Pods, their IP addresses change every time they are replaced, and some of them are not ready yet. The front end shouldn't have to know any of that. It should ask for `api` and reach a healthy Pod. That is the job of a **Service**.

A Service is like a reception desk: visitors ask for "accounts", not for a person's desk number.

## What a Service is

A Service **selects Pods by label** and gives them one **stable name** and one **stable virtual IP**. Behind it, the control plane keeps EndpointSlices with the addresses of the matching Pods that are **Ready**, and kube-proxy (or a replacement) sends traffic to them.

Three port fields are easy to mix up:

| Field | Meaning |
|---|---|
| `port` | The port clients use on the Service |
| `targetPort` | The port the container listens on (a number or a named container port) |
| `nodePort` | For NodePort and LoadBalancer: the port opened on every node |

## The types

The types build on each other, like circles inside circles:

- **ClusterIP** (default): a virtual IP reachable **only inside the cluster**. Use it for anything internal: APIs, databases, caches.
- **NodePort**: everything ClusterIP does, plus the **same port on every node**, from the range **30000 to 32767** by default. Traffic to any node's address on that port reaches the Service. Useful for tests and for putting your own load balancer in front.
- **LoadBalancer**: everything NodePort does, plus a request to the **cloud provider** for an **external load balancer** that sends traffic to the nodes. On your own hardware, something like MetalLB fills that role; in a kind cluster, cloud-provider-kind can.

Two special cases:

- **Headless** (`clusterIP: None`): no virtual IP and no load balancing by kube-proxy. DNS returns the **Pod IPs** directly. StatefulSets use it to give each Pod its own name, and some clients prefer to pick a Pod themselves.
- **ExternalName**: no selector and no proxying; the Service's DNS name returns a CNAME for an outside name, such as `db.example.com`.

## Worked example

```yaml
apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  type: ClusterIP
  selector:
    app: api
  ports:
  - name: http
    port: 80
    targetPort: 8080
```

Pods labelled `app: api` that listen on port 8080 are now reachable at `http://api` (port 80) from Pods in the same namespace. Change `type` to `NodePort` and add `nodePort: 30080` to open that port on every node, or set `type: LoadBalancer` to get an external address on a cloud.

## A Service with no endpoints

The most common Service problem: the Service exists, but requests fail or hang. Look at the endpoints first:

```bash
kubectl get endpointslices -l kubernetes.io/service-name=api
kubectl describe service api
```

If no addresses are listed, or none are ready, check three things in order:

1. **The selector matches the Pod labels.** Compare `kubectl get service api -o jsonpath='{.spec.selector}'` with `kubectl get pods --show-labels`. One letter's difference means no endpoints.
2. **The targetPort matches the container port.** If addresses are listed but connections are refused, the Service is sending traffic to a port nothing listens on.
3. **The Pods are Ready.** Pods failing their readiness probe are listed as not ready and get no traffic.

## Options worth knowing

- **sessionAffinity: ClientIP** sends the same client to the same Pod for a while.
- **externalTrafficPolicy: Local** (NodePort and LoadBalancer) only uses Pods on the node that received the traffic. It **keeps the client's source IP**, at the cost of uneven spreading.
- **internalTrafficPolicy: Local** does the same for traffic from inside the cluster, for example to reach a node agent on the same node.
- **trafficDistribution: PreferSameZone** asks for endpoints in the client's zone when they are available, which saves cross-zone traffic and latency. `PreferClose` is the older name for the same setting, and `PreferSameNode` goes one step further.

## Deprecated: externalIPs

`.spec.externalIPs` lets a Service claim any address you list, which a user who can create Services can abuse to intercept traffic. It was **deprecated in v1.36**, with removal planned for a later release. Use a LoadBalancer Service or a Gateway instead.

## Try it

You need a cluster and kubectl.

1. Create Pods: `kubectl create deployment web --image=nginx:1.29 --replicas=2`. They get the label `app=web`.
2. Create a Service with a selector that doesn't match: `kubectl create service clusterip webx --tcp=80:80`. Its selector is `app=webx`.
3. Run `kubectl get endpointslices -l kubernetes.io/service-name=webx`. No addresses are listed.
4. Fix the selector: `kubectl patch service webx -p '{"spec":{"selector":{"app":"web"}}}'`, then list the EndpointSlices again: two Pod addresses appear.
5. Call it from inside the cluster: `kubectl run tmp --rm -it --restart=Never --image=busybox:1.37 -- wget -qO- http://webx`. You get the nginx welcome page.
6. Clean up: `kubectl delete service webx` and `kubectl delete deployment web`.

## Common mistakes

- A selector with a typo, or one that also matches Pods from another app.
- Confusing `port` and `targetPort`.
- Using NodePort or LoadBalancer for services that only other Pods need.
- Expecting a LoadBalancer Service to get an external address on a cluster with no load balancer implementation: it stays `<pending>`.

## Key terms

- **Service**: a stable name and virtual IP for a set of Pods chosen by label.
- **ClusterIP**: the default type, reachable only inside the cluster.
- **NodePort**: a Service also reachable on a port on every node.
- **LoadBalancer**: a Service with an external load balancer in front.
- **Headless Service**: a Service with no virtual IP whose DNS name returns Pod IPs.
- **Endpoints**: the ready Pod addresses behind a Service.
