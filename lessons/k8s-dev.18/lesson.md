# Ingress rules in depth: hosts, paths, pathType, ingressClassName and default backends

A shop runs three Services: the website, an API and the documentation. All three must be reachable through one public address: `shop.example.com/` for the website, `shop.example.com/api` for the API, and `docs.example.com` for the docs. An **Ingress** describes exactly this kind of routing for HTTP and HTTPS. The rules are short, but a few details decide whether a request lands where you expect.

## An Ingress needs a controller

An Ingress object is only a set of rules. An **Ingress controller** running in the cluster reads them and does the routing. Without one, nothing happens: the Ingress is accepted, and nothing routes it. Its ADDRESS usually stays empty too, though a controller exposed only as a NodePort, as on kind, may also leave it empty. A cluster can run several controllers; each one has an **IngressClass**, and the Ingress chooses one with `spec.ingressClassName`.

```bash
kubectl get ingressclass          # NAME, CONTROLLER; one may be marked as the default
```

An Ingress with no `ingressClassName` goes to the default class, if one is marked with the annotation `ingressclass.kubernetes.io/is-default-class: "true"`.

The community **Ingress NGINX** controller was retired in March 2026: it gets no more releases or security fixes. The Ingress API itself stays, and other controllers (for example Traefik, HAProxy Ingress, Contour or a cloud provider's load balancer controller) implement it. The **Gateway API**, with its HTTPRoute, is the successor for new designs.

## Rules: hosts and paths

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
spec:
  ingressClassName: traefik
  defaultBackend:
    service:
      name: fallback
      port:
        number: 80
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
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web
            port:
              number: 80
  - host: docs.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: docs
            port:
              number: 80
```

- `host` matches the request's Host header. A rule with no `host` applies to every host. `*.example.com` matches one level, such as `docs.example.com`, but not `example.com` or `a.b.example.com`.
- Each `path` has a backend: a Service name and a port (`number`, or `name` for a named Service port).
- `defaultBackend` handles requests that match no rule.

## pathType decides how paths match

| pathType | Matches |
|---|---|
| `Exact` | Only that exact path: `/api` matches `/api`, not `/api/` or `/api/users` |
| `Prefix` | Path elements separated by `/`: `/api` matches `/api`, `/api/` and `/api/users`, but **not** `/apiary` |
| `ImplementationSpecific` | Whatever the controller decides; avoid it unless the controller's docs require it |

When several paths match, the **longest** one wins, and `Exact` wins over `Prefix` for the same path. That is why `/api` above takes `/api/users` and `/` takes everything else.

## Why an Ingress and not a LoadBalancer per Service

A Service of type LoadBalancer gives one Service its own external address, and on a cloud provider each one usually means a separate load balancer to pay for and manage. An Ingress puts many Services behind one entry point and adds what a plain Service can't do: routing by host name and URL path, and HTTPS termination with a certificate. A Service of type LoadBalancer is still the right choice for non-HTTP traffic, such as a database or a game server on a raw TCP or UDP port, because an Ingress only handles HTTP and HTTPS.

## Annotations belong to the controller

Many controllers read extra settings from annotations on the Ingress, such as rewrites, timeouts or redirects. Those annotations are specific to one controller: an annotation written for one controller is ignored by another. When you move to a different controller, check each annotation against the new controller's documentation, or move the setting into the Gateway API, where much of it is part of the standard.

## Creating it fast

```bash
kubectl create ingress shop --class=traefik \
  --rule="shop.example.com/api*=api:8080" \
  --rule="shop.example.com/*=web:80" \
  --rule="docs.example.com/*=docs:80" \
  --default-backend=fallback:80 --dry-run=client -o yaml > shop.yaml
```

A path ending in `*` becomes `pathType: Prefix`; without `*` it is `Exact`. Add `,tls=shop-tls` to a rule to add a TLS section that uses the Secret `shop-tls`.

## TLS

A `tls` section lists hosts and a Secret of type `kubernetes.io/tls` that holds the certificate and key:

```yaml
  tls:
  - hosts: [shop.example.com]
    secretName: shop-tls
```

The controller then serves HTTPS for that host with that certificate. Create the Secret with `kubectl create secret tls shop-tls --cert=tls.crt --key=tls.key`.

## Testing and troubleshooting

```bash
kubectl get ingress shop                        # CLASS, HOSTS, ADDRESS
kubectl describe ingress shop                   # rules, backends and their endpoints
curl -H "Host: shop.example.com" http://<address>/api
curl --resolve shop.example.com:80:<address> http://shop.example.com/api
```

- **Nothing answers and ADDRESS is empty**: often no controller has taken the Ingress. Check `ingressClassName` against `kubectl get ingressclass`, the controller's logs and a `curl` test, since a NodePort controller may never fill in ADDRESS.
- **404 from the controller**: no rule matched. Check the Host header, the path and the `pathType`.
- **503 or bad gateway**: the rule matched, but the backend Service has no ready endpoints or the port is wrong. `kubectl describe ingress` shows the endpoints behind each backend.

## Try it

1. Deploy `web`, `api`, `docs` and `fallback` with `kubectl create deployment <name> --image=nginx:1.27` and `kubectl expose deployment <name> --port=80`, adjusting the ports in the rules above to 80.
2. Generate the Ingress with the `kubectl create ingress` command above, using the IngressClass your cluster has, and apply it.
3. Test each route with `curl -H "Host: ..."` against the controller's address.
4. Request `shop.example.com/apiary` and see which backend answers.
5. Clean up: `kubectl delete ingress shop` and the three Deployments and Services.

## Exam tips

- Set `ingressClassName` to the class the task names, or check `kubectl get ingressclass`.
- `kubectl create ingress` rules: `host/path=service:port`; a trailing `*` means Prefix.
- `pathType` is required in `networking.k8s.io/v1`; Prefix matches whole path elements only.
- Use `kubectl describe ingress` to check backends, and `curl -H "Host: ..."` to test.

## Key terms

- **Ingress controller**: the component that implements Ingress rules.
- **IngressClass**: names a controller; the Ingress picks it with `ingressClassName`.
- **pathType**: Exact, Prefix or ImplementationSpecific path matching.
- **Default backend**: where requests that match no rule go.
