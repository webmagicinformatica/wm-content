# Lab: Serve an app over HTTPS with Ingress and verify a binary

## Goal

Publish a demo app at `https://secure.cks.local` through an Ingress with a `tls` section, check that plain HTTP is redirected and HTTPS serves your certificate, then download `kubectl` with its published checksum, verify it, and see the check fail on a tampered copy.

## Where and cost

- **Where**: your two-node practice cluster. Run every command on cp1 (`multipass shell cp1`).
- **Time**: about 30 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- The cluster is running and `cilium status` shows OK.
- **Which ingress controller**: the Kubernetes project retired the ingress-nginx controller in March 2026; it gets no more releases or security fixes. This lab uses the ingress controller built into Cilium, which is maintained and already part of your cluster. The `Ingress` object and its `spec.tls` section work the same with any controller; only the install and the IngressClass name differ. Gateway API is the successor to Ingress and is worth learning next.
- Cilium's Helm values change between releases. If a command below is refused, check the Ingress page of the Cilium documentation (docs.cilium.io) for your version.

## Turn on Cilium's ingress controller

1. Turn on the ingress controller in shared mode, exposed on fixed NodePorts because your local VMs have no cloud load balancer. Cilium's ingress needs Cilium to handle Kubernetes Services itself (`kubeProxyReplacement=true`), so turn that on too and tell Cilium where the API server is. kube-proxy can keep running for this lab.

   ```bash
   CP_IP=$(hostname -I | awk '{print $1}')
   cilium upgrade \
     --set ipam.mode=kubernetes \
     --set kubeProxyReplacement=true \
     --set k8sServiceHost=$CP_IP \
     --set k8sServicePort=6443 \
     --set ingressController.enabled=true \
     --set ingressController.loadbalancerMode=shared \
     --set ingressController.enforceHttps=true \
     --set ingressController.service.type=NodePort \
     --set ingressController.service.insecureNodePort=30080 \
     --set ingressController.service.secureNodePort=30443
   kubectl -n kube-system rollout restart deployment/cilium-operator
   kubectl -n kube-system rollout restart daemonset/cilium
   cilium status --wait
   ```

2. Check the result. You see an IngressClass named `cilium` and a Service `cilium-ingress` of type `NodePort` with ports `80:30080` and `443:30443`.

   ```bash
   kubectl get ingressclass
   kubectl -n kube-system get service cilium-ingress
   ```

## Deploy the app

3. Create the namespace, a deployment and a Service:

   ```bash
   kubectl create namespace secure-app
   kubectl -n secure-app create deployment web --image=nginx
   kubectl -n secure-app expose deployment web --port=80
   kubectl -n secure-app rollout status deployment/web
   ```

## Create the certificate and TLS Secret

4. Create a self-signed certificate for `secure.cks.local`, valid for 30 days, with the name in both the subject and the subject alternative name:

   ```bash
   openssl req -x509 -nodes -newkey rsa:2048 -days 30 \
     -keyout tls.key -out tls.crt \
     -subj "/CN=secure.cks.local" \
     -addext "subjectAltName=DNS:secure.cks.local"
   openssl x509 -in tls.crt -noout -subject
   ```

   The last command prints a subject with `CN = secure.cks.local`.

5. Store the pair as a TLS Secret. A `kubernetes.io/tls` Secret holds `tls.crt` and `tls.key`.

   ```bash
   kubectl -n secure-app create secret tls secure-tls --cert=tls.crt --key=tls.key
   kubectl -n secure-app get secret secure-tls
   ```

   The type column shows `kubernetes.io/tls` with 2 data items.

## Create the Ingress

6. Save this as `ingress.yaml` and apply it:

   ```yaml
   apiVersion: networking.k8s.io/v1
   kind: Ingress
   metadata:
     name: web
     namespace: secure-app
   spec:
     ingressClassName: cilium
     tls:
     - hosts:
       - secure.cks.local
       secretName: secure-tls
     rules:
     - host: secure.cks.local
       http:
         paths:
         - path: /
           pathType: Prefix
           backend:
             service:
               name: web
               port:
                 number: 80
   ```

   ```bash
   kubectl apply -f ingress.yaml
   kubectl -n secure-app get ingress web
   ```

   The Ingress shows class `cilium` and host `secure.cks.local`, with ports `80, 443`.

## Test HTTP and HTTPS

7. There is no DNS record for `secure.cks.local`, so tell curl which address to use with `--resolve`. Use cp1's own address and the NodePorts:

   ```bash
   NODE_IP=$(hostname -I | awk '{print $1}')
   curl -sI --resolve secure.cks.local:30080:$NODE_IP http://secure.cks.local:30080/
   ```

   The response starts with `HTTP/1.1 301 Moved Permanently` and has a `location` header beginning `https://secure.cks.local`. Because the Ingress has a `tls` section and `enforceHttps` is on, plain HTTP is redirected.

8. Fetch the page over HTTPS, trusting only your own certificate:

   ```bash
   curl -s --cacert tls.crt --resolve secure.cks.local:30443:$NODE_IP https://secure.cks.local:30443/ | grep title
   ```

   It prints `<title>Welcome to nginx</title>`. curl checked the server's certificate against `tls.crt` and the host name, so this proves the controller served your certificate.

9. Look at the served certificate directly:

   ```bash
   openssl s_client -connect $NODE_IP:30443 -servername secure.cks.local </dev/null 2>/dev/null | openssl x509 -noout -subject -enddate
   ```

   It prints the subject `CN = secure.cks.local` and an expiry date about 30 days away. The `-servername` option sends the host name (SNI), which the controller uses to choose the certificate.

## Verify a Kubernetes binary

10. Download the `kubectl` binary for your cluster's version and architecture from dl.k8s.io, with its published SHA-512 checksum:

    ```bash
    VER=$(kubectl version --client -o yaml | awk '/gitVersion/{print $2}')
    ARCH=$(dpkg --print-architecture)
    echo "$VER $ARCH"
    curl -fsSLO "https://dl.k8s.io/release/${VER}/bin/linux/${ARCH}/kubectl"
    curl -fsSLO "https://dl.k8s.io/release/${VER}/bin/linux/${ARCH}/kubectl.sha512"
    ```

    The `echo` prints your v1.36 version and `amd64` or `arm64`.

11. Check the binary against the checksum file. The `.sha512` file holds only the hash, so add the file name in the format `sha512sum --check` expects (hash, two spaces, name):

    ```bash
    echo "$(cat kubectl.sha512)  kubectl" | sha512sum --check
    ```

    It prints `kubectl: OK`.

12. Tamper with a copy and check it against the same hash:

    ```bash
    cp kubectl kubectl-tampered
    echo "extra" >> kubectl-tampered
    echo "$(cat kubectl.sha512)  kubectl-tampered" | sha512sum --check
    ```

    It prints `kubectl-tampered: FAILED` and a warning that 1 computed checksum did not match. One added line changes the whole hash. In the exam, never install or run a binary whose check fails.

## Check your work

- The HTTP request in step 7 gets a `301` redirect to `https://secure.cks.local`.
- The HTTPS certificate in step 9 shows the subject `CN = secure.cks.local`, and step 8 succeeds while verifying against `tls.crt`.
- `sha512sum --check` prints `OK` for the downloaded `kubectl` and `FAILED` for the tampered copy.

## Clean up

1. Delete the app namespace (the Ingress, Secret, Service and deployment go with it) and the local files:

   ```bash
   kubectl delete namespace secure-app
   rm -f kubectl kubectl.sha512 kubectl-tampered tls.crt tls.key ingress.yaml
   ```

2. Cilium's ingress controller runs inside the Cilium agents in `kube-system`, so it has no namespace of its own to delete. Turn it off instead:

   ```bash
   cilium upgrade --set ipam.mode=kubernetes --set kubeProxyReplacement=false --set ingressController.enabled=false
   kubectl -n kube-system rollout restart deployment/cilium-operator
   kubectl -n kube-system rollout restart daemonset/cilium
   cilium status --wait
   ```

   `cilium status` shows OK again. Keep the cluster.
