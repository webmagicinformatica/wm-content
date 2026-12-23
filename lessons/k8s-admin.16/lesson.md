# The Gateway API in practice: installing an implementation, listeners, hostnames and attaching routes

Two teams want their apps on the same public address: `store.example.com` and `blog.example.com`. You don't want each team editing one shared object, and you don't want either team able to take over the other's hostname. The Gateway API was designed for exactly this split. This page installs it, builds one shared Gateway, and attaches routes to it from two namespaces.

## What you install, and from where

The Gateway API is not built into Kubernetes. It comes in two parts:

1. **The CRDs** (custom resource definitions) from the Gateway API project. Install the **standard channel**, which holds the stable resources, including GatewayClass, Gateway, HTTPRoute and GRPCRoute (`gateway.networking.k8s.io/v1`) and ReferenceGrant (`v1beta1`).
2. **An implementation**: the controller that turns those objects into a working proxy. Examples include Envoy Gateway, NGINX Gateway Fabric, Cilium, Istio and the gateways of cloud providers.

Check the current release on gateway-api.sigs.k8s.io, set it in a variable, and apply the standard channel:

```bash
GATEWAY_API_VERSION=<release from the Gateway API docs>
kubectl apply --server-side -f \
  https://github.com/kubernetes-sigs/gateway-api/releases/download/${GATEWAY_API_VERSION}/standard-install.yaml
```

Server-side apply is used because the CRDs are large. Then install your implementation with its own instructions, usually a Helm chart. Most create a GatewayClass for you:

```bash
kubectl get gatewayclass
```

## Three resources, three owners

| Resource | Usually owned by | Says |
|---|---|---|
| GatewayClass | Infrastructure provider | Which controller runs Gateways of this class |
| Gateway | Cluster operator | Which ports, protocols and hostnames to listen on, and who may attach |
| HTTPRoute | Application team | Which requests go to which Service |

The split is the point: the operator controls the entry point, and each team controls only its own routes.

## Listeners

A Gateway has one or more **listeners**. Each has a `name`, a `protocol`, a `port`, an optional `hostname` and `allowedRoutes`, which says which namespaces may attach routes:

- `Same` (the default): only routes in the Gateway's own namespace.
- `All`: routes from any namespace.
- `Selector`: namespaces whose labels match a selector.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: shared-gw
  namespace: infra
spec:
  gatewayClassName: example-class
  listeners:
  - name: http
    protocol: HTTP
    port: 80
    hostname: "*.example.com"
    allowedRoutes:
      namespaces:
        from: Selector
        selector:
          matchLabels:
            gateway-access: "true"
```

Replace `example-class` with the name `kubectl get gatewayclass` shows.

## Attaching a route

An HTTPRoute names its Gateway in `parentRefs`. Add `sectionName` to attach to one listener only. `hostnames` must fall inside the listener's hostname, and `backendRefs` point at Services and ports.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: store
  namespace: store
spec:
  parentRefs:
  - name: shared-gw
    namespace: infra
    sectionName: http
  hostnames:
  - store.example.com
  rules:
  - backendRefs:
    - name: store
      port: 80
```

For this to attach, the `store` namespace needs the label: `kubectl label namespace store gateway-access=true`.

## Reading status

The Gateway API reports what happened in status conditions, so read them before guessing:

- **Gateway**: `Accepted` (the controller took it) and `Programmed` (the proxy is configured and has an address).
- **Route**, per parent Gateway: `Accepted` (the Gateway allowed it to attach) and `ResolvedRefs` (every backend exists and may be used).

```bash
kubectl get gateway -n infra
kubectl describe httproute store -n store
```

A route from a namespace the listener doesn't allow shows `Accepted: False` with the reason `NotAllowedByListeners`.

## The Gateway's address

Most implementations expose a Gateway through a LoadBalancer Service. On a cluster with no load balancer, such as a lab on your own VMs, the address may stay empty; use the implementation's option for a NodePort Service, or a tool such as MetalLB. The ADDRESS column of `kubectl get gateway` shows the result. If it stays empty, read the Gateway's `Programmed` condition: the controller usually says what it is waiting for.

## Worked example: two teams, one Gateway

1. The operator creates `shared-gw` in `infra` with the listener above.
2. Team `store` labels its namespace and creates the `store` route for `store.example.com`.
3. Team `blog` does the same in namespace `blog` for `blog.example.com`.
4. Both routes show `Accepted: True`. Test each with a Host header:

```bash
curl -H "Host: store.example.com" http://<gateway-address>/
curl -H "Host: blog.example.com" http://<gateway-address>/
```

## Try it

1. Install the standard-channel CRDs and an implementation on a test cluster.
2. Create the `infra`, `store` and `blog` namespaces, a Deployment and Service in each app namespace, the Gateway and two routes.
3. Remove the label from `blog` and watch its route's `Accepted` condition turn `False`.
4. Clean up: `kubectl delete namespace store blog infra`.

## Exam tips

- `allowedRoutes` defaults to `Same`: routes from other namespaces need `All` or a matching selector.
- Use `sectionName` when the task says to attach to one listener.
- Read route status with `kubectl describe`: `Accepted` and `ResolvedRefs` tell you which side is wrong.
- The Gateway API docs (gateway-api.sigs.k8s.io) have copyable examples of every resource.

## Key terms

- **GatewayClass**: names the controller that runs a set of Gateways.
- **Gateway**: an entry point with listeners.
- **Listener**: a port, protocol and hostname on a Gateway.
- **HTTPRoute**: rules that send HTTP requests to Services.
- **parentRefs**: the Gateways (and listeners) a route attaches to.
