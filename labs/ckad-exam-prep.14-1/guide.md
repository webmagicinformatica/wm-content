# Lab: Route two hosts and three paths with Ingress

**Goal:** install a maintained Ingress controller in your kind cluster, then write one Ingress that routes two host names and three paths to three apps, add a default backend and HTTPS with a self-signed certificate, test every route with curl, and fix a broken Ingress.

**Where and cost:** your own computer, on the kind cluster from lab 01-1, with Helm. Free. About 20 minutes; the controller's chart and image are downloaded from the internet.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. That cluster maps ports 80 and 443 on your computer to NodePorts 30080 and 30443, which this lab uses. If you chose 8000 and 8443 instead, use `http://localhost:8000` and port 8443 wherever you see port 80 and 443 below.

The community Ingress NGINX controller was retired in March 2026, so this lab uses Traefik, a maintained controller that supports the Ingress API. The Ingress objects you write work with any conforming controller.

```bash
mkdir -p ~/ckad/lab14 && cd ~/ckad/lab14
```

## Step 1: Install Traefik on the mapped NodePorts

```bash
cat > traefik-values.yaml <<'EOF'
service:
  spec:
    type: NodePort
ports:
  web:
    nodePort: 30080
  websecure:
    nodePort: 30443
EOF
helm repo add traefik https://traefik.github.io/charts
helm repo update
helm install traefik traefik/traefik --version 43.4.0 -n traefik --create-namespace -f traefik-values.yaml
k -n traefik rollout status deployment/traefik
k -n traefik get svc traefik
k get ingressclass
```

The values file uses the chart's `ports.web.nodePort` and `service.spec.type` keys. Chart majors have changed the values layout before, so the command pins the chart version. If you use another version and the install rejects a key, compare with `helm show values traefik/traefik`. On kind the Ingress ADDRESS column may stay empty with a NodePort controller even when routing works, so test with `curl`.

The Service shows `80:30080/TCP,443:30443/TCP`, and the IngressClass list includes `traefik`, the name you put in `ingressClassName`. Quick test: `curl -i http://localhost/` answers `404 page not found` from Traefik, because no route exists yet.

If ports 80 and 443 are not mapped on your cluster, run `k -n traefik port-forward svc/traefik 8000:80 8443:443 &` and use ports 8000 and 8443 instead.

## Step 2: Three apps and one Ingress for two hosts

1. Create the namespace and four tiny web servers, each answering with its own name on `/` and on `/api` (the fourth is for the default backend):

   ```bash
   k create namespace ingress-lab
   k config set-context --current --namespace=ingress-lab
   for app in web api docs fallback; do
     k create deployment $app --image=busybox:1.37 -- sh -c "mkdir -p /www && echo $app > /www/index.html && echo $app > /www/api && httpd -f -p 8080 -h /www"
     k expose deployment $app --port=80 --target-port=8080
   done
   k get deploy,svc
   ```

   Four Deployments become `1/1` and four Services listen on port 80.

2. Save the Ingress as `shop-ingress.yaml`:

   ```yaml
   apiVersion: networking.k8s.io/v1
   kind: Ingress
   metadata:
     name: shop
   spec:
     ingressClassName: traefik
     rules:
     - host: shop.local
       http:
         paths:
         - path: /
           pathType: Prefix
           backend:
             service: {name: web, port: {number: 80}}
         - path: /api
           pathType: Prefix
           backend:
             service: {name: api, port: {number: 80}}
     - host: docs.local
       http:
         paths:
         - path: /
           pathType: Prefix
           backend:
             service: {name: docs, port: {number: 80}}
   ```

   With `Prefix`, `/api` matches `/api` and `/api/anything`, and the longest matching path wins, so `/api` beats `/`.

3. Apply and test with a Host header (no changes to your hosts file needed):

   ```bash
   k apply -f shop-ingress.yaml
   sleep 3
   curl -H "Host: shop.local" http://localhost/
   curl -H "Host: shop.local" http://localhost/api
   curl -H "Host: docs.local" http://localhost/
   ```

   The answers are `web`, `api` and `docs`.

## Step 3: A default backend and HTTPS

1. Add the default backend. In `shop-ingress.yaml`, add these lines under `spec:`, at the same indent as `ingressClassName`:

   ```yaml
     defaultBackend:
       service: {name: fallback, port: {number: 80}}
   ```

   ```bash
   k apply -f shop-ingress.yaml
   sleep 3
   curl -H "Host: unknown.example.com" http://localhost/
   ```

   The answer is `fallback`: requests that match no rule go to the default backend.

2. Make a self-signed certificate for `shop.local` and store it in a TLS Secret:

   ```bash
   openssl req -x509 -nodes -newkey rsa:2048 -days 30 \
     -keyout shop.key -out shop.crt -subj "/CN=shop.local" -addext "subjectAltName=DNS:shop.local"
   k create secret tls shop-tls --cert=shop.crt --key=shop.key
   ```

3. Add a `tls` section under `spec:`, again at the same indent as `ingressClassName`:

   ```yaml
     tls:
     - hosts: ["shop.local"]
       secretName: shop-tls
   ```

   ```bash
   k apply -f shop-ingress.yaml
   sleep 3
   curl -k --resolve shop.local:443:127.0.0.1 https://shop.local/
   curl -k --resolve shop.local:443:127.0.0.1 https://shop.local/api
   curl -kv --resolve shop.local:443:127.0.0.1 https://shop.local/ 2>&1 | grep -i "subject:"
   ```

   The answers are `web` and `api`, and the certificate subject shows `CN=shop.local`, so Traefik serves your certificate. `--resolve` sends `shop.local` to 127.0.0.1 so the TLS name matches; `-k` accepts the self-signed certificate. Controllers differ in whether an Ingress with a `tls` section still answers on plain HTTP; if a plain HTTP request to this Ingress now returns 404, send it over HTTPS with `-k`.

4. Run `k describe ingress shop`. It lists the TLS secret, the default backend `fallback:80`, and each host and path with the Pod endpoints behind it.

## Step 4: Fix a broken Ingress

Save as `broken-ingress.yaml` and apply it:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: broken
spec:
  ingressClassName: traefik
  rules:
  - host: broken.local
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service: {name: api, port: {number: 8080}}
```

```bash
k apply -f broken-ingress.yaml
sleep 3
curl -i -H "Host: broken.local" http://localhost/
k describe ingress broken
k get svc api
```

curl does not get `api` back. `describe` shows the backend `api:8080`, but the Service `api` listens on port `80` (8080 is the container's port, which the Ingress never uses directly). Fix the port and test again:

```bash
k patch ingress broken --type=json -p '[{"op":"replace","path":"/spec/rules/0/http/paths/0/backend/service/port/number","value":80}]'
curl -H "Host: broken.local" http://localhost/
```

The answer is `api`.

The successor to Ingress is Gateway API, where a Gateway and HTTPRoutes take the place of the Ingress; Traefik supports it too, but the exam's Ingress tasks use the objects you wrote here.

## Check your work

- `shop.local/api` answers `api`, `shop.local/` answers `web` and `docs.local` answers `docs`.
- An unknown host answers `fallback`.
- `https://shop.local` answers with the `shop.local` certificate.
- `broken.local` answers `api` after the fix.

## Clean up

```bash
k delete ingress shop broken
k delete service web api docs fallback
k delete deployment web api docs fallback
k delete namespace ingress-lab
k config set-context --current --namespace=default
```

Keep Traefik for the mini mock exam, which has an Ingress task. To remove it later, run `helm uninstall traefik -n traefik`, or delete the whole cluster when you have finished all the labs.
