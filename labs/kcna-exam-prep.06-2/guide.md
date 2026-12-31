# Lab: Route traffic with the Gateway API: a Gateway, an HTTPRoute and a weighted split

**Goal:** install a Gateway API implementation (Envoy Gateway), create a GatewayClass, a Gateway and an HTTPRoute that sends requests for a host name to `web`, then split traffic between two versions by weight.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`, with the `web` Deployment and Service. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in the `kcna-lab` folder after the lab "Reach an app through a Service and DNS": `kubectl get deploy web` shows `3/3` and `kubectl get svc web` exists. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lessons "Ingress and Ingress controllers, and the retirement of Ingress NGINX" and "Gateway API basics: GatewayClass, Gateway and HTTPRoute" first.

Ingress NGINX was retired in March 2026 and new routing features go into the Gateway API. The Gateway API is a set of CRDs; a controller you install does the routing. Many implement it; this lab uses Envoy Gateway.

## 1. Install Helm and Envoy Gateway

1. Install Helm v4.3.3 (skip this if `helm version` already works):

   ```bash
   curl -fsSL "https://get.helm.sh/helm-v4.3.3-linux-amd64.tar.gz" | tar -xz -C /tmp linux-amd64/helm
   sudo install -m 0755 /tmp/linux-amd64/helm /usr/local/bin/
   helm version --short
   ```

2. Install Envoy Gateway from its OCI registry, pinned to a version. The chart also installs the Gateway API CRDs:

   ```bash
   helm install eg oci://docker.io/envoyproxy/gateway-helm --version v1.10.1 -n envoy-gateway-system --create-namespace
   kubectl wait --timeout=5m -n envoy-gateway-system deployment/envoy-gateway --for=condition=Available
   kubectl api-resources --api-group=gateway.networking.k8s.io
   ```

   Helm prints `STATUS: deployed`, `kubectl wait` prints `condition met`, and the API now includes `gatewayclasses`, `gateways`, `httproutes`, `grpcroutes` and `referencegrants`.

## 2. GatewayClass, Gateway and HTTPRoute

3. Write the three objects. The GatewayClass names the controller (an infrastructure provider's job); the Gateway is one entry point with an HTTP listener (a cluster operator's job); the HTTPRoute maps a host and path to a Service (an app team's job):

   ```bash
   cat > gateway.yaml <<'YAML'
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
     name: kcna-gw
   spec:
     gatewayClassName: eg
     listeners:
       - name: http
         protocol: HTTP
         port: 80
         allowedRoutes:
           namespaces:
             from: Same
   ---
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: web
   spec:
     parentRefs:
       - name: kcna-gw
     hostnames:
       - web.kcna.test
     rules:
       - backendRefs:
           - name: web
             port: 80
   YAML
   kubectl apply -f gateway.yaml
   kubectl get gatewayclass,gateway,httproute
   ```

   The GatewayClass shows `ACCEPTED True`. The Gateway may show `PROGRAMMED False` with no address, because a kind cluster has no load balancer to give it an external IP; you reach it with a port-forward instead.
4. Envoy Gateway runs an Envoy proxy for your Gateway as a Deployment and Service in `envoy-gateway-system`. Find the Service and forward a local port to it, in the background:

   ```bash
   until kubectl get svc -n envoy-gateway-system -l gateway.envoyproxy.io/owning-gateway-name=kcna-gw -o name | grep -q .; do sleep 2; done
   ENVOY_SERVICE=$(kubectl get svc -n envoy-gateway-system --selector=gateway.envoyproxy.io/owning-gateway-namespace=kcna,gateway.envoyproxy.io/owning-gateway-name=kcna-gw -o jsonpath='{.items[0].metadata.name}')
   echo "$ENVOY_SERVICE"
   kubectl wait -n envoy-gateway-system --for=condition=Available deployment -l gateway.envoyproxy.io/owning-gateway-name=kcna-gw --timeout=3m
   kubectl -n envoy-gateway-system port-forward "service/$ENVOY_SERVICE" 8888:80 > /tmp/pf-gw.log 2>&1 &
   sleep 3
   curl -s -H 'Host: web.kcna.test' localhost:8888 | grep -o '<title>.*</title>'
   curl -s -o /dev/null -w '%{http_code}\n' -H 'Host: other.test' localhost:8888
   ```

   The first call prints `<title>Welcome to nginx!</title>`: Envoy matched the host name and sent the request to the `web` Service. The second prints `404`: no route matches that host.

## 3. Split traffic by weight

5. Run a second version, an echo server that answers `v2`, and its Service:

   ```bash
   kubectl create deployment web-v2 --image=hashicorp/http-echo -- /http-echo -text=v2 -listen=:5678
   kubectl expose deployment web-v2 --port=80 --target-port=5678
   kubectl rollout status deployment/web-v2
   ```

6. Change the route so 80% of requests go to `web` and 20% to `web-v2`, and count 50 answers:

   ```bash
   cat > route-split.yaml <<'YAML'
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: web
   spec:
     parentRefs:
       - name: kcna-gw
     hostnames:
       - web.kcna.test
     rules:
       - backendRefs:
           - name: web
             port: 80
             weight: 80
           - name: web-v2
             port: 80
             weight: 20
   YAML
   kubectl apply -f route-split.yaml
   sleep 3
   for i in $(seq 50); do curl -s -H 'Host: web.kcna.test' localhost:8888 | grep -o -E 'v2|Welcome to nginx' | head -1; done | sort | uniq -c
   ```

   You see about 40 `Welcome to nginx` and about 10 `v2`; the exact numbers vary each run. A weighted split like this is how canary releases work at the routing layer, without changing the Deployments. The Gateway API standardizes it, so the same YAML works with any conformant implementation.

## Check your work

- `kubectl get httproute web -o jsonpath='{.status.parents[0].conditions[*].type}'` includes `Accepted` and `ResolvedRefs`.
- A request with `Host: web.kcna.test` reaches nginx, and another host gets `404`.
- The 50-request count shows both versions in roughly an 80/20 ratio.

## Clean up

```bash
kill %1 2>/dev/null
kubectl delete -f gateway.yaml
kubectl delete deployment web-v2
kubectl delete service web-v2
helm uninstall eg -n envoy-gateway-system
kubectl delete namespace envoy-gateway-system
```

Helm leaves the Gateway API CRDs in place; that is harmless. Keep `web` and its Service, and keep Helm: later labs use it. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **`ENVOY_SERVICE` is empty.** The Gateway hasn't been processed yet. Wait 30 seconds and run `kubectl get svc -n envoy-gateway-system`; one Service name starts with `envoy-kcna-kcna-gw-`.
- **`curl` says connection refused.** The port-forward stopped or hadn't started. Read `/tmp/pf-gw.log`, then run the `port-forward` line again.
- **Every request returns `v2` or every one nginx.** Run the loop again; with 50 requests the split is approximate. If it never changes, check the route applied: `kubectl get httproute web -o yaml | grep weight`.
- **`kill %1` does nothing.** The port-forward was started in another terminal; stop it with `pkill -f "port-forward"`.
