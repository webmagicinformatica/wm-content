# Lab: Route traffic with Gateway API

**Goal:** install a Gateway API implementation (Envoy Gateway), expose the app through a Gateway with an HTTPRoute that routes by path, send 10% of API traffic to a canary version with weighted backends, and see how a Gateway controls which namespaces may attach routes.

**Where and cost:** your `k8s-lab` Codespace and kind cluster. Envoy Gateway is installed from its public Helm chart. No cost beyond Codespace time. About 30 minutes.

## Before you start

Continue from the previous lab: `web`, `api` (v2, three replicas) and Redis run in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

Ingress NGINX was retired in March 2026, and new routing features go into Gateway API, so this lab uses Gateway API. Many controllers implement it; this lab uses Envoy Gateway.

## 1. Install Envoy Gateway

1. Install Envoy Gateway with Helm from its OCI registry, pinned to a version. The chart also installs the Gateway API CRDs:

   ```bash
   helm install eg oci://docker.io/envoyproxy/gateway-helm --version v1.10.1 -n envoy-gateway-system --create-namespace
   kubectl wait --timeout=5m -n envoy-gateway-system deployment/envoy-gateway --for=condition=Available
   ```

   Helm prints `STATUS: deployed`, and `kubectl wait` prints `condition met`.

2. Look at what you now have:

   ```bash
   kubectl get crds | grep gateway.networking.k8s.io
   kubectl api-resources --api-group=gateway.networking.k8s.io
   ```

   You see the Gateway API kinds, including `gatewayclasses`, `gateways`, `httproutes`, `grpcroutes` and `referencegrants`. They are CRDs: new kinds added to the API.

## 2. A GatewayClass, a Gateway and an HTTPRoute

3. Create `k8s/gateway/gateway.yaml`. The GatewayClass says which controller handles Gateways of this class (normally created once by the platform team); the Gateway is one entry point with an HTTP listener on port 80 that accepts routes only from its own namespace:

   ```yaml
   apiVersion: gateway.networking.k8s.io/v1
   kind: GatewayClass
   metadata:
     name: eg
   spec:
     controllerName: gateway.envoyproxy.io/gatewayclass-controller
   ---
   apiVersion: gateway.networking.k8s.io/v1
   kind: Gateway
   metadata:
     name: tasklist
   spec:
     gatewayClassName: eg
     listeners:
     - name: http
       protocol: HTTP
       port: 80
       allowedRoutes:
         namespaces:
           from: Same
   ```

4. Create `k8s/gateway/routes.yaml` without the canary for now: `/api` goes to the `api` Service and everything else to `web`:

   ```yaml
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: tasklist
   spec:
     parentRefs:
     - name: tasklist
     rules:
     - matches:
       - path:
           type: PathPrefix
           value: /api
       backendRefs:
       - name: api
         port: 8080
     - matches:
       - path:
           type: PathPrefix
           value: /
       backendRefs:
       - name: web
         port: 80
   ```

5. Apply both and check their status:

   ```bash
   kubectl apply -f k8s/gateway/
   kubectl get gatewayclass,gateway,httproute
   kubectl get httproute tasklist -o jsonpath='{range .status.parents[0].conditions[*]}{.type}={.status} {.reason}{"\n"}{end}'
   ```

   The GatewayClass shows `ACCEPTED True`. The route's conditions are `Accepted=True` and `ResolvedRefs=True`: the Gateway took the route and both Services exist. The Gateway's `PROGRAMMED` column may stay `False` with no address, because a kind cluster has no load balancer to give it an external IP; that's expected here, and you reach it with a port-forward instead.

6. Envoy Gateway runs the proxy for your Gateway as a Deployment and Service in `envoy-gateway-system`. Find the Service and forward a local port to it. Run the port-forward in the background:

   ```bash
   ENVOY_SERVICE=$(kubectl get svc -n envoy-gateway-system --selector=gateway.envoyproxy.io/owning-gateway-namespace=tasklist,gateway.envoyproxy.io/owning-gateway-name=tasklist -o jsonpath='{.items[0].metadata.name}')
   echo $ENVOY_SERVICE
   kubectl -n envoy-gateway-system port-forward service/$ENVOY_SERVICE 8888:80 >/dev/null &
   sleep 2
   curl -s localhost:8888/api/info; echo
   curl -s localhost:8888/ | head -5
   ```

   `/api/info` answers from an API Pod (`"version":"v2"`) and `/` returns the Tasklist page from `web`: one entry point, routed by path.

## 3. A 10% canary with weighted backends

7. Build version 3 and run it as a separate canary Deployment and Service, `api-canary`, next to the stable one. Its Pods have their own `name` label, so the `api` Service doesn't pick them up:

   ```bash
   ./scripts/build.sh v3
   kubectl create deployment api-canary --image=tasklist-api:v3 --replicas=1 --port=8080 --dry-run=client -o yaml \
     | sed 's/app: api-canary/app.kubernetes.io\/name: api-canary/' > k8s/gateway/api-canary.yaml
   kubectl apply -f k8s/gateway/api-canary.yaml
   kubectl set env deployment/api-canary REDIS_HOST=redis
   kubectl expose deployment api-canary --port=8080
   kubectl rollout status deployment/api-canary
   ```

   The canary uses the same Redis, so it sees the same tasks.

8. In `k8s/gateway/routes.yaml`, replace the `/api` rule's `backendRefs` with two weighted backends:

   ```yaml
       backendRefs:
       - name: api
         port: 8080
         weight: 90
       - name: api-canary
         port: 8080
         weight: 10
   ```

   ```bash
   kubectl apply -f k8s/gateway/routes.yaml
   for i in $(seq 1 200); do curl -s localhost:8888/api/info | grep -o '"version":"v[0-9]"'; done | sort | uniq -c
   ```

   About 180 answers say `v2` and about 20 say `v3`. The split is per request and statistical, so the exact numbers vary a little. With Ingress, a split like this needed controller-specific annotations; in Gateway API it is part of the standard `HTTPRoute`.

## 4. Which namespaces may attach routes

9. Try to attach a route from another namespace:

   ```bash
   kubectl create namespace other
   cat <<'EOF' | kubectl apply -f -
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: hello
     namespace: other
   spec:
     parentRefs:
     - name: tasklist
       namespace: tasklist
     rules:
     - matches:
       - path:
           type: PathPrefix
           value: /hello
       backendRefs:
       - name: hello
         port: 80
   EOF
   kubectl get httproute hello -n other -o jsonpath='{range .status.parents[0].conditions[*]}{.type}={.status} {.reason}{"\n"}{end}'
   ```

   The route shows `Accepted=False` with the reason `NotAllowedByListeners`: the listener's `allowedRoutes` says `from: Same`, so only routes in `tasklist` may attach. (`ResolvedRefs` is also `False`: there is no `hello` Service.) This is how a platform team keeps one team's routes off another team's Gateway.

10. Allow it temporarily: change `from: Same` to `from: All` in `k8s/gateway/gateway.yaml`, apply, and check the route again:

    ```bash
    kubectl apply -f k8s/gateway/gateway.yaml
    sleep 3
    kubectl get httproute hello -n other -o jsonpath='{range .status.parents[0].conditions[*]}{.type}={.status} {.reason}{"\n"}{end}'
    ```

    `Accepted` becomes `True`. Set it back to `from: Same`, apply again, and delete the test namespace:

    ```bash
    kubectl apply -f k8s/gateway/gateway.yaml
    kubectl delete namespace other --interactive=false
    git add k8s && git commit -m "Gateway API routing and canary" && git push
    ```

## Check your work

- Through the port-forward, `localhost:8888/api/...` reaches the API and `localhost:8888/` reaches the web page.
- About 1 in 10 API requests is answered by `v3`.
- The `tasklist` HTTPRoute shows `Accepted=True` and `ResolvedRefs=True`, and a route from another namespace was refused until `allowedRoutes` allowed it.

## Clean up

Remove the canary and send all API traffic to the stable version, but keep Envoy Gateway, the Gateway and the route for later labs. In `k8s/gateway/routes.yaml`, put the `/api` rule back to the single `api` backend from step 4, then:

```bash
kubectl apply -f k8s/gateway/routes.yaml
kubectl delete -f k8s/gateway/api-canary.yaml --interactive=false
kubectl delete service api-canary --interactive=false
git rm -q k8s/gateway/api-canary.yaml
git add k8s && git commit -m "Remove the canary" && git push
kill %1
```

`kill %1` stops the background port-forward (or close the terminal). Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or recreate it from `kind/cluster.yaml`.
