# Lab: Route traffic with the Gateway API and lock it down with NetworkPolicies

**Goal**

Install the Gateway API and NGINX Gateway Fabric, one implementation of it. Send 80% of requests to version 1 of an app and 20% to version 2, with `/v2` always going to version 2. Compare this with an Ingress converted by ingress2gateway. Then close the app's namespace so only the gateway can reach it.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 40 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`, Calico is running, and Helm works on `cp1` (`helm version`).
- Everything runs on `cp1`: `multipass shell cp1`.
- Open the NGINX Gateway Fabric install page (docs.nginx.com, "NGINX Gateway Fabric", "Install with Helm"). Note the current release and the Gateway API version it supports.

## Install the Gateway API CRDs

1. Use the Gateway API version that your NGINX Gateway Fabric release supports. Its Helm install page gives the exact command; set `NGF_VERSION` to the release it shows (2.9.2 at the time of writing):

   ```bash
   NGF_VERSION=2.9.2
   kubectl kustomize "https://github.com/nginx/nginx-gateway-fabric/config/crd/gateway-api/standard?ref=v${NGF_VERSION}" | \
     kubectl apply -f -
   kubectl get crd | grep gateway.networking.k8s.io
   ```

   You see CRDs including `gatewayclasses`, `gateways`, `httproutes`, `grpcroutes` and `referencegrants`.

## Install NGINX Gateway Fabric

1. The chart is published as an OCI chart. Install the same release, asking for a NodePort data-plane Service instead of a LoadBalancer (your cluster has no cloud load balancer):

   ```bash
   helm install ngf oci://ghcr.io/nginx/charts/nginx-gateway-fabric --version "$NGF_VERSION" \
     --create-namespace -n nginx-gateway \
     --set nginx.service.type=NodePort
   ```

   Helm prints `STATUS: deployed`. The data-plane Service uses `externalTrafficPolicy: Local` by default, so its NodePort answers only on the node that runs the gateway's NGINX Pod. The test below uses that node.

2. Find the GatewayClass the controller created:

   ```bash
   kubectl get pods -n nginx-gateway
   kubectl get gatewayclass
   ```

   The controller Pod is `Running`, and one GatewayClass, `nginx`, shows ACCEPTED `True`. You'll use that name in the Gateway.

## Create the Gateway

```bash
cat <<'EOF' | kubectl apply -f -
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: web-gw
  namespace: nginx-gateway
spec:
  gatewayClassName: nginx
  listeners:
  - name: http
    protocol: HTTP
    port: 80
    hostname: app.example.test
    allowedRoutes:
      namespaces:
        from: All
EOF
kubectl get gateway web-gw -n nginx-gateway
```

After up to a minute PROGRAMMED shows `True`. NGINX Gateway Fabric starts an NGINX data-plane Pod and Service for each Gateway, in the Gateway's namespace:

```bash
kubectl get pods,svc -n nginx-gateway
```

A new `web-gw-nginx-...` Pod is `Running`, and a Service `web-gw-nginx` of TYPE `NodePort` shows `80:3xxxx/TCP`. The name is the Gateway's name plus the class name; if your release names it differently, use the NodePort Service you see here in the commands below.

## Deploy two versions of the app

1. Create the namespace, both Deployments and their Services. `http-echo` answers every request with its `-text`:

   ```bash
   kubectl create namespace shop
   for v in v1 v2; do
   cat <<EOF | kubectl apply -f -
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: echo-$v
     namespace: shop
   spec:
     replicas: 1
     selector:
       matchLabels: {app: echo, version: $v}
     template:
       metadata:
         labels: {app: echo, version: $v}
       spec:
         containers:
         - name: echo
           image: hashicorp/http-echo
           args: ["-text=$v", "-listen=:5678"]
           ports:
           - containerPort: 5678
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: echo-$v
     namespace: shop
   spec:
     selector: {app: echo, version: $v}
     ports:
     - port: 80
       targetPort: 5678
   EOF
   done
   kubectl get pods,svc -n shop
   ```

   Two Pods are `Running`, and Services `echo-v1` and `echo-v2` listen on port 80.

## Attach the HTTPRoute

1. Two rules: `/v2` always goes to v2, everything else is split 80 to 20. The longest matching prefix wins:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: echo
     namespace: shop
   spec:
     parentRefs:
     - name: web-gw
       namespace: nginx-gateway
     hostnames:
     - app.example.test
     rules:
     - matches:
       - path:
           type: PathPrefix
           value: /v2
       backendRefs:
       - name: echo-v2
         port: 80
     - matches:
       - path:
           type: PathPrefix
           value: /
       backendRefs:
       - name: echo-v1
         port: 80
         weight: 80
       - name: echo-v2
         port: 80
         weight: 20
   EOF
   kubectl get httproute echo -n shop -o jsonpath='{range .status.parents[*].conditions[*]}{.type}={.status}{"\n"}{end}'
   ```

   It prints `Accepted=True` and `ResolvedRefs=True`. `from: All` lets this route in `shop` attach to the Gateway.

2. Find the NodePort and test:

   ```bash
   GW_NODE=$(kubectl get pods -n nginx-gateway -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName --no-headers | grep web-gw-nginx | awk '{print $2}')
   NODE_IP=$(getent hosts $GW_NODE | awk '{print $1}')
   NODEPORT=$(kubectl get svc web-gw-nginx -n nginx-gateway -o jsonpath='{.spec.ports[?(@.port==80)].nodePort}')
   echo $GW_NODE $NODE_IP $NODEPORT
   for i in $(seq 20); do curl -s -H 'Host: app.example.test' http://$NODE_IP:$NODEPORT/; done | sort | uniq -c
   for i in $(seq 5); do curl -s -H 'Host: app.example.test' http://$NODE_IP:$NODEPORT/v2; done
   ```

   The first loop shows about 16 `v1` and 4 `v2`; the split is random, so a few either way is fine. The second prints `v2` five times. If `GW_NODE` comes out empty, run `kubectl get pods -n nginx-gateway -o wide`, find the `web-gw-nginx` Pod's NODE column, and set `NODE_IP` from that node's name.

## Compare with an Ingress

1. Install ingress2gateway. On its releases page (github.com/kubernetes-sigs/ingress2gateway), note the latest version and the Linux archive name for your machine (x86_64, or arm64 on an Apple silicon Mac):

   ```bash
   I2G_VERSION=v0.4.0   # example: use the latest release
   I2G_FILE=ingress2gateway_Linux_x86_64.tar.gz
   curl -LO "https://github.com/kubernetes-sigs/ingress2gateway/releases/download/${I2G_VERSION}/${I2G_FILE}"
   tar xzf "$I2G_FILE" ingress2gateway
   sudo install -m 755 ingress2gateway /usr/local/bin/
   ingress2gateway --help
   ```

   It lists `print` among its commands.

2. Write an Ingress for the same app. You won't apply it; there is no Ingress controller:

   ```bash
   cat > ingress.yaml <<'EOF'
   apiVersion: networking.k8s.io/v1
   kind: Ingress
   metadata:
     name: echo
     namespace: shop
   spec:
     ingressClassName: nginx
     rules:
     - host: app.example.test
       http:
         paths:
         - path: /v2
           pathType: Prefix
           backend:
             service: {name: echo-v2, port: {number: 80}}
         - path: /
           pathType: Prefix
           backend:
             service: {name: echo-v1, port: {number: 80}}
   EOF
   ingress2gateway print --providers ingress-nginx --input-file ingress.yaml --namespace shop
   ```

   `--namespace shop` is needed: without it the tool only looks at `default` and prints `No resources found`. It prints a Gateway with an HTTP listener for `app.example.test` and an HTTPRoute with the same two paths. If your version rejects the flags, run `ingress2gateway print --help`. There are no weights: a plain Ingress can't split traffic, while the Gateway API has it built in.

## Lock down the shop namespace

1. Start a test Pod in `default` and reach the app directly:

   ```bash
   kubectl run tester --image=curlimages/curl --restart=Never --command -- sleep 3600
   kubectl wait --for=condition=Ready pod/tester --timeout=120s
   kubectl exec tester -- curl -s --max-time 5 http://echo-v1.shop
   ```

   It prints `v1`: by default every Pod can reach every other Pod.

2. Deny all ingress in `shop`, then allow only the gateway's namespace on the app port:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: default-deny-ingress
     namespace: shop
   spec:
     podSelector: {}
     policyTypes:
     - Ingress
   ---
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: allow-from-gateway
     namespace: shop
   spec:
     podSelector:
       matchLabels:
         app: echo
     policyTypes:
     - Ingress
     ingress:
     - from:
       - namespaceSelector:
           matchLabels:
             kubernetes.io/metadata.name: nginx-gateway
       ports:
       - protocol: TCP
         port: 5678
   EOF
   kubectl get networkpolicy -n shop
   ```

   Both policies are listed. The port is the container port, 5678, because NGINX sends traffic straight to Pod IPs.

3. Test both paths:

   ```bash
   kubectl exec tester -- curl -s --max-time 5 http://echo-v1.shop
   curl -s -H 'Host: app.example.test' http://$NODE_IP:$NODEPORT/v2
   ```

   The first ends after five seconds with `command terminated with exit code 28`, a timeout. The second still prints `v2`.

**Check your work**

- `curl -H 'Host: app.example.test' http://$NODE_IP:$NODEPORT/` returns `v1` about four times in five, and `/v2` always returns `v2`.
- `kubectl get gateway web-gw -n nginx-gateway` shows PROGRAMMED `True`.
- The `tester` Pod's direct request times out while the gateway still works.

**Clean up**

```bash
kubectl delete namespace shop
kubectl delete gateway web-gw -n nginx-gateway
kubectl delete pod tester
rm -f ingress.yaml
```

The Gateway's NGINX Pod and Service disappear with it. Keep the CRDs and controller to practise more. Otherwise remove them:

```bash
helm uninstall ngf -n nginx-gateway
kubectl delete namespace nginx-gateway
kubectl kustomize "https://github.com/nginx/nginx-gateway-fabric/config/crd/gateway-api/standard?ref=v${NGF_VERSION}" | \
  kubectl delete -f -
```
