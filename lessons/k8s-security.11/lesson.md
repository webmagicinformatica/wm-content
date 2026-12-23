# Ingress with TLS: certificates, Secrets and HTTPS redirects

Your app is reachable at `http://shop.example.com` through an Ingress, and a security review asks why login forms travel in plain text. The fix does not touch the app at all. You give the Ingress a certificate, tell it which host the certificate is for, and let the ingress controller do the encryption.

## What it is and why it matters

An **Ingress** routes HTTP and HTTPS traffic from outside the cluster to Services, by host name and path. An **ingress controller** (a reverse proxy running in the cluster) does the real work. With a `tls` section, the controller **terminates TLS**: clients connect over HTTPS with the certificate you provide, and the controller forwards the request to your pods.

Without TLS, anyone on the network path can read or change traffic, including passwords and session cookies.

## Step 1: a TLS Secret

The certificate and its private key live in a Secret of type `kubernetes.io/tls`, in the **same namespace as the Ingress**:

```bash
openssl req -x509 -nodes -newkey rsa:2048 -days 30 \
  -keyout tls.key -out tls.crt -subj "/CN=shop.example.com" \
  -addext "subjectAltName=DNS:shop.example.com"
kubectl create secret tls shop-tls --cert=tls.crt --key=tls.key -n shop
```

The Secret has two keys, `tls.crt` and `tls.key`. A self-signed certificate is fine for practice; in production a tool such as cert-manager requests and renews real certificates automatically.

## Step 2: the tls section

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
  namespace: shop
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - shop.example.com
    secretName: shop-tls
  rules:
  - host: shop.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: shop
            port:
              number: 80
```

- `tls.hosts` lists the host names the certificate serves; they must match the `rules` host and the certificate's names.
- `secretName` points at the TLS Secret in the same namespace.
- `ingressClassName` picks the controller that serves this Ingress.

The same command can be written imperatively: `kubectl create ingress shop -n shop --class=nginx --rule="shop.example.com/*=shop:80,tls=shop-tls"`.

## Redirecting HTTP to HTTPS

Most controllers redirect plain HTTP to HTTPS automatically for hosts that have TLS configured. With the community ingress-nginx controller this is the default, controlled by the annotation `nginx.ingress.kubernetes.io/ssl-redirect` (`"true"` or `"false"`), and `force-ssl-redirect` forces it even without a TLS section. ingress-nginx answers with a 308 Permanent Redirect; other controllers, such as Cilium's, answer with 301 Moved Permanently.

**A note on controllers.** The Kubernetes project retired the community ingress-nginx controller in March 2026: it gets no more releases or security fixes. The Ingress API itself, including `spec.tls`, is stable and every controller honours it. The successor API is **Gateway API**: a `Gateway` with an HTTPS listener refers to the TLS Secret in `certificateRefs`, and `HTTPRoute` objects attach routes to it. Check which controller your cluster runs before relying on its annotations.

## A worked example: testing what clients receive

Before DNS points at the cluster, test with `--resolve`, which tells curl which IP address to use for a host name:

```bash
curl -sI http://shop.example.com --resolve shop.example.com:80:203.0.113.10
# HTTP/1.1 301 or 308, Location: https://shop.example.com
curl -kv https://shop.example.com --resolve shop.example.com:443:203.0.113.10 2>&1 | grep subject
# subject: CN=shop.example.com
openssl s_client -connect 203.0.113.10:443 -servername shop.example.com </dev/null | openssl x509 -noout -subject -dates
```

`-k` skips trust checks for a self-signed certificate; never use it to hide a real problem in production. `-servername` sends the host name (SNI), so the controller picks the right certificate. If you see a certificate named "Kubernetes Ingress Controller Fake Certificate", the controller could not use your Secret: check its name, namespace and type.

## Try it

1. Deploy an nginx Deployment and a Service named `shop` in a namespace `shop`.
2. Create the self-signed certificate and the `shop-tls` Secret above.
3. Create the Ingress with the `tls` section, using the controller your cluster has.
4. Test HTTP and HTTPS with `curl --resolve` against the controller's address, and read the certificate subject.
5. Clean up: `kubectl delete namespace shop` and delete `tls.key` and `tls.crt`.

## Exam tips

- The TLS Secret must be in the Ingress's namespace and of type `kubernetes.io/tls`; `kubectl create secret tls` does both.
- Check that `tls.hosts`, `rules.host` and the certificate's name agree.
- "Fake certificate" in the output means the controller fell back to its default: the Secret is wrong or missing.
- Use `curl --resolve` and `openssl s_client -servername` to prove which certificate is served.

## Key terms

- **TLS termination**: decrypting HTTPS at the ingress controller, then forwarding to the pods.
- **TLS Secret**: a Secret of type `kubernetes.io/tls` with `tls.crt` and `tls.key`.
- **SNI**: Server Name Indication, the host name a client sends so the server can pick a certificate.
- **Gateway API**: the newer Kubernetes API for routing traffic into a cluster.
