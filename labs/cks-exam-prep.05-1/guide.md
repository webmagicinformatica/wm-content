# Lab: Onboard a user with a CSR and lock down API access

## Goal

Give a new user, `jane` in group `dev`, a client certificate signed by the cluster through a CertificateSigningRequest, build her a kubeconfig, and grant her read access in the `dev` namespace only. Then confirm that the API server refuses anonymous requests and runs the NodeRestriction admission plugin.

## Where and cost

- **Where**: your two-node practice cluster. Run every command on cp1 (`multipass shell cp1`).
- **Time**: about 30 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- The cluster is running and both nodes are Ready.
- Work in a folder of your own so the key files are easy to find and delete:

  ```bash
  mkdir -p ~/jane && cd ~/jane
  kubectl create namespace dev
  ```

## Create jane's key and request

1. Create a private key and a certificate signing request. Kubernetes reads the user name from the certificate's common name (`CN`) and groups from the organisation (`O`) fields.

   ```bash
   openssl genrsa -out jane.key 2048
   openssl req -new -key jane.key -out jane.csr -subj "/CN=jane/O=dev"
   openssl req -in jane.csr -noout -subject
   ```

   The last command prints a subject with `CN = jane, O = dev`. The key never leaves this folder; only the request goes to the cluster.

## Submit, approve and collect the certificate

2. Submit the request as a CertificateSigningRequest object. The signer `kubernetes.io/kube-apiserver-client` issues client certificates the API server trusts, and `expirationSeconds` keeps this one short-lived (one day).

   ```bash
   cat <<EOF | kubectl apply -f -
   apiVersion: certificates.k8s.io/v1
   kind: CertificateSigningRequest
   metadata:
     name: jane
   spec:
     request: $(base64 -w0 < jane.csr)
     signerName: kubernetes.io/kube-apiserver-client
     expirationSeconds: 86400
     usages:
     - client auth
   EOF
   kubectl get csr jane
   ```

   The condition column shows `Pending`.

3. Approve it and save the issued certificate:

   ```bash
   kubectl certificate approve jane
   kubectl get csr jane
   kubectl get csr jane -o jsonpath='{.status.certificate}' | base64 -d > jane.crt
   openssl x509 -in jane.crt -noout -subject -issuer -enddate
   ```

   The condition is now `Approved,Issued`. The certificate's subject shows `O = dev, CN = jane`, the issuer is `CN = kubernetes` (the cluster CA), and it expires in about a day.

## Build jane's kubeconfig

4. Create a kubeconfig file with the cluster's address and CA, jane's certificate and key, and a context that defaults to `dev`:

   ```bash
   SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
   kubectl config set-cluster cks --server=$SERVER --certificate-authority=/etc/kubernetes/pki/ca.crt --embed-certs=true --kubeconfig=jane.kubeconfig
   kubectl config set-credentials jane --client-certificate=jane.crt --client-key=jane.key --embed-certs=true --kubeconfig=jane.kubeconfig
   kubectl config set-context jane --cluster=cks --user=jane --namespace=dev --kubeconfig=jane.kubeconfig
   kubectl config use-context jane --kubeconfig=jane.kubeconfig
   ```

5. Check that jane can authenticate but do nothing yet:

   ```bash
   kubectl auth whoami --kubeconfig=jane.kubeconfig
   kubectl get pods --kubeconfig=jane.kubeconfig
   ```

   `whoami` shows the username `jane` and groups `dev` and `system:authenticated`. `get pods` fails with `Forbidden: User "jane" cannot list resource "pods"`. A 403 (forbidden) means the API server knows who she is; a 401 (unauthorized) would mean the certificate was not accepted.

## Give jane read access in dev only

6. Bind the built-in `view` ClusterRole to jane with a RoleBinding. A RoleBinding grants a ClusterRole's rules only inside its own namespace.

   ```bash
   kubectl -n dev create rolebinding jane-view --clusterrole=view --user=jane
   ```

7. Check with `can-i`, as admin impersonating jane:

   ```bash
   kubectl auth can-i list pods -n dev --as=jane
   kubectl auth can-i list pods -n default --as=jane
   kubectl auth can-i create deployments -n dev --as=jane
   kubectl auth can-i get secrets -n dev --as=jane
   kubectl auth can-i list nodes --as=jane
   ```

   The answers are `yes`, then `no` four times. The `view` role reads most objects in the namespace but excludes Secrets and every write.

8. Run a test pod and list it as jane:

   ```bash
   kubectl -n dev run test --image=nginx
   kubectl get pods --kubeconfig=jane.kubeconfig
   kubectl get pods -n default --kubeconfig=jane.kubeconfig
   ```

   The first listing shows the `test` pod; the second is forbidden.

## Check anonymous access and NodeRestriction

9. Call the API without any credentials. `-k` skips certificate checks because curl doesn't have the cluster CA here.

   ```bash
   curl -sk $SERVER/api
   ```

   It returns a JSON `Status` with `"code": 403` and a message that `system:anonymous` cannot get path `/api`. The request reached the API server as the anonymous user and RBAC refused it. Anonymous requests are allowed only for a few health and version endpoints (`/livez`, `/readyz`, `/healthz`, `/version`), which the kubelet's probes use. If you turn anonymous authentication off completely, the same call gets `401`; the API server documentation explains how to keep the health endpoints reachable when you do.

10. Check the admission plugins on the API server:

    ```bash
    sudo grep -- "--enable-admission-plugins" /etc/kubernetes/manifests/kube-apiserver.yaml
    sudo grep -- "--authorization-mode" /etc/kubernetes/manifests/kube-apiserver.yaml
    ```

    The first line includes `NodeRestriction`, which stops a kubelet from changing other nodes or pods not bound to it. The second shows `Node,RBAC`; never `AlwaysAllow`.

## Check your work

- `kubectl get pods --kubeconfig=jane.kubeconfig` lists pods in `dev`; the same in `default`, creating a deployment or reading Secrets is forbidden.
- `curl -sk $SERVER/api` returns 403 (or 401 if anonymous access is off).
- `--enable-admission-plugins` includes `NodeRestriction`.

## Clean up

Delete the CSR, the RoleBinding, the test namespace and jane's files. The key and kubeconfig are credentials: don't leave copies around.

```bash
kubectl delete csr jane
kubectl -n dev delete rolebinding jane-view
kubectl delete namespace dev
cd ~ && rm -rf ~/jane
```
