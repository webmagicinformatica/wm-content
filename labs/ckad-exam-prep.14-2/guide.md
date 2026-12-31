# Lab: Route traffic with the Gateway API: a Gateway, HTTPRoutes, a header-based canary and a weighted split

**Goal:** expose apps with the Gateway API instead of Ingress: turn on Traefik's Gateway provider, create a GatewayClass and a Gateway, route a host and a path with an HTTPRoute, send testers to a canary with a header match, split traffic 80/20 by weight, and add a request header with a filter.

**Where and cost:** your own computer, on the kind cluster from lab 01-1, with the Traefik controller from lab 14-1. Free. About 25 minutes; the Gateway API definitions are downloaded from GitHub.

**Before you start:** do the lab "Route two hosts and three paths with Ingress" first: Traefik runs in the `traefik` namespace and answers on `http://localhost/` (or the port you mapped). Then:

```bash
cd ~/ckad/lab14
k create namespace gw-lab
k config set-context --current --namespace=gw-lab
```

## Step 1: Install the Gateway API and turn on Traefik's provider

1. The Gateway API resources are CRDs, not built into Kubernetes. Install the standard channel at the version Traefik supports:

   ```bash
   k apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.0/standard-install.yaml
   k api-resources --api-group=gateway.networking.k8s.io
   ```

   You see ten resources, including `gatewayclasses`, `gateways`, `httproutes`, `grpcroutes`, `referencegrants`, `listenersets` and `backendtlspolicies`.
2. Turn on the Gateway provider in Traefik, keeping your values from lab 14-1. You'll create the GatewayClass and Gateway yourself, so switch off the chart's default ones:

   ```bash
   helm repo update
   helm upgrade traefik traefik/traefik --version 43.4.0 -n traefik -f traefik-values.yaml \
     --set providers.kubernetesGateway.enabled=true \
     --set gateway.enabled=false --set gatewayClass.enabled=false
   k -n traefik rollout status deployment/traefik
   ```

## Step 2: A GatewayClass and a Gateway

3. The **GatewayClass** names the controller (usually created by the platform team); the **Gateway** is a listener on that controller. Save `gateway.yaml`:

   ```yaml
   apiVersion: gateway.networking.k8s.io/v1
   kind: GatewayClass
   metadata:
     name: traefik
   spec:
     controllerName: traefik.io/gateway-controller
   ---
   apiVersion: gateway.networking.k8s.io/v1
   kind: Gateway
   metadata:
     name: web-gw
     namespace: gw-lab
   spec:
     gatewayClassName: traefik
     listeners:
     - name: http
       protocol: HTTP
       port: 8000
       allowedRoutes:
         namespaces:
           from: Same
   ```

   The listener port is `8000` because Traefik requires a Gateway listener to match one of its entry points, and its `web` entry point listens on 8000 inside the Pod (the Service and your kind port mapping bring port 80 to it). `from: Same` lets only routes in `gw-lab` attach.
4. Apply and check both are accepted:

   ```bash
   k apply -f gateway.yaml
   k get gatewayclass traefik
   k get gateway web-gw
   ```

   After a few seconds the GatewayClass shows ACCEPTED `True` (it may show `Unknown` first, while the controller picks it up), and the Gateway PROGRAMMED `True`. ADDRESS stays empty with a NodePort Service; that's fine.

## Step 3: Apps and a first HTTPRoute

5. Create three small apps, each answering with its name:

   ```bash
   for app in shop shop-canary docs; do
     k create deployment $app --image=busybox:1.37 -- sh -c "mkdir -p /www && echo $app > /www/index.html && httpd -f -p 8080 -h /www"
     k expose deployment $app --port=80 --target-port=8080
   done
   k rollout status deployment shop-canary
   ```

6. Save `routes.yaml`: one HTTPRoute for the host `shop.local`, and one for `docs.local` on the path prefix `/guide`:

   ```yaml
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: shop
   spec:
     parentRefs:
     - name: web-gw
     hostnames: ["shop.local"]
     rules:
     - backendRefs:
       - name: shop
         port: 80
   ---
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: docs
   spec:
     parentRefs:
     - name: web-gw
     hostnames: ["docs.local"]
     rules:
     - matches:
       - path:
           type: PathPrefix
           value: /guide
       filters:
       - type: URLRewrite
         urlRewrite:
           path:
             type: ReplacePrefixMatch
             replacePrefixMatch: /
       backendRefs:
       - name: docs
         port: 80
   ```

   Then apply and test:

   ```bash
   k apply -f routes.yaml
   k get httproute
   sleep 3
   curl -H "Host: shop.local" http://localhost/
   curl -H "Host: docs.local" http://localhost/guide
   curl -si -H "Host: docs.local" http://localhost/other | head -1
   ```

   `shop`, then `docs`, then `HTTP/1.1 404 Not Found`. The `URLRewrite` filter turns `/guide` into `/` before the request reaches the app. Compared with Ingress, routing rules live in routes that app teams own, while the Gateway (the listener) can belong to someone else.

## Step 4: A canary for testers, then a weighted split

7. Send requests with the header `x-canary: yes` to the canary, and everything else to `shop`. Replace the `shop` route:

   ```bash
   cat > shop-canary.yaml <<'EOF'
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: shop
   spec:
     parentRefs:
     - name: web-gw
     hostnames: ["shop.local"]
     rules:
     - matches:
       - headers:
         - name: x-canary
           value: "yes"
       backendRefs:
       - name: shop-canary
         port: 80
     - backendRefs:
       - name: shop
         port: 80
   EOF
   k apply -f shop-canary.yaml
   sleep 3
   curl -H "Host: shop.local" http://localhost/
   curl -H "Host: shop.local" -H "x-canary: yes" http://localhost/
   ```

   `shop`, then `shop-canary`. The most specific match wins, so the header rule takes the tagged requests.
8. Now open the canary to real users: 80% to `shop`, 20% to `shop-canary`, with a header that tells the app the request was split:

   ```bash
   cat > shop-split.yaml <<'EOF'
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: shop
   spec:
     parentRefs:
     - name: web-gw
     hostnames: ["shop.local"]
     rules:
     - filters:
       - type: RequestHeaderModifier
         requestHeaderModifier:
           add:
           - name: x-release
             value: split-80-20
       backendRefs:
       - name: shop
         port: 80
         weight: 80
       - name: shop-canary
         port: 80
         weight: 20
   EOF
   k apply -f shop-split.yaml
   sleep 3
   for i in $(seq 1 50); do curl -s -H "Host: shop.local" http://localhost/; done | sort | uniq -c
   ```

   About 40 `shop` and 10 `shop-canary`: Traefik rotates between backends by weight, so over 50 requests the split is close to exact. Changing the weights moves traffic gradually without touching replica counts, unlike the replica-ratio canary in lab 06-1.
9. Read the route's status, the first place to look when a route doesn't work:

   ```bash
   k describe httproute shop | sed -n '/Status:/,$p'
   ```

   Under **Parents**, the conditions `Accepted` and `ResolvedRefs` are `True`. A wrong Service name would show `ResolvedRefs` `False` with the reason `BackendNotFound`.

## Check your work

- `k get gateway web-gw` shows PROGRAMMED `True`.
- `curl -H "Host: docs.local" http://localhost/guide` prints `docs`.
- The 50-request loop shows both `shop` and `shop-canary`, roughly 4 to 1.

## Clean up

```bash
k delete namespace gw-lab
k delete gatewayclass traefik
k config set-context --current --namespace=default
```

Keep the Gateway API CRDs and Traefik's provider: they do no harm, and the mock exam doesn't need them removed. They go when you delete the cluster with `kind delete cluster --name ckad`.

## Troubleshooting

- **The Gateway stays PROGRAMMED `False` or `Unknown`.** Read `k describe gateway web-gw` and `k -n traefik logs deploy/traefik | grep -i gateway`. A listener port other than 8000 is refused, and the provider must be on (step 2).
- **`helm upgrade` fails because `traefik-values.yaml` is missing.** Run it from `~/ckad/lab14`, or create the file again as in lab 14-1.
- **`curl` returns `404` for every host.** Check `k get httproute` lists the routes and `k describe httproute` shows `Accepted` `True`; check the `Host` header matches `hostnames` exactly.
- **You mapped Traefik to port 8000 in lab 01-1 (rootless Podman).** Use `http://localhost:8000/` in every `curl`.
- **You reach Traefik with `port-forward`.** The upgrade in step 2 restarts the Traefik Pod and ends it. Start it again, then use `http://localhost:8000/`.
