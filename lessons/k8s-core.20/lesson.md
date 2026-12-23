# Ingress and Ingress controllers, and the retirement of Ingress NGINX

You have a web front end, an API and an admin tool, each behind its own Service. Giving each one a LoadBalancer Service means three external addresses, three certificates to manage and, on a cloud, three load balancers to pay for. What you want is one entry point that sends `shop.example.com` to the front end, `shop.example.com/api` to the API and `admin.example.com` to the admin tool. For years, the standard answer has been **Ingress**.

An Ingress is the signpost at the building entrance; the **Ingress controller** is the doorman who actually walks visitors to the right office.

## The Ingress resource

Ingress (`networking.k8s.io/v1`) is a stable API object that describes **HTTP and HTTPS routing**: by **host name** and **path**, to Services, with **TLS** certificates taken from Secrets.

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
spec:
  ingressClassName: example-class
  tls:
  - hosts:
    - shop.example.com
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
              number: 80
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web
            port:
              number: 80
  - host: admin.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: admin
            port:
              number: 80
```

Requests for `shop.example.com/api/...` go to the `api` Service, everything else on that host goes to `web`, and `admin.example.com` goes to `admin`. HTTPS for `shop.example.com` uses the certificate and key in the Secret `shop-tls`, a Secret of type `kubernetes.io/tls`.

### pathType

| pathType | Matches |
|---|---|
| **Prefix** | The path and anything under it, by path segment: `/api` matches `/api` and `/api/tasks`, not `/apis` |
| **Exact** | Only that exact path |
| **ImplementationSpecific** | Whatever the controller decides; avoid it for portable manifests |

When several paths match, the longest match wins.

## Nothing happens without a controller

An Ingress is only a description. An **Ingress controller**, a proxy running in the cluster (usually behind a LoadBalancer or NodePort Service), watches Ingress objects and configures itself to route the traffic. Kubernetes doesn't ship one. If no controller handles your Ingress, it is accepted by the API server and then ignored: `kubectl get ingress` shows no address.

`ingressClassName` names an **IngressClass**, which says which controller should handle the Ingress. A cluster can run several controllers; `kubectl get ingressclass` lists them, and one can be marked as the default.

## The limits of Ingress

Ingress was designed early and kept small, and the gaps show:

- **One resource for every concern**: the platform team's settings (addresses, TLS) and each app team's routes live in the same object, which makes sharing a single entry point between teams awkward.
- **Features hidden in annotations**: rewrites, redirects, timeouts, header changes and traffic splitting aren't in the API, so each controller added its own annotations. A manifest written for one controller often doesn't work on another.
- **HTTP only**: no standard way to route TCP, UDP or gRPC.

## The retirement of Ingress NGINX

**Ingress NGINX**, the `kubernetes/ingress-nginx` controller maintained by the Kubernetes project, was very widely used. It was **retired in March 2026**: there are **no more releases and no more security fixes**. A cluster still running it has an internet-facing proxy that will not be patched.

Check whether you run it:

```bash
kubectl get pods -A -l app.kubernetes.io/name=ingress-nginx
```

If that lists Pods, plan a move. You have two paths:

1. **Move to Gateway API**, the successor to Ingress. The **Ingress2Gateway** tool converts many Ingress objects, including common annotations, into Gateway API resources as a starting point.
2. **Move to another maintained Ingress controller.** Several controllers, from other open source projects and from cloud providers, still implement Ingress.

Either way, **test before you switch**. Controllers differ in defaults and behaviour, such as how they treat trailing slashes, timeouts, body size limits and headers, and annotations don't carry over between them. Run the new controller beside the old one, compare responses, then move DNS.

Note what was retired: the **controller**, not the API. The **Ingress API itself is stable and stays**. It is frozen: it gets no new features, and new work goes into Gateway API.

## Try it

You need a cluster and kubectl. No Ingress controller is needed.

1. Check for Ingress NGINX: `kubectl get pods -A -l app.kubernetes.io/name=ingress-nginx`. On a new cluster, nothing is found.
2. List the IngressClasses: `kubectl get ingressclass`.
3. Save the example above as `ingress.yaml` and apply it. The API server accepts it, even though the Services and the Secret don't exist yet.
4. Run `kubectl get ingress shop`. With no controller for `example-class`, the ADDRESS column stays empty.
5. Run `kubectl describe ingress shop` and read the rules as the controller would.
6. Clean up: `kubectl delete ingress shop`.

## Common mistakes

- Creating an Ingress with no controller installed, then waiting for an address.
- Leaving out `ingressClassName` on a cluster with several controllers, or none marked default.
- Copying annotations from one controller's examples into another's cluster.
- Leaving a retired controller in place because "it still works": it gets no security fixes.

## Key terms

- **Ingress**: a stable API object for HTTP and HTTPS routing by host and path.
- **Ingress controller**: the proxy that reads Ingress objects and routes the traffic.
- **IngressClass**: names which controller handles an Ingress.
- **pathType**: how an Ingress path is matched: Prefix, Exact or ImplementationSpecific.
- **Gateway API**: the successor to Ingress for routing traffic into a cluster.
