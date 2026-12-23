# Moving from Ingress to the Gateway API: ingress2gateway and running both side by side

Your cluster serves `shop.example.com` through an Ingress and the community Ingress NGINX controller. That controller was retired in March 2026: no more releases and no more security fixes. Your Ingress objects still work today, but the software behind them is frozen. This page shows how to plan the move to the Gateway API without an outage.

## What changes and what stays

- **The Ingress API stays.** Ingress and IngressClass (`networking.k8s.io/v1`) are still part of Kubernetes, and other controllers still implement them.
- **Ingress NGINX is retired.** Clusters that use it should move to another controller or, as the project recommends for new work, to the Gateway API.
- **The Gateway API** (GatewayClass, Gateway, HTTPRoute) splits what one Ingress did into separate resources with separate owners, and covers redirects, rewrites, header matching and traffic splitting without controller-specific annotations.

## Before you start: take stock

List what you have, so nothing is forgotten:

```bash
kubectl get ingressclass
kubectl get ingress -A
kubectl get ingress -A -o yaml | grep 'nginx.ingress.kubernetes.io'
```

The last command shows every controller annotation in use. Each one is a feature you must map to a filter, find in your implementation's own policies, or decide to drop. Write the list down before converting anything; it becomes your test plan.

## Mapping the fields

| Ingress | Gateway API |
|---|---|
| IngressClass | GatewayClass |
| The controller's address and ports | A Gateway and its listeners |
| `rules[].host` | HTTPRoute `hostnames` (and the listener's `hostname`) |
| `paths[]` with `pathType: Prefix` or `Exact` | `matches` with `PathPrefix` or `Exact` |
| `backend.service.name` and `port` | `backendRefs` with `name` and `port` |
| `tls[].secretName` | A HTTPS listener's `certificateRefs` |
| `defaultBackend` | A rule with no `matches` |

Annotations are the hard part. Ingress controllers used annotations for features the Ingress API lacked. Common ones map to HTTPRoute filters: a rewrite annotation becomes `URLRewrite`, and an SSL redirect becomes `RequestRedirect`. Others, such as rate limits or authentication, have no core equivalent; your Gateway implementation may offer its own policy resource for them, so check its documentation.

## Converting with ingress2gateway

`ingress2gateway` is a tool from the Kubernetes SIGs (special interest groups) that reads Ingress resources and prints the matching Gateway API resources. Install it from its GitHub releases, then:

```bash
# from the cluster in your current kubeconfig, all namespaces
ingress2gateway print --providers=ingress-nginx -A > gateway-resources.yaml

# or from a file
ingress2gateway print --providers=ingress-nginx --input-file shop-ingress.yaml
```

`--providers` tells it which controller's annotations to understand. The output is YAML on standard output: it changes nothing in the cluster. Read it before applying. Set `gatewayClassName` to your implementation's class, and look for warnings about annotations it could not convert.

## Worked example: one Ingress

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
spec:
  ingressClassName: nginx
  tls:
  - hosts: [shop.example.com]
    secretName: shop-tls
  rules:
  - host: shop.example.com
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: api
            port:
              number: 8080
```

becomes a Gateway with an HTTPS listener using `shop-tls`, and this route:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: shop
spec:
  parentRefs:
  - name: shop-gw
  hostnames:
  - shop.example.com
  rules:
  - matches:
    - path:
        type: PathPrefix
        value: /api
    backendRefs:
    - name: api
      port: 8080
```

## Running both side by side

Don't switch in place. Run old and new together:

1. Install a Gateway API implementation and apply the converted resources. The new Gateway gets **its own address**.
2. Test the new address directly while real users still use the old one.
3. Lower the DNS record's TTL a day ahead, so the switch spreads quickly.
4. Point the DNS record at the new address.
5. Watch the old controller's logs until requests stop arriving, then delete the Ingress objects and the old controller.

If something goes wrong, point DNS back: the old path is still there.

## Checking each step

Send the same request to both addresses with a Host header and compare:

```bash
curl -sk --resolve shop.example.com:443:203.0.113.10 https://shop.example.com/api/health   # old controller
curl -sk --resolve shop.example.com:443:203.0.113.20 https://shop.example.com/api/health   # new Gateway
```

Then read the route's status: `Accepted` and `ResolvedRefs` should both be `True`.

```bash
kubectl describe httproute shop
```

## Try it

1. Write the Ingress above to `shop-ingress.yaml`.
2. Run `ingress2gateway print --providers=ingress-nginx --input-file shop-ingress.yaml` and compare the output with the mapping table.
3. Find where the host, the path and the TLS Secret ended up.
4. Clean up: delete `shop-ingress.yaml`. Nothing was created in the cluster.

## Exam tips

- Know the mapping: host to `hostnames`, `Prefix` to `PathPrefix`, `secretName` to `certificateRefs` on a listener.
- `ingress2gateway print` only prints; you still apply and check the result.
- After any change, read route status rather than assuming it worked.
- The Ingress API is still valid; what was retired is one controller.

## Key terms

- **Ingress NGINX**: the community Ingress controller, retired in March 2026.
- **ingress2gateway**: a SIG tool that converts Ingress resources to Gateway API resources.
- **Cutover**: moving real traffic from the old path to the new one, usually by changing DNS.
- **Filter**: an HTTPRoute feature that changes a request, such as `URLRewrite` or `RequestRedirect`.
- **TTL**: how long resolvers may cache a DNS answer.
