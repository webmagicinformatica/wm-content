# Lab: A user, a service account and least-privilege RBAC

**Goal**

Create a real user, `jane`, with a client certificate signed by your cluster, and give her only what she needs in one namespace. Give a service account read access to nodes across the cluster. Prove every permission with `kubectl auth can-i`, then switch on Pod Security Admission for the namespace and watch it refuse a privileged Pod.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 30 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`.
- Work on `cp1` in your home directory: `multipass shell cp1`, then `cd ~`.
- Kubernetes has no user objects. A "user" is just a name the API server reads from a credential: here, the CN (common name) of a certificate, with the O (organization) as the group.

## Create jane's key and certificate request

1. Make a private key and a certificate signing request with CN `jane` and O `dev`:

   ```bash
   openssl genrsa -out jane.key 2048
   openssl req -new -key jane.key -out jane.csr -subj "/CN=jane/O=dev"
   ```

2. Send it to the cluster as a CertificateSigningRequest object:

   ```bash
   cat <<EOF | kubectl apply -f -
   apiVersion: certificates.k8s.io/v1
   kind: CertificateSigningRequest
   metadata:
     name: jane
   spec:
     request: $(base64 -w0 jane.csr)
     signerName: kubernetes.io/kube-apiserver-client
     expirationSeconds: 86400
     usages:
     - client auth
   EOF
   kubectl get csr jane
   ```

   CONDITION shows `Pending`. The signer `kubernetes.io/kube-apiserver-client` issues certificates the API server accepts for logging in; `expirationSeconds` makes this one last a day.

## Approve it and collect the certificate

```bash
kubectl certificate approve jane
kubectl get csr jane
kubectl get csr jane -o jsonpath='{.status.certificate}' | base64 -d > jane.crt
openssl x509 -in jane.crt -noout -subject -enddate
```

The CSR shows `Approved,Issued`. `openssl` prints `subject=CN = jane, O = dev` and an end date tomorrow.

## Build a kubeconfig for jane

1. Read your cluster's API server address from your own kubeconfig:

   ```bash
   SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
   echo $SERVER
   ```

   It prints something like `https://192.168.64.5:6443`.

2. Write a separate kubeconfig file with the cluster, jane's credentials and a context:

   ```bash
   kubectl config set-cluster lab --server=$SERVER \
     --certificate-authority=/etc/kubernetes/pki/ca.crt --embed-certs=true \
     --kubeconfig=jane.kubeconfig
   kubectl config set-credentials jane --client-certificate=jane.crt \
     --client-key=jane.key --embed-certs=true --kubeconfig=jane.kubeconfig
   kubectl config set-context dev-jane --cluster=lab --user=jane --namespace=dev \
     --kubeconfig=jane.kubeconfig
   kubectl config use-context dev-jane --kubeconfig=jane.kubeconfig
   ```

3. Try it before any permissions exist:

   ```bash
   kubectl create namespace dev
   kubectl --kubeconfig=jane.kubeconfig get pods
   ```

   The API server knows who she is, but she may do nothing: `Error from server (Forbidden): pods is forbidden: User "jane" cannot list resource "pods" ... in the namespace "dev"`.

## Give jane a Role in dev

1. Create a Role and bind it to her:

   ```bash
   kubectl -n dev create role dev-editor \
     --verb=get,list,watch,create,delete \
     --resource=pods,deployments.apps
   kubectl -n dev create rolebinding jane-dev-editor --role=dev-editor --user=jane
   ```

   `deployments.apps` names the resource with its API group, which a Role needs for anything outside the core group.

2. Prove it with `auth can-i`, as an admin impersonating her:

   ```bash
   kubectl auth can-i create deployments -n dev --as jane
   kubectl auth can-i delete pods -n dev --as jane
   kubectl auth can-i create deployments -n default --as jane
   kubectl auth can-i delete nodes --as jane
   kubectl auth can-i create services -n dev --as jane
   ```

   The answers are `yes`, `yes`, `no`, `no`, `no`: only what the Role lists, only in `dev`.

3. Now use her own credentials:

   ```bash
   kubectl --kubeconfig=jane.kubeconfig create deployment hello --image=nginx:1.27
   kubectl --kubeconfig=jane.kubeconfig get deploy,pods
   kubectl --kubeconfig=jane.kubeconfig get nodes
   ```

   The Deployment is created and listed; `get nodes` is forbidden.

4. List everything jane may do in `dev`:

   ```bash
   kubectl auth can-i --list -n dev --as jane
   ```

## A service account that can list nodes

Nodes aren't namespaced, so a Role can't grant them: this needs a ClusterRole and a ClusterRoleBinding.

```bash
kubectl -n dev create serviceaccount reporter
kubectl create clusterrole node-lister --verb=get,list --resource=nodes
kubectl create clusterrolebinding reporter-node-lister \
  --clusterrole=node-lister --serviceaccount=dev:reporter
```

Check it, using the service account's full user name:

```bash
kubectl auth can-i list nodes --as system:serviceaccount:dev:reporter
kubectl auth can-i delete nodes --as system:serviceaccount:dev:reporter
kubectl auth can-i list pods -n dev --as system:serviceaccount:dev:reporter
```

The answers are `yes`, `no`, `no`.

To act as the service account for real, create a short-lived token:

```bash
TOKEN=$(kubectl -n dev create token reporter --duration=10m)
SA="--kubeconfig=/dev/null --token=$TOKEN --server=$SERVER --certificate-authority=/etc/kubernetes/pki/ca.crt"
kubectl $SA auth whoami
kubectl $SA get nodes
kubectl $SA get pods -n dev
```

`--kubeconfig=/dev/null` makes kubectl ignore your admin credentials, so only the token is sent. `auth whoami` prints `system:serviceaccount:dev:reporter`, the three nodes are listed, and listing Pods fails with `Forbidden`. The token expires in ten minutes.

## Turn on Pod Security Admission for dev

1. Enforce the baseline level, and warn at restricted:

   ```bash
   kubectl label namespace dev \
     pod-security.kubernetes.io/enforce=baseline \
     pod-security.kubernetes.io/warn=restricted
   ```

   When you set an `enforce` label, the API server checks the namespace's existing Pods against it and prints a warning for any that would fail. The `hello` nginx Pods meet baseline, so you see no warning. Either way, existing Pods keep running: labels never evict Pods.

2. Try a privileged Pod:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: priv
     namespace: dev
   spec:
     containers:
     - name: c
       image: busybox:1.36
       args: ["sleep", "3600"]
       securityContext:
         privileged: true
   EOF
   ```

   It's refused: `Error from server (Forbidden): ... violates PodSecurity "baseline:latest": privileged (container "c" must not set securityContext.privileged=true)`.

3. A plain Pod is admitted, with a warning about what restricted would need:

   ```bash
   kubectl -n dev run plain --image=busybox:1.36 -- sleep 3600
   ```

**Check your work**

- `kubectl auth can-i create deployments -n dev --as jane` says `yes`, and `kubectl auth can-i delete nodes --as jane` says `no`.
- `kubectl auth can-i list nodes --as system:serviceaccount:dev:reporter` says `yes`.
- The privileged Pod `priv` was refused in `dev`.

**Clean up**

```bash
kubectl delete namespace dev
kubectl delete clusterrolebinding reporter-node-lister
kubectl delete clusterrole node-lister
kubectl delete csr jane
rm -f jane.key jane.csr jane.crt jane.kubeconfig
```

Deleting the namespace removes the Role, the RoleBinding, the service account and the Pods with it.
