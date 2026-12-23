# Gateway API basics: GatewayClass, Gateway and HTTPRoute

The platform team runs one shared entry point for the cluster. Three app teams want to publish their own routes through it, one of them wants to send 10% of traffic to a new version, and nobody wants a single YAML file that every team edits. With Ingress, that means one crowded resource full of controller-specific annotations. **Gateway API** was designed for exactly this situation.

Think of it this way: the **GatewayClass** is the brand of front door, the **Gateway** is the door fitted to the building, and each team puts up its own **HTTPRoute** signs behind it.

## What Gateway API is

Gateway API is the **successor to Ingress** for routing traffic into a cluster. It is:

- **Standard**: routing features such as header matches, traffic splits and rewrites are part of the API, not annotations, so manifests work across implementations.
- **Expressive**: HTTP, gRPC, TLS, TCP and UDP routing.
- **Role-oriented**: separate resources for the people who own each part.

It is implemented by many controllers, including **Envoy Gateway**, **Istio**, **Cilium**, **NGINX Gateway Fabric**, **Traefik** and the gateway controllers of cloud providers. Its resources are **CustomResourceDefinitions (CRDs) installed separately** from Kubernetes. The current release is **v1.6**, whose standard channel includes GatewayClass, Gateway, HTTPRoute, GRPCRoute, ReferenceGrant and, since v1.6, TCPRoute and UDPRoute alongside TLSRoute.

## The resources and their owners

| Resource | Says | Usually owned by |
|---|---|---|
| **GatewayClass** | Which controller implements Gateways of this type (cluster-wide) | The infrastructure provider |
| **Gateway** | An actual entry point: **listeners** with port, protocol, hostname and TLS | The cluster operator or platform team |
| **HTTPRoute**, **GRPCRoute**, TLSRoute, TCPRoute, UDPRoute | Which requests go to which Services | App teams |

A route attaches to a Gateway with **`parentRefs`**. The Gateway decides which routes it accepts.

## Worked example

The platform team's Gateway, in namespace `infra`:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: shared-gw
  namespace: infra
spec:
  gatewayClassName: example-gateway-class
  listeners:
  - name: https
    protocol: HTTPS
    port: 443
    hostname: "*.example.com"
    tls:
      mode: Terminate
      certificateRefs:
      - name: wildcard-example-com
    allowedRoutes:
      namespaces:
        from: Selector
        selector:
          matchLabels:
            gateway-access: "true"
```

An app team's route, in namespace `shop`:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: shop
  namespace: shop
spec:
  parentRefs:
  - name: shared-gw
    namespace: infra
    sectionName: https
  hostnames:
  - shop.example.com
  rules:
  - matches:
    - path:
        type: PathPrefix
        value: /api
    backendRefs:
    - name: api-v1
      port: 80
      weight: 90
    - name: api-v2
      port: 80
      weight: 10
  - matches:
    - path:
        type: PathPrefix
        value: /
    backendRefs:
    - name: web
      port: 80
```

The Gateway terminates HTTPS for any `*.example.com` name with the certificate in the Secret `wildcard-example-com`. It only accepts routes from namespaces labelled `gateway-access: "true"`. The `shop` route sends `/api` traffic **90/10** between two versions of the API, a canary written in plain YAML, and everything else to `web`.

## Features built in, not annotations

An HTTPRoute rule can match on **path**, **headers**, **query parameters** and **method**, and can apply **filters**: **redirects** (for example HTTP to HTTPS), **URL rewrites**, **request and response header changes** and request mirroring. **Weighted backendRefs** split traffic for canaries and blue/green moves. Because these are fields, not annotations, they are validated by the API server and portable between implementations, though not every implementation supports every optional feature.

## Cross-namespace safety

Two mechanisms stop one team from hijacking another's traffic:

- **allowedRoutes** on a listener: which namespaces may attach routes (`Same`, `All` or a `Selector`).
- **ReferenceGrant**: a route in one namespace may only send traffic to a Service in **another** namespace if that namespace has a ReferenceGrant allowing it. The owner of the target opts in.

## Reading status

Every resource reports **status conditions**, written by the controller:

```bash
kubectl get gateway -n infra
kubectl describe httproute shop -n shop
```

A Gateway shows **Programmed** when it is ready and has an address. A route shows, for each parent, **Accepted** (the Gateway took it) and **ResolvedRefs** (its backends exist and are allowed). If a route doesn't work, read these first: they usually name the reason, such as a namespace that isn't allowed or a Service that doesn't exist.

## Moving from Ingress

Map each Ingress to a **Gateway listener** (host, port, TLS) owned by the platform team and one or more **HTTPRoutes** owned by the app teams. The **Ingress2Gateway** tool converts many Ingress objects as a starting point. Test the result: behaviour that used to come from annotations needs checking.

## Try it

You need a cluster and kubectl. Without a Gateway implementation, the resources are accepted but no traffic flows: the Gateway shows `PROGRAMMED` `Unknown`, waiting for a controller, and the HTTPRoute gets no status.

1. Install the standard channel CRDs: `kubectl apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.6.2/standard-install.yaml`.
2. Check them: `kubectl get crd | grep gateway.networking.k8s.io`.
3. Create the namespaces: `kubectl create namespace infra`, `kubectl create namespace shop` and `kubectl label namespace shop gateway-access=true`.
4. Save the two examples as `gateway.yaml` and `route.yaml` and apply them.
5. Run `kubectl get gateway -n infra` and `kubectl get httproute -n shop`. With no controller for `example-gateway-class`, nothing reports Programmed or Accepted.
6. Clean up: `kubectl delete namespace infra shop`. Keep the CRDs if you plan to install an implementation; otherwise remove them with `kubectl delete -f` and the same URL.

## Common mistakes

- Forgetting that the CRDs and an implementation must both be installed.
- A route in a namespace the listener doesn't allow: it is not Accepted.
- Pointing a route at a Service in another namespace without a ReferenceGrant.
- Assuming every implementation supports every optional feature: check its conformance report.

## Key terms

- **Gateway API**: the role-oriented successor to Ingress.
- **GatewayClass**: a type of Gateway and the controller that implements it.
- **Gateway**: an entry point with listeners.
- **HTTPRoute**: rules that send matching HTTP requests to Services.
- **parentRefs**: how a route attaches to a Gateway.
- **ReferenceGrant**: permission for cross-namespace references.
