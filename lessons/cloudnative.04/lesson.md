# How an API request is checked: authentication, authorization and admission control

You run `kubectl apply -f deployment.yaml`. Most days the Deployment is created a moment later. Some days you get `error: You must be logged in to the server (Unauthorized)`, or `Forbidden`, or a message that a policy denied the request. Those three failures come from three different checks inside the API server. Knowing which check said no tells you where to look.

## Every action is an API request

Everything that changes or reads a Kubernetes cluster is an HTTPS request to the **kube-apiserver**: your `kubectl` commands, the controllers in the control plane, the kubelet on every node and the CI pipeline that deploys your app. Each request passes the same stages, in order:

1. **Authentication**: who are you?
2. **Authorization**: are you allowed to do this?
3. **Admission control**: should this object be changed or allowed?
4. **Storage**: the API server writes the object to etcd. Only the API server talks to etcd.

Think of the API server as an office with three desks. Reception checks your badge, security checks your access list, and a final clerk checks that your form is filled in properly before it is filed.

## Authentication: who are you?

The API server tries its configured authentication methods until one recognises the request. The common ones:

- **Client certificates**: an X.509 certificate signed by the cluster's certificate authority. The certificate's common name becomes the user name and its organisation fields become groups. Tools such as kubeadm and kind give the first administrator one.
- **Bearer tokens**: a token sent in the `Authorization` header. Service account tokens work this way.
- **OpenID Connect (OIDC)**: you sign in to an identity provider, it issues an ID token, and the API server trusts tokens from that provider.

**Kubernetes has no User objects.** People are managed outside the cluster, in a certificate authority or an identity provider. The API server only reads a user name and groups from the credential. If no method recognises the request, it stops here with `401 Unauthorized`.

Your **kubeconfig** file (`~/.kube/config` by default) ties this together. It lists **clusters** (API server addresses and CA data), **users** (credentials) and **contexts** (which user talks to which cluster, and a default namespace).

## Service accounts: the identity of workloads

A Pod that calls the API needs an identity too. That is a **service account**, a real, namespaced object. Every namespace gets one called `default`, and Pods use it unless you set `serviceAccountName`.

Pods get a **short-lived token bound to the Pod**: the kubelet requests it and projects it into a volume in the container. This has been the default since v1.22; since v1.24, long-lived token Secrets are also no longer created automatically. The kubelet refreshes it before it expires, and it stops working when the Pod is deleted. The API server sees the identity as `system:serviceaccount:<namespace>:<name>`.

## Authorization: are you allowed?

Once the user is known, the API server checks the request's attributes (user, groups, verb, resource, namespace) against its authorizers.

- **RBAC** (role-based access control) is the standard. A **Role** lists allowed verbs on resources in one namespace; a **ClusterRole** does the same cluster-wide. A **RoleBinding** grants a Role or ClusterRole inside one namespace; a **ClusterRoleBinding** grants a ClusterRole everywhere. Rules only allow: there are no deny rules.
- The **Node authorizer** limits each kubelet to the objects its own node needs.

A refusal returns `403 Forbidden`. To check access before you act, use `kubectl auth can-i`.

## Admission control: should this object be changed or allowed?

Admission control only applies to requests that create, update or delete objects (and a few others, such as connecting to a Pod). Reads such as `get`, `list` and `watch` skip it. It runs in two phases:

| Phase | What it can do | Examples |
|---|---|---|
| Mutating admission | Change the object: add defaults, labels or a sidecar | LimitRanger default resources, the ServiceAccount plugin, mutating webhooks |
| Validating admission | Only accept or reject | PodSecurity, ResourceQuota, NamespaceLifecycle, ValidatingAdmissionPolicy, validating webhooks |

Mutating admission runs first, then the object is checked against its schema, then validating admission runs. Built-in plugins include **NamespaceLifecycle** (no new objects in a namespace being deleted), **LimitRanger**, **ResourceQuota** and **PodSecurity** (which enforces the Pod Security Standards).

For your own rules, a **ValidatingAdmissionPolicy** expresses checks in CEL (Common Expression Language) and runs inside the API server; it has been GA since v1.30. Tools such as **OPA Gatekeeper** and **Kyverno** run as admission webhooks.

## Worked example

A Deployment in the namespace `shop` creates a Pod that uses the service account `web`:

```bash
# Who does the API server think I am?
kubectl auth whoami

# May I create Deployments in shop?
kubectl auth can-i create deployments -n shop

# May the web service account read Secrets in shop?
kubectl auth can-i list secrets -n shop --as system:serviceaccount:shop:web
```

If the app never calls the API, don't give it a token at all:

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: web
  namespace: shop
automountServiceAccountToken: false
```

## Least privilege and audit

- No `cluster-admin` for daily work; bind people and pipelines to the narrowest Role that works.
- One service account per application, never the shared `default` one.
- `automountServiceAccountToken: false` when a Pod doesn't need the API.
- **Audit logging** at the API server records who did what and when, which you need after an incident.

## Try it

You need Docker, kind and kubectl.

1. Create a cluster: `kind create cluster --name authz-demo`.
2. Run `kubectl auth whoami` and note the user name and groups from your client certificate.
3. Create a namespace and a service account: `kubectl create namespace demo` and `kubectl create serviceaccount web -n demo`.
4. Run `kubectl auth can-i list pods -n demo --as system:serviceaccount:demo:web`. The answer is `no`.
5. Grant read access: `kubectl create rolebinding web-view --clusterrole=view --serviceaccount=demo:web -n demo`, then repeat step 4. The answer is now `yes`.
6. Clean up: `kind delete cluster --name authz-demo`.

## Exam tips

- Exam questions often ask for the order of the stages: authentication, then authorization, then admission, then etcd.
- Kubernetes has no User objects; people come from certificates, tokens or OIDC. Service accounts are the only built-in identity objects, and they are namespaced.
- `401 Unauthorized` means authentication failed; `403 Forbidden` means the user is known but not allowed.
- Mutating admission runs before validating admission. PodSecurity and ResourceQuota are admission plugins, not authorizers.
- Since v1.22, Pods get short-lived, bound, projected tokens; since v1.24, long-lived token Secrets are no longer created automatically.

## Key terms

- **Authentication**: proving who is making the request.
- **Authorization**: deciding whether that identity may perform the action.
- **Admission controller**: code that can change or reject an object before it is stored.
- **Service account**: a namespaced identity for workloads.
- **RBAC**: role-based access control with Roles, ClusterRoles and their bindings.
- **CEL**: Common Expression Language, used by ValidatingAdmissionPolicy.
