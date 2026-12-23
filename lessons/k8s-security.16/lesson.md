# Restricting access to the Kubernetes API: authentication, anonymous access and admission

Someone runs `curl -k https://203.0.113.10:6443/api/v1/namespaces/default/pods` from the internet against your cluster. Whether they get a list of pods, a 403, a 401, or no answer at all depends on decisions made at four different points. Restricting access to the API means knowing each point and closing the gaps.

## The path of a request

Every API request passes three gates in the API server, in order:

1. **Authentication**: who is calling? Client certificates, bearer tokens (service account tokens, OIDC tokens from an identity provider) and authenticating proxies are tried. If none succeeds, the request is either rejected with **401 Unauthorized** or treated as anonymous.
2. **Authorization**: may this identity do this verb on this resource? The configured authorizers (`Node`, `RBAC`, `Webhook`) are asked in turn. If none allows it, the answer is **403 Forbidden**.
3. **Admission**: is this object acceptable? Mutating admission (which can change the object) runs first, then validating admission (which can only accept or reject). Admission applies to requests that create, update or delete objects, not to reads.

Before all three, there is a fourth point: **the network**. If the API server's port 6443 isn't reachable, nothing else matters.

## Anonymous requests

With anonymous authentication enabled (the API server default), a request with no credentials becomes the user `system:anonymous` in the group `system:unauthenticated`. With RBAC, that identity can normally only reach a few discovery and health endpoints. The danger is a binding that grants something to `system:anonymous` or `system:unauthenticated`, which hands that permission to everyone who can reach the port.

Options:

- `--anonymous-auth=false`: no anonymous requests at all. Liveness and readiness probes that call the API server without credentials must then use credentials, or they fail.
- The structured **AuthenticationConfiguration** file (`--authentication-config`) can enable anonymous access **only for named paths** such as `/livez`, `/readyz` and `/healthz`, which keeps probes working while refusing everything else.

Check for risky bindings with `kubectl get clusterrolebindings,rolebindings -A -o wide | grep -E 'system:(anonymous|unauthenticated)'`.

## Authorization modes

Use `--authorization-mode=Node,RBAC`:

- **Node** authorizes kubelets (users `system:node:<name>` in group `system:nodes`) to read only what their own pods need.
- **RBAC** handles everyone else.
- **Never** `AlwaysAllow`, which lets any authenticated caller do anything.

## NodeRestriction

The **NodeRestriction** admission plugin (enable it in `--enable-admission-plugins`) limits each kubelet to modifying its own Node object and pods bound to it, and stops kubelets from setting or removing labels with the `node-restriction.kubernetes.io/` prefix. Without it, one compromised node's credentials can alter other nodes.

## Network exposure

- Put the API server endpoint behind a firewall, a load balancer with source restrictions, or a private endpoint on managed services. Allow only admin networks, the nodes and CI systems.
- The old insecure port (unauthenticated HTTP on 8080) was removed years ago; any guide that mentions `--insecure-port` is out of date.
- Keep `kubeconfig` files with admin certificates off laptops where possible; prefer short-lived OIDC credentials for people.

## A worked example: checking from outside

```bash
curl -sk https://203.0.113.10:6443/api/v1/namespaces/default/pods -o /dev/null -w "%{http_code}\n"
# 403 with anonymous auth on and correct RBAC; 401 with anonymous auth off
curl -sk https://203.0.113.10:6443/readyz
# ok   (allowed for anonymous health checks)
```

Then on the control plane node, check the manifest:

```bash
grep -E 'anonymous-auth|authorization-mode|enable-admission-plugins' /etc/kubernetes/manifests/kube-apiserver.yaml
```

If you see `--authorization-mode=AlwaysAllow` or a missing `NodeRestriction`, fix the manifest, wait for the API server to restart, and test again.

## Try it

1. From a machine with network access to a test cluster, run the first `curl` above and note the status code.
2. On the control plane node, grep the API server manifest for the three settings.
3. Run `kubectl auth can-i --list --as=system:anonymous` to see what anonymous callers may do.
4. Nothing to clean up if you only read.

## Exam tips

- 401 means authentication failed; 403 means authenticated (possibly as anonymous) but not allowed.
- A task that says "restrict access to the API" may want: anonymous auth off, AlwaysAllow removed, NodeRestriction added, or a binding to `system:anonymous` deleted. Read every hint.
- Remove any RBAC binding to `system:anonymous` or `system:unauthenticated` unless the task requires it.
- After editing the API server manifest, wait for it to return before testing (`crictl ps`, then `kubectl get nodes`).

## Key terms

- **Authentication**: proving who is calling.
- **Authorization**: deciding whether that identity may do the action.
- **Admission control**: checks and changes on objects before they are stored.
- **system:anonymous**: the identity of requests without credentials.
