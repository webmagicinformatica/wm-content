# Giving a user access with a CertificateSigningRequest and a kubeconfig

A new engineer, Jane, joins the team and needs to read pods in the `dev` namespace. You look for a "create user" command in kubectl and don't find one, because Kubernetes doesn't store users at all. A user is whoever a trusted certificate or token says they are. One way to onboard Jane is to give her a client certificate signed by the cluster, through the Kubernetes CertificateSigningRequest API.

## How certificate users work

When a client presents a certificate signed by the cluster's client CA, the API server reads two fields:

- **CN** (common name) becomes the **user name**: `jane`.
- Each **O** (organisation) becomes a **group**: `dev`.

Nothing else is needed for authentication. Authorization is still up to RBAC: a brand-new certificate user can authenticate but can do nothing until a binding grants something.

## Step 1: a key and a certificate request

```bash
openssl genrsa -out jane.key 2048
openssl req -new -key jane.key -out jane.csr -subj "/CN=jane/O=dev"
```

The private key never leaves Jane's machine in a real setup; she sends only the `.csr` file.

## Step 2: the CertificateSigningRequest object

```yaml
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: jane
spec:
  request: <base64 of jane.csr, on one line>
  signerName: kubernetes.io/kube-apiserver-client
  expirationSeconds: 86400
  usages:
  - client auth
```

Fill `request` with `cat jane.csr | base64 | tr -d "\n"`.

- `signerName: kubernetes.io/kube-apiserver-client` asks for a certificate the API server will accept for client authentication.
- `usages: [client auth]` must match what that signer allows.
- `expirationSeconds` asks for a short lifetime (here one day). The signer may cap it.

## Step 3: approve and collect

```bash
kubectl apply -f jane-csr.yaml
kubectl get csr jane                 # CONDITION: Pending
kubectl certificate approve jane
kubectl get csr jane                 # Approved,Issued
kubectl get csr jane -o jsonpath='{.status.certificate}' | base64 -d > jane.crt
```

Approving needs the `approve` permission on the signer; cluster admins have it. Check the request's subject before approving: `kubectl get csr jane -o jsonpath='{.spec.request}' | base64 -d | openssl req -noout -subject`. Use `kubectl certificate deny` for a request you don't trust.

## What happens behind the scenes

The CertificateSigningRequest API is a small workflow with three roles:

- **The requester** creates the CSR object. It needs `create` on `certificatesigningrequests`. Kubelets use the same API to get and renew their own certificates, with other signers.
- **The approver** decides whether the request is legitimate and sets the `Approved` condition. People approve user certificates by hand; for kubelet client certificates, a controller approves them automatically.
- **The signer** issues the certificate once the request is approved. For `kubernetes.io/kube-apiserver-client`, the signer runs inside kube-controller-manager and signs with the cluster CA (`/etc/kubernetes/pki/ca.crt` and `ca.key` on kubeadm clusters).

Because approval is the security decision, treat it like granting a password. Before approving, decode the request and read its subject: a request for `CN=admin` or `O=system:masters` asks for far more than it seems. Members of the `system:masters` group bypass RBAC entirely, so never approve a certificate with that organisation for a person.

## Approving safely

A short checklist before `kubectl certificate approve`:

1. Is the requester who they claim to be? Confirm through a channel outside the cluster.
2. Is the **CN** the person's agreed user name, and are the **O** groups only the ones they should have?
3. Is the **signer** `kubernetes.io/kube-apiserver-client`, and the usage only `client auth`?
4. Is `expirationSeconds` short enough for the purpose?

Old CSR objects are cleaned up automatically after a while, but the certificates they produced remain valid until they expire.

## Step 4: a kubeconfig

```bash
kubectl config set-credentials jane --client-certificate=jane.crt --client-key=jane.key --embed-certs=true
kubectl config set-context jane@dev --cluster=kubernetes --user=jane --namespace=dev
kubectl --context=jane@dev get pods        # Forbidden: authenticated, but no permissions yet
```

To hand Jane a separate file, add `--kubeconfig=jane.kubeconfig` to each command and set the cluster entry there too (`kubectl config set-cluster`).

## Step 5: RBAC

```bash
kubectl create rolebinding jane-view -n dev --clusterrole=view --user=jane
kubectl auth can-i list pods -n dev --as=jane          # yes
kubectl auth can-i list pods -n default --as=jane      # no
```

You can also bind the group `dev` instead of the user, so everyone whose certificate says `O=dev` gets the same access.

## A limit to remember

**Kubernetes can't revoke a client certificate.** Until it expires, it authenticates. That is why short lifetimes matter, and why removing someone's access means removing their RBAC bindings (which takes effect at once). For a large team, an identity provider with OIDC and short-lived tokens is the better long-term choice; certificates suit a few administrators and break-glass access.

## Try it

1. Run the openssl commands for a user `jane` in group `dev`.
2. Create, approve and collect the CSR as shown.
3. Build the context and check that `get pods` is forbidden.
4. Bind `view` in one namespace and check with `can-i`.
5. Clean up: `kubectl delete csr jane`, `kubectl delete rolebinding jane-view -n dev`, `kubectl config delete-context jane@dev`, `kubectl config delete-user jane`, and delete the key, CSR and certificate files.

## Exam tips

- The signer for user certificates is `kubernetes.io/kube-apiserver-client` with usage `client auth`.
- The `request` field is the base64 of the whole PEM file, on one line.
- A pending CSR does nothing until you run `kubectl certificate approve`.
- Authentication isn't authorization: finish with a RoleBinding and prove it with `can-i`.

## Key terms

- **CertificateSigningRequest (CSR)**: a Kubernetes object asking a signer to issue a certificate.
- **Signer**: the component that signs certificates of a given kind, named by `signerName`.
- **CN and O**: the certificate fields that become the user name and groups.
- **kubeconfig context**: a named combination of cluster, user and namespace.
