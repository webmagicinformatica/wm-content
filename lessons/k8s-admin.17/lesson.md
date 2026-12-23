# Gateway API traffic management: matching, traffic splitting, redirects, TLS and ReferenceGrants

You are releasing version two of a shop. You want a tenth of the traffic on it first, testers sent there with a header, every plain HTTP request moved to HTTPS, and a certificate that lives in a different namespace. All of that is written in HTTPRoute rules and Gateway listeners. This page shows each piece.

## Matching requests

Each rule in an HTTPRoute has `matches` and `backendRefs`. A match can test:

- **path**: `Exact`, `PathPrefix` (the default) or `RegularExpression` (support depends on the implementation);
- **headers** and **queryParams**: exact values by default;
- **method**: such as `GET` or `POST`.

Conditions inside one match must all be true; separate matches in a list are alternatives. A rule with no `matches` gets every request (prefix `/`).

When several rules match, the most specific wins: an `Exact` path beats a prefix, a longer prefix beats a shorter one, then a method match, then more header matches, then more query matches.

## Splitting traffic by weight

`backendRefs` can list several Services with a `weight` each. Traffic is shared in proportion, so weights 90 and 10 send about one request in ten to the new version. Change the numbers to move more traffic, and set the old one to 0 when you are done.

## Worked example: a canary release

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
    sectionName: https
  hostnames:
  - store.example.com
  rules:
  - matches:
    - headers:
      - name: x-canary
        value: "true"
    backendRefs:
    - name: store-v2
      port: 80
  - backendRefs:
    - name: store-v1
      port: 80
      weight: 90
    - name: store-v2
      port: 80
      weight: 10
```

Requests with the header `x-canary: true` always reach `store-v2`, because that rule is more specific. Everything else is split 90 to 10.

## Testing it

Send requests to the Gateway's address with the right hostname. `--resolve` makes curl connect to that address while still using the hostname for TLS and the Host header:

```bash
for i in $(seq 1 20); do
  curl -s --resolve store.example.com:443:203.0.113.10 https://store.example.com/
done
```

Add `-k` only for a self-signed test certificate. Count how many replies come from each version; with 90 and 10 you should see mostly v1. Repeat with `-H "x-canary: true"` and every reply should come from v2.

## Filters

Filters change a request on its way through a rule:

| Filter | What it does |
|---|---|
| `RequestRedirect` | Answers with a redirect, for example to `https` with status 301 |
| `URLRewrite` | Changes the hostname or path before forwarding |
| `RequestHeaderModifier` | Adds, sets or removes request headers |
| `RequestMirror` | Sends a copy of each request to another Service and ignores its replies |

Mirroring is a safe way to try a new version with real requests, because users never see its answers.

A redirect from HTTP to HTTPS is its own route, attached to the HTTP listener:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: store-redirect
  namespace: store
spec:
  parentRefs:
  - name: shared-gw
    namespace: infra
    sectionName: http
  hostnames:
  - store.example.com
  rules:
  - filters:
    - type: RequestRedirect
      requestRedirect:
        scheme: https
        statusCode: 301
```

## TLS on a listener

The Gateway terminates TLS: it decrypts traffic and passes plain HTTP to the backends. Add an HTTPS listener with `tls.mode: Terminate` and a reference to a Secret of type `kubernetes.io/tls`:

```yaml
  - name: https
    protocol: HTTPS
    port: 443
    hostname: store.example.com
    tls:
      mode: Terminate
      certificateRefs:
      - kind: Secret
        name: store-tls
    allowedRoutes:
      namespaces:
        from: Selector
        selector:
          matchLabels:
            gateway-access: "true"
```

Like any listener, it accepts routes only from its own namespace unless `allowedRoutes` says otherwise; here it accepts the same labelled namespaces as the HTTP listener.

Create the Secret with `kubectl create secret tls store-tls --cert=tls.crt --key=tls.key -n infra`.

## ReferenceGrant: crossing namespaces safely

By default, a Gateway or route may only refer to objects in its own namespace. If the certificate lives in namespace `certs`, the owner of `certs` must allow it with a ReferenceGrant in `certs`:

```yaml
apiVersion: gateway.networking.k8s.io/v1beta1
kind: ReferenceGrant
metadata:
  name: allow-infra-gateways
  namespace: certs
spec:
  from:
  - group: gateway.networking.k8s.io
    kind: Gateway
    namespace: infra
  to:
  - group: ""
    kind: Secret
```

The same applies to a route sending traffic to a Service in another namespace (`from` kind `HTTPRoute`, `to` kind `Service`). Without the grant, the route shows `ResolvedRefs: False` with the reason `RefNotPermitted`, and the listener reports a similar condition for a certificate.

## Other route kinds

**GRPCRoute** is in the standard channel and matches gRPC services and methods. TCPRoute and UDPRoute are in the experimental channel, and other kinds such as TLSRoute have been moving to standard; check the Gateway API docs for their current status before you rely on them.

## Try it

1. On a cluster with the Gateway API and an implementation, deploy two versions of a small app as `store-v1` and `store-v2`.
2. Add the HTTPS listener, create the `store-tls` Secret (a self-signed certificate is fine), apply the canary route and send 20 requests with `curl -sk --resolve store.example.com:443:<gateway-address> https://store.example.com/`; count the replies from each version.
3. Send one more HTTPS request with `-H "x-canary: true"` and check it reaches v2.
4. Clean up: delete the routes, the Deployments and the Services you created.

## Exam tips

- Weights are relative, not percentages: 9 and 1 behave like 90 and 10.
- A redirect to HTTPS goes on a route attached to the HTTP listener with `sectionName`.
- A cross-namespace reference needs a ReferenceGrant in the namespace being referred to, not the one referring.
- Check the API group and version: ReferenceGrant is `v1beta1`; Gateway and HTTPRoute are `v1`.

## Key terms

- **Match**: the conditions that select requests for a rule.
- **Weight**: a backend's relative share of traffic.
- **Filter**: a change applied to a request, such as a redirect or rewrite.
- **TLS termination**: decrypting HTTPS at the Gateway.
- **ReferenceGrant**: permission for objects in one namespace to refer to objects in another.
