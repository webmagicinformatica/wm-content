# Lab: Install cluster components with Helm and Kustomize, and an operator

**Goal**

Install metrics-server with Helm and a values file, upgrade it and roll it back. Build a small application with a Kustomize base and a production overlay. Then install an operator, cert-manager, find the CRDs it adds, and let it create a certificate Secret from a custom resource you write.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 35 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`.
- Helm is on `cp1` if you installed Calico with it. Check with `helm version`; if it's missing, run `sudo snap install helm --classic`.
- Work in a new folder on `cp1`: `mkdir -p ~/lab06 && cd ~/lab06`.

## Install metrics-server with Helm

1. Add the chart repository and look at the values you can set:

   ```bash
   helm repo add metrics-server https://kubernetes-sigs.github.io/metrics-server/
   helm repo update
   helm show values metrics-server/metrics-server | grep -E '^(replicas|args):' -A2
   ```

   You see `replicas: 1` and an empty `args: []` list.

2. Write a values file. Your kubelets use self-signed serving certificates, so on a **lab cluster only** tell metrics-server not to verify them:

   ```bash
   cat > metrics-values.yaml <<'EOF'
   args:
     - --kubelet-insecure-tls
   EOF
   ```

3. Install the release into `kube-system`:

   ```bash
   helm install metrics-server metrics-server/metrics-server \
     -n kube-system -f metrics-values.yaml
   helm list -n kube-system
   ```

   `helm list` shows `metrics-server` with REVISION `1` and STATUS `deployed`.

4. After about a minute, check it works:

   ```bash
   kubectl top nodes
   ```

   You see CPU and memory usage for `cp1`, `w1` and `w2`. If it says `metrics not available yet`, wait 30 seconds and try again.

## Upgrade and roll back

1. Change the replica count with an upgrade, keeping your values file:

   ```bash
   helm upgrade metrics-server metrics-server/metrics-server \
     -n kube-system -f metrics-values.yaml --set replicas=2
   kubectl -n kube-system get deploy metrics-server
   ```

   READY becomes `2/2`, and `helm list -n kube-system` shows REVISION `2`.

2. Look at the history, then roll back to revision 1:

   ```bash
   helm history metrics-server -n kube-system
   helm rollback metrics-server 1 -n kube-system
   helm history metrics-server -n kube-system
   ```

   The history now has three lines. Revision 3 says `Rollback to 1`, and the Deployment is back to one replica. A rollback never deletes history: it creates a new revision with the old settings.

3. See the values a revision used:

   ```bash
   helm get values metrics-server -n kube-system
   ```

   It shows only your `args`, without `replicas: 2`.

## Build an app with Kustomize

1. Create a base with a Deployment and a Service:

   ```bash
   mkdir -p kustom/base kustom/overlays/prod
   kubectl create deployment shop --image=nginx:1.27 --replicas=1 \
     --dry-run=client -o yaml > kustom/base/deployment.yaml
   kubectl create service clusterip shop --tcp=80:80 \
     --dry-run=client -o yaml > kustom/base/service.yaml
   cat > kustom/base/kustomization.yaml <<'EOF'
   resources:
     - deployment.yaml
     - service.yaml
   EOF
   ```

2. Create a production overlay that changes three things: a name prefix, a common label and the replica count:

   ```bash
   cat > kustom/overlays/prod/kustomization.yaml <<'EOF'
   resources:
     - ../../base
   namePrefix: prod-
   labels:
     - pairs:
         env: prod
   replicas:
     - name: shop
       count: 3
   EOF
   ```

   `replicas` refers to the Deployment by its name in the base (`shop`), before the prefix is added.

3. Render it without applying, then apply it:

   ```bash
   kubectl kustomize kustom/overlays/prod
   kubectl apply -k kustom/overlays/prod
   kubectl get deploy,svc -l env=prod
   ```

   The rendered YAML shows `prod-shop` with `replicas: 3` and the label `env: prod`. After applying, you see Deployment `prod-shop` with `3/3` ready and Service `prod-shop`.

## Install an operator: cert-manager

An operator is a controller that watches custom resources and does the work they describe. cert-manager watches `Issuer` and `Certificate` objects and creates TLS Secrets.

1. Install it with its Helm chart, including its CRDs:

   ```bash
   helm repo add jetstack https://charts.jetstack.io
   helm repo update
   helm install cert-manager jetstack/cert-manager \
     -n cert-manager --create-namespace --set crds.enabled=true
   kubectl -n cert-manager get pods
   ```

   After a minute, three Pods are `Running`: the controller, the webhook and the CA injector.

2. List the CRDs it added and explore one:

   ```bash
   kubectl get crd | grep cert-manager.io
   kubectl explain certificate.spec --api-version=cert-manager.io/v1 | head -30
   ```

   You see CRDs such as `certificates.cert-manager.io`, `issuers.cert-manager.io` and `clusterissuers.cert-manager.io`. `kubectl explain` works for custom resources too, because CRDs carry a schema.

3. Create a self-signed Issuer and a Certificate:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: cert-manager.io/v1
   kind: Issuer
   metadata:
     name: selfsigned
     namespace: default
   spec:
     selfSigned: {}
   ---
   apiVersion: cert-manager.io/v1
   kind: Certificate
   metadata:
     name: shop-tls
     namespace: default
   spec:
     secretName: shop-tls
     dnsNames:
       - shop.example.test
     issuerRef:
       name: selfsigned
       kind: Issuer
   EOF
   kubectl get certificate shop-tls
   ```

   After a few seconds READY shows `True`.

## Find what the operator created

```bash
kubectl get secret shop-tls
kubectl get secret shop-tls -o jsonpath='{.data.tls\.crt}' | base64 -d | \
  openssl x509 -noout -subject -ext subjectAltName
```

The Secret has type `kubernetes.io/tls`, and the certificate inside lists `DNS:shop.example.test`. You never wrote that Secret: the operator made it from your `Certificate`.

**Check your work**

- `helm list -n kube-system` shows `metrics-server` at REVISION `3` (after the rollback), and `kubectl top nodes` prints usage.
- `kubectl get deploy prod-shop` shows `3/3`.
- `kubectl get certificate shop-tls` shows READY `True`.

**Clean up**

```bash
kubectl delete -k kustom/overlays/prod
kubectl delete certificate shop-tls
kubectl delete issuer selfsigned
kubectl delete secret shop-tls
cd ~ && rm -rf ~/lab06
```

Keep metrics-server: later labs use `kubectl top` and an autoscaler. If your VMs are short of memory, also remove cert-manager with `helm uninstall cert-manager -n cert-manager` and `kubectl delete namespace cert-manager`.
